import networkx as nx
import z3
import time

from itertools import chain
from functools import lru_cache
from unified_planning.model.walkers.free_vars import FreeVarsExtractor
from enum import Enum, auto

from copy import deepcopy
from collections import defaultdict

from unified_planning.shortcuts import Effect, EffectKind
from unified_planning.shortcuts import FNode, Fraction
from unified_planning.shortcuts import InstantaneousAction
from unified_planning.model.fluent import get_all_fluent_exp

from unified_planning.plans import SequentialPlan
from unified_planning.plans import ActionInstance

from .base import Encoder, Modifier
from .utilities import str_repr

from .smt_sequential_plan import SMTSequentialPlan

class LinearModifier(Modifier):
    """
    Linear modifier, contains method to implement sequential execution semantics.
    """
    def __init__(self):
        super().__init__("LinearModifier")
        
    def encode(self, encoder, actions) -> set:
        return set([z3.PbEq([(var, 1) for var in actions], 1)])

class MutexSemantics(Enum):
    """Enum to define the mutex semantics for parallel execution."""
    FORALL = auto()  # All mutex constraints are added
    EXISTS = auto()  # Only mutexes in strongly connected components are added

class ParallelModifier(Modifier):
    """
    Parallel modifier, contains method to implement parallel execution semantics.
    """
    def __init__(self, semantics=MutexSemantics.FORALL, lazy=False):
        super().__init__("ParallelModifier")
        self.graph = nx.DiGraph()
        self.semantics = semantics
        self.lazy = lazy
        self.mutexes = set()

    def encode(self, encoder, actions) -> set:
        """!
        Computes mutually exclusive actions:
        Two actions (a1, a2) are mutex if:

            1- The effects of a1 can prevent the execution of a2
            - intersection pre_a1 and eff_a2 (or viceversa) is non-empty

            2- The effects of a1 and a2 interfere
            - intersection between eff_a1+ and eff_a2- (or viceversa) is non-empty
            - intersection between numeric effects is non-empty

        Note that condition 1 is non-symmetric, while condition 2 is.

        See,'Efficient SMT Encodings for the Petrobras Domain' Espasa et al. 
        Sec 3.3 - Parallel Plans

        @return mutex: list of tuples defining action mutexes
        """

        @lru_cache(maxsize=None)
        def get_add_del_effects(action):
            """!
            Returns a tuple (add, del) of lists of effects of the action
            """
            effects_fluents = [effect for effect in action.effects if effect.value.type.is_bool_type()]

            add_effects = set([eff.fluent for eff in effects_fluents if eff.value.is_true()])
            del_effects = set([eff.fluent for eff in effects_fluents if eff.value.is_false()])

            return (add_effects, del_effects)

        @lru_cache(maxsize=None)
        def get_numeric_effects(action):
            """!
            Returns a set of numeric effects of the action
            """
            return set([effect.fluent 
                        for effect in action.effects if 
                        effect.value.type.is_int_type() or effect.value.type.is_real_type()])

        @lru_cache(maxsize=None)
        def get_preconditions(action):
            """!
            Returns a set of preconditions of the action
            """
            preconditions = set()
            nameextractor = FreeVarsExtractor()
            for pre in action.preconditions:
                for fluent in nameextractor.get(pre):
                    preconditions.add(fluent)
            for eff in action.effects:
                # we have to consider any variables in the rhs of the effect (as it might be a linear expression)
                for fluent in nameextractor.get(eff.value):
                    preconditions.add(fluent)
                # we also have to consider the conditional effects
                if eff.is_conditional():
                    for fluent in nameextractor.get(eff.condition):
                        preconditions.add(fluent)
            return preconditions

        # we avoid computing some of those twice on the following double for loop
        start_time = time.time()
        data_actions = {}
        for act in encoder.task.actions:
            add_a, del_a = get_add_del_effects(act)
            num_a = get_numeric_effects(act)
            pre_a = get_preconditions(act)
            data_actions[act] = (add_a, del_a, num_a, pre_a)
        end_time = time.time()
        # log(f'indexing actions for mutex computation took {end_time-start_time:.2f}s', 2)

        # main body of the function
        start_time = time.time()
        actions = encoder.task.actions

        def add_edge(action1, action2):
            self.graph.add_edge(action1.name, action2.name)

        for action in actions:
            self.graph.add_node(action.name)

        # Iterate over actions to identify mutex pairs
        for i, action_1 in enumerate(actions):
            add_a1, del_a1, num_1, pre_1 = data_actions[action_1]
            for action_2 in actions[i + 1:]:
                add_a2, del_a2, num_2, pre_2 = data_actions[action_2]

                # Condition 1: can a1 prohibit the execution of a2 or vice-versa?
                if len(pre_2.intersection(set.union(*[add_a1, del_a1, num_1]))) > 0:
                    add_edge(action_1, action_2)
                if len(pre_1.intersection(set.union(*[add_a2, del_a2, num_2]))) > 0:
                    add_edge(action_2, action_1)

                ## Condition 2: Do the effects of a1 and a2 interfere?
                if len(add_a1.intersection(del_a2)) > 0 or \
                        len(add_a2.intersection(del_a1)) > 0 or \
                        len(num_1.intersection(num_2)) > 0:
                    add_edge(action_1, action_2)
                    add_edge(action_2, action_1)

        def generate_for_all():
            for edge in self.graph.edges():
                a1, a2 = edge
                a1 = encoder.get_action_var(a1, 0)
                a2 = encoder.get_action_var(a2, 0)
                m1 = z3.Not(z3.And(a1, a2))
                m2 = z3.Not(z3.And(a2, a1))
                if m1 not in self.mutexes and m2 not in self.mutexes:
                    self.mutexes.add(m1)

        def generate_exists():
            components = nx.strongly_connected_components(self.graph)
            for c in components:
                if len(c) > 1:
                    numbers = {a: i for i, a in enumerate(c)}
                    subgraph = self.graph.subgraph(c)
                    for edge in subgraph.edges():
                        act_1, act_2 = edge
                        a1 = encoder.get_action_var(act_1, 0)
                        a2 = encoder.get_action_var(act_2, 0)
                        if numbers[act_1] <= numbers[act_2]:
                            m1 = z3.Not(z3.And(a1, a2))
                            m2 = z3.Not(z3.And(a2, a1))
                            if m1 not in self.mutexes and m2 not in self.mutexes:
                                self.mutexes.add(m1)

        if not self.lazy:
            if self.semantics == MutexSemantics.FORALL:
                generate_for_all()
            else:
                generate_exists()
        end_time = time.time()
        # log(f'computed {len(self.mutexes)} mutexes, took {end_time-start_time:.2f}s', 2)
        return self.mutexes

class EncoderGrounded(Encoder):
    """!
    As its filename implies, it's the most basic encoding you can imagine.  It
    first uses UP to ground the problem, and then implements a state-based
    encoding of Planning as SAT.  Details of the encoding can be found in the
    recent Handbooks of Satisfiability in the chapter written by Rintanen:
    Planning and SAT.

    The classical way of improving the performance of encodings is to allow more
    than one action per step (layer). This class is really a "base class" for 
    two encodings:
        - sequential encoding: Kautz & Selman 1992 for the original encoding
        - ForAll semantics: this implements a generalisation for numeric
        planning of the original work in Kautz & Selman 1996 
    """

    def __init__(self, name, task, modifier, parallel, cascade_bound=2, mental_depth=1):
        self.task = task # The UP problem
        self.name = name
        self.modifier = modifier
        self.ctx = z3.Context() # The context where we will store the problem
        self.parallel = parallel

        self._env = task.environment
        self._tm  = self._env.type_manager
        self._em  = self._env.expression_manager

        # cascade depth for trigger/event firing within a single happening.
        # B == 2 means one trigger layer between (t, 0) and (t, 1); B == n
        # allows up to n-1 triggers to chain inside one step. Mirrors the
        # cascade_bound parameter in SMTPlan+ (-c flag).
        self.cascade_bound = cascade_bound if cascade_bound >= 2 else 2
        # depth of the per-step mental sub-cascade used for SABRE consent
        # reasoning. M == 1 means one believe-action slot per real step
        # (depth-1 explanation); larger M permits multi-step mental lookahead.
        self.mental_depth = mental_depth if mental_depth >= 1 else 1
        # cache all fluents in the problem.
        self.all_fluents = list(chain.from_iterable([list(get_all_fluent_exp(task, f)) for f in task.fluents]))
        # split fluents into real-side (driven by actions/triggers on the real
        # timeline) and mental-side (driven by believe-actions on the mental
        # cascade). The TOM compiler tags mental-side state with the
        # `mental-believes-` prefix.
        self.mental_fluents = [f for f in self.all_fluents if f.fluent().name.startswith('mental-believes-')]

        # The main idea here is that we have lists representing
        # the layers (steps) containing the respective variables

        # this is a mapping from the UP ground actions to z3 and back
        self.z3_actions_to_up = dict() # multiple z3 vars point to one grounded fluent
        self.up_actions_to_z3 = defaultdict(list)

        # mapping from up trigger to Z3 vars: [t][b] for b in 0..B-2
        self.up_triggers_to_z3 = defaultdict(list)

        # mapping from up believe-action to Z3 vars: [t][m] for m in 0..M-1
        # one Bool per mental cascade slot per real step. Only fires within the
        # mental sub-cascade rooted at the consent point at real step t.
        self.up_believe_actions_to_z3 = defaultdict(list)

        # mapping from up fluent to Z3 vars: [t][b] for b in 0..B-1
        self.up_fluent_to_z3 = defaultdict(list)

        # mapping from mental-side fluents (mental-believes-*) to Z3 vars on
        # the mental cascade: [t][m] for m in 0..M. These are independent of
        # the real cascade slots used by up_fluent_to_z3 and represent the
        # character's hypothetical scratch space during consent reasoning.
        self.up_mental_fluent_to_z3 = defaultdict(list)

        # frame index, indexing what actions can modify which fluent
        self.frame_add = defaultdict(list)
        self.frame_del = defaultdict(list)
        self.frame_num = defaultdict(list)

        # frame index for triggers (separate so we can wire them into the
        # within-step cascade frame at every slot, not just at the boundary)
        self.frame_trigger_add = defaultdict(list)
        self.frame_trigger_del = defaultdict(list)
        self.frame_trigger_num = defaultdict(list)

        # frame index for believe-actions on mental fluents. Mental state
        # only changes via believe-actions (no mental triggers at M=1).
        self.frame_mental_add = defaultdict(list)
        self.frame_mental_del = defaultdict(list)
        self.frame_mental_num = defaultdict(list)

        # Store the "raw" formula that we will later instantiate
        self.formula  = defaultdict(list)

        # Store the length of the formula
        self.formula_length = 0

    def __iter__(self):
        return iter(self.task.actions)

    def __len__(self):
        return self.formula_length

    def _initialize_fluents(self, _task, _fluentslist):
        initialized_fluents  = list(_task.explicit_initial_values.keys())
        unintialized_fluents = list(filter(lambda x: not x in initialized_fluents, _fluentslist))
        for fe in unintialized_fluents:
            if fe.type.is_bool_type():
                _task.set_initial_value(fe, False) # we need this for plan validator.
            elif fe.type.is_real_type():
                _task.set_initial_value(fe, 0) # we need this for plan validator.
            else:
                raise TypeError

    def get_action_var(self, name, t):
        """!
        Given a str representation of a fluent/action and a timestep,
        returns the respective Z3 var.

        @param name: str representation of a fluent or action
        @param t: the timestep we are interested in
        @returns: the corresponding Z3 variable
        """
        return self.up_actions_to_z3[name][t]

    BELIEVE_ACTION_INFIX = "-do-on-beleives-"

    @staticmethod
    def _believe_action_actor(ba):
        """!
        Recover the character (actor) that owns a believe-action by reading
        the first argument of any of its mental-believes-* effects. The TOM
        compiler guarantees every believe-action effect targets a
        mental-believes-* fluent with the actor as arg 0.
        """
        for eff in ba.effects:
            if eff.fluent.is_fluent_exp() and eff.fluent.fluent().name.startswith('mental-believes-'):
                return eff.fluent.args[0]
        for pre in ba.preconditions:
            for sub in pre.args:
                if sub.is_fluent_exp() and sub.fluent().name.startswith('mental-believes-'):
                    return sub.args[0]
        raise ValueError(f"Believe-action {ba.name} has no mental-believes-* effect or precondition; cannot determine actor")

    def _believe_action_real_key(self, ba):
        """!
        Recover the str_repr key of the real grounded action that this
        believe-action shadows. Naming convention from the TOM compiler is
        <actor_param_name>-do-on-beleives-<real_grounded_action_name>.
        """
        parts = ba.name.split(self.BELIEVE_ACTION_INFIX, 1)
        if len(parts) != 2:
            raise ValueError(f"Believe-action {ba.name} doesn't match the expected naming convention")
        return parts[1]

    def _populate_modifiers(self):
        """!
        Populates an index on which grounded actions / triggers can modify
        which fluents. These are used afterwards for encoding the frame.
        """
        for action in self.task.actions:
            str_action = str_repr(action)
            for effect in action.effects:
               var_modified = str_repr(effect.fluent)
               condition = effect.condition # get the condition of the effect
               if effect.value.is_true(): # boolean effect
                   self.frame_add[var_modified].append((condition,str_action))
               elif effect.value.is_false():
                   self.frame_del[var_modified].append((condition, str_action))
               else: # is a numeric or complex expression
                   self.frame_num[var_modified].append((condition, str_action))

        for trigger in self.task.triggers:
            str_trigger = str_repr(trigger)
            for effect in trigger.effects:
                var_modified = str_repr(effect.fluent)
                condition = effect.condition
                if effect.value.is_true():
                    self.frame_trigger_add[var_modified].append((condition, str_trigger))
                elif effect.value.is_false():
                    self.frame_trigger_del[var_modified].append((condition, str_trigger))
                else:
                    self.frame_trigger_num[var_modified].append((condition, str_trigger))

        for ba in self.task.believe_actions:
            str_ba = str_repr(ba)
            for effect in ba.effects:
                var_modified = str_repr(effect.fluent)
                condition = effect.condition
                if effect.value.is_true():
                    self.frame_mental_add[var_modified].append((condition, str_ba))
                elif effect.value.is_false():
                    self.frame_mental_del[var_modified].append((condition, str_ba))
                else:
                    self.frame_mental_num[var_modified].append((condition, str_ba))

    TRIGGER_PREFIX = "_trigger_"

    def _renamed_trigger_action(self, trigger):
        """!
        Build a stand-in InstantaneousAction with the same parameter signature
        as the trigger but a prefixed name, for inclusion in the extracted
        plan. Filterable later by name.startswith(self.TRIGGER_PREFIX).
        """
        from collections import OrderedDict
        params = OrderedDict([(p.name, p.type) for p in trigger.parameters])
        return InstantaneousAction(
            # f"{self.TRIGGER_PREFIX}{trigger.name}",
            f"{trigger.name}",
            params,
            self.task._env,
        )

    def _get_fired_triggers(self, model, t):
        """!
        Append every trigger firing at step t to the plan, in cascade-slot
        order (slot 0 first). Triggers are emitted as ActionInstances of a
        renamed action with TRIGGER_PREFIX so they can be filtered out.
        """
        ret_triggers = []
        B = self.cascade_bound
        for b in range(B - 1):
            for trigger in self.task.triggers:
                key = str_repr(trigger)
                if key not in self.up_triggers_to_z3:
                    continue
                if z3.is_true(model[self.up_triggers_to_z3[key][t][b]]):
                    ret_triggers.append(ActionInstance(trigger))
        return ret_triggers

    def extract_plan(self, model, horizon):
        """!
        Given a model of the encoding generated by this class and its horizon,
        extract a plan from it.
        @returns: an instance of a SMTSequentialPlan
        """
        plan = SequentialPlan([])
        if not model: return SMTSequentialPlan(plan, self.task)
        if self.parallel:
            assert False, "Triggers extraction for parallel plans is not implemented yet. Please set parallel to False or implement the method."
            # Linearise plan taking into account step order
            action_map = {action.name: action for action in self}
            for t in range(0, horizon + 1):
                active_actions = set()
                for action in self:
                    if z3.is_true(model[self.up_actions_to_z3[action.name][t]]):
                        active_actions.add(action.name)
                if len(self.modifier.graph.nodes) > 0:
                    sorted_action_names = list(nx.topological_sort(self.modifier.graph.subgraph(active_actions)))[::-1]
                else:
                    sorted_action_names = active_actions
                for action_name in sorted_action_names:
                    plan.actions.append(ActionInstance(action_map.get(action_name)))
        else:
            ## linearize partial-order plan
            for t in range(0, horizon + 1):
                # extract all triggers firing at this step and then the action, so we respect the cascade order.
                fired_triggers = self._get_fired_triggers(model, t)
                plan.actions.extend(fired_triggers)
                for action in self:
                    if z3.is_true(model[self.up_actions_to_z3[action.name][t]]):
                        plan.actions.append(ActionInstance(action))
        return SMTSequentialPlan(plan, self.task)

    def encode(self, t):
        """!
        Builds and returns the formulas for a single transition step (from t to t+1).
        @param t: the current timestep we want the encoding for
        @returns: A dict with the different parts of the formula encoded
        """
        if t == 0:
            self.base_encode()
            return deepcopy(self.formula)

        self.create_variables(t+1) # we create another layer

        B = self.cascade_bound
        M = self.mental_depth
        list_substitutions_actions = []
        list_substitutions_triggers = []
        list_substitutions_fluents = []
        list_substitutions_believe_actions = []
        list_substitutions_mental_fluents = []
        for key in self.up_actions_to_z3.keys():
            list_substitutions_actions.append(
                (self.up_actions_to_z3[key][0],
                 self.up_actions_to_z3[key][t]))
        for key in self.up_triggers_to_z3.keys():
            for b in range(B - 1):
                list_substitutions_triggers.append(
                    (self.up_triggers_to_z3[key][0][b],
                     self.up_triggers_to_z3[key][t][b]))
        for key in self.up_believe_actions_to_z3.keys():
            for m in range(M):
                list_substitutions_believe_actions.append(
                    (self.up_believe_actions_to_z3[key][0][m],
                     self.up_believe_actions_to_z3[key][t][m]))
        for key in self.up_fluent_to_z3.keys():
            for b in range(B):
                list_substitutions_fluents.append(
                    (self.up_fluent_to_z3[key][0][b],
                     self.up_fluent_to_z3[key][t][b]))
                list_substitutions_fluents.append(
                    (self.up_fluent_to_z3[key][1][b],
                     self.up_fluent_to_z3[key][t + 1][b]))
        for key in self.up_mental_fluent_to_z3.keys():
            for m in range(M + 1):
                list_substitutions_mental_fluents.append(
                    (self.up_mental_fluent_to_z3[key][0][m],
                     self.up_mental_fluent_to_z3[key][t][m]))

        op_subs = list_substitutions_fluents + list_substitutions_actions + list_substitutions_triggers
        ba_subs = list_substitutions_mental_fluents + list_substitutions_believe_actions + list_substitutions_fluents

        encoded_formula = dict()
        encoded_formula['initial'] = self.formula['initial']
        encoded_formula['goal']    = z3.substitute(self.formula['goal'], list_substitutions_fluents)
        encoded_formula['actions'] = z3.substitute(self.formula['actions'], op_subs)
        encoded_formula['frame']   = z3.substitute(self.formula['frame'], op_subs)
        if 'triggers' in self.formula.keys():
            encoded_formula['triggers'] = z3.substitute(self.formula['triggers'], op_subs)
        if 'believe_actions' in self.formula.keys():
            encoded_formula['believe_actions'] = z3.substitute(self.formula['believe_actions'], ba_subs)
        if 'mental_frame' in self.formula.keys():
            encoded_formula['mental_frame'] = z3.substitute(self.formula['mental_frame'], ba_subs)
        if 'utilities' in self.formula.keys():
            encoded_formula['utilities'] = z3.substitute(self.formula['utilities'], list_substitutions_fluents)
        if 'sem' in self.formula.keys():
            encoded_formula['sem'] = z3.substitute(self.formula['sem'], list_substitutions_actions)
        return encoded_formula

    def base_encode(self):
        """!
        Builds the encoding. Populates the formula dictionary class attribute,
        where all the "raw" formulas are stored. Those will later be used by
        the encode function.
        """
        # create vars for first transition
        self.create_variables(0)
        self.create_variables(1)
        self._populate_modifiers() # do indices

        self.formula['initial'] = z3.And(self.encode_initial_state())  # Encode initial state axioms
        self.formula['goal']    = z3.And(self.encode_goal_state(0))  # Encode goal state axioms
        self.formula['actions'] = z3.And(self.encode_actions(0))  # Encode universal axioms
        triggers = self.encode_triggers(0)
        if len(triggers) > 0:
            self.formula['triggers'] = z3.And(triggers)  # Encode trigger cascade
        believe_actions = self.encode_believe_actions(0)
        if len(believe_actions) > 0:
            self.formula['believe_actions'] = z3.And(believe_actions)  # Encode mental cascade
        mental_frame = self.encode_mental_frame(0)
        if len(mental_frame) > 0:
            self.formula['mental_frame'] = z3.And(mental_frame)  # Encode mental frame axioms
        utilities = self.encode_utilities(0)
        if len(utilities) > 0:
            self.formula['utilities'] = z3.And(utilities)  # Encode utility derivation
        self.formula['frame']   = z3.And(self.encode_frame(0))  # Encode explanatory frame axioms
        execution_semantics = self.encode_execution_semantics()
        if len(execution_semantics) > 0:
            self.formula['sem'] = z3.And(execution_semantics)  # Encode execution semantics (lin/par)

    def encode_execution_semantics(self):
        """!
        Encodes execution semantics as specified by the modifier class held.

        @returns: axioms that specify execution semantics.
        """
        action_vars = list(map(lambda x: x[0], self.up_actions_to_z3.values()))
        return self.modifier.encode(self, action_vars)

    def create_variables(self, t):
        """!
        Creates state variables needed in the encoding for step t.

        Real timeline: each fluent has B = self.cascade_bound copies per step
        indexed by a cascade slot b in 0..B-1. Each trigger has B-1 booleans
        per step, one per cascade slot at which it can fire.

        Mental timeline: each mental-believes-* fluent has M+1 copies per step
        indexed by a mental slot m in 0..M (M = self.mental_depth). Each
        believe-action has M booleans per step, one per mental slot at which
        it can fire (slots 0..M-1, writing into slots 1..M).

        @param t: the timestep
        """
        B = self.cascade_bound
        M = self.mental_depth

        # increment the formula lenght
        self.formula_length += 1

        # for actions (one Bool per step)
        for grounded_action in self.task.actions:
            key   = str_repr(grounded_action)
            keyt  = str_repr(grounded_action, t)
            act_var = z3.Bool(keyt, ctx=self.ctx)
            self.up_actions_to_z3[key].append(act_var)
            self.z3_actions_to_up[act_var] = key

        # for triggers (one Bool per cascade slot per step, slots 0..B-2)
        for grounded_trigger in self.task.triggers:
            key  = str_repr(grounded_trigger)
            keyt = str_repr(grounded_trigger, t)
            slot_vars = [
                z3.Bool(f"{keyt}_b{b}", ctx=self.ctx) for b in range(B - 1)
            ]
            self.up_triggers_to_z3[key].append(slot_vars)

        # for believe-actions (one Bool per mental slot per step, slots 0..M-1)
        for grounded_believe_action in self.task.believe_actions:
            key  = str_repr(grounded_believe_action)
            keyt = str_repr(grounded_believe_action, t)
            slot_vars = [
                z3.Bool(f"{keyt}_m{m}", ctx=self.ctx) for m in range(M)
            ]
            self.up_believe_actions_to_z3[key].append(slot_vars)

        # for fluents (B vars per step, one per cascade slot)
        for fe in self.all_fluents:
            key  = str_repr(fe)
            keyt = str_repr(fe, t)
            slot_vars = []
            for b in range(B):
                vname = f"{keyt}_b{b}"
                if fe.type.is_real_type():
                    slot_vars.append(z3.Real(vname, ctx=self.ctx))
                elif fe.type.is_int_type():
                    slot_vars.append(z3.Int(vname, ctx=self.ctx))
                elif fe.type.is_bool_type():
                    slot_vars.append(z3.Bool(vname, ctx=self.ctx))
                else:
                    raise TypeError
            self.up_fluent_to_z3[key].append(slot_vars)

        # for mental-side fluents (M+1 vars per step, one per mental slot)
        for fe in self.mental_fluents:
            key  = str_repr(fe)
            keyt = str_repr(fe, t)
            slot_vars = []
            for m in range(M + 1):
                vname = f"{keyt}_mental_m{m}"
                if fe.type.is_bool_type():
                    slot_vars.append(z3.Bool(vname, ctx=self.ctx))
                elif fe.type.is_int_type():
                    slot_vars.append(z3.Int(vname, ctx=self.ctx))
                elif fe.type.is_real_type():
                    slot_vars.append(z3.Real(vname, ctx=self.ctx))
                else:
                    raise TypeError
            self.up_mental_fluent_to_z3[key].append(slot_vars)

    DERIVED_FLUENT_NAMES = frozenset({'character-utility', 'character-beleives-utility'})

    def encode_initial_state(self):
        """!
        Encodes formula defining initial state. The initial state lives at
        cascade slot 0 of step 0; it is propagated forward by the cross-step
        frame and the within-step cascade.

        Initial values for fluents listed in DERIVED_FLUENT_NAMES are skipped:
        UP keeps them on the Problem so grounding and other UP machinery work,
        but the encoder pins those values via encode_utilities at every slot,
        including slot 0 of step 0. Asserting the UP-side initial value here
        as well would race the derivation (and force UNSAT whenever the
        derived value is nonzero).
        @returns: Z3 formula asserting initial state
        """
        t = 0
        initial = []
        for FNode, initial_value in self.task.initial_values.items():
            if FNode.is_fluent_exp() and FNode.fluent().name in self.DERIVED_FLUENT_NAMES:
                continue
            fluent = self._expr_to_z3(FNode, t, b=0)
            value  = self._expr_to_z3(initial_value, t, b=0)
            initial.append(fluent == value)

        return initial

    # TODO: remove t, as it is not needed
    def encode_goal_state(self, t):
        """!
        Encodes formula defining goal state. The goal is read at slot 0 of
        step t+1, which is tied to (t, B-1) by the cross-step frame.

        @param t: the timestep
        @returns: Z3 formula asserting propositional and numeric subgoals
        """
        goal = []
        for goal_pred in self.task.goals:
            goal.append(self._expr_to_z3(goal_pred, t + 1, b=0))
        return goal

    # TODO: remove t, as it is not needed
    def encode_actions(self, t):
        """!
        Encodes the transition function for choice actions:
            a -> Pre  (read at slot B-2: post-cascade state)
            a -> Eff  (read at B-2, write at B-1: action boundary)

        @param t: the timestep
        @returns: list of Z3 formulas asserting the actions
        """
        B = self.cascade_bound
        b_pre  = B - 2
        b_post = B - 1
        actions = []
        for grounded_action in self.task.actions:
            key = str_repr(grounded_action)
            action_var = self.up_actions_to_z3[key][t]

            # translate the action precondition
            action_pre = []
            for pre in grounded_action.preconditions:
                action_pre.append(self._expr_to_z3(pre, t, b=b_pre))
            # translate the action effect
            action_eff = []
            for eff in grounded_action.effects:
               action_eff.append(self._expr_to_z3(eff, t, b=b_pre, b_write=b_post))

            # the proper encoding
            action_pre = z3.And(action_pre) if len(action_pre) > 0 else z3.BoolVal(True, ctx=self.ctx)
            actions.append(z3.Implies(action_var, action_pre, ctx=self.ctx))
            action_eff = z3.And(action_eff) if len(action_eff) > 0 else z3.BoolVal(True, ctx=self.ctx)
            actions.append(z3.Implies(action_var, action_eff, ctx=self.ctx))
        return z3.And(actions)

    def encode_believe_actions(self, t):
        """!
        Encodes the mental-cascade transition function for believe-actions:
            ba[t][m] -> Pre  (read at mental slot m)
            ba[t][m] -> Eff  (read at mental m, write at mental m+1)

        Believe-actions are choice actions on the mental timeline; they fire
        only if the solver picks them. There is no auto-fire (those are
        triggers on the real timeline). With M = self.mental_depth, slots m
        range over 0..M-1 and effects propagate into 1..M.

        @param t: the timestep
        @returns: list of Z3 formulas asserting believe-action transitions
        """
        M = self.mental_depth
        constraints = []
        for grounded_ba in self.task.believe_actions:
            key = str_repr(grounded_ba)
            for m in range(M):
                ba_var = self.up_believe_actions_to_z3[key][t][m]

                ba_pre = []
                for pre in grounded_ba.preconditions:
                    ba_pre.append(self._expr_to_z3(pre, t, mental_slot=m))

                ba_eff = []
                for eff in grounded_ba.effects:
                    ba_eff.append(self._expr_to_z3(eff, t, mental_slot=m, mental_slot_write=m + 1))

                pre_expr = z3.And(ba_pre) if len(ba_pre) > 0 else z3.BoolVal(True, ctx=self.ctx)
                eff_expr = z3.And(ba_eff) if len(ba_eff) > 0 else z3.BoolVal(True, ctx=self.ctx)
                constraints.append(z3.Implies(ba_var, pre_expr, ctx=self.ctx))
                constraints.append(z3.Implies(ba_var, eff_expr, ctx=self.ctx))
        return constraints

    def encode_triggers(self, t):
        """!
        Encodes the trigger (event) cascade for step t. For each trigger and
        each cascade slot b in 0..B-2:
            trig[t][b]  ==  Pre(read at b)              (BICONDITIONAL — auto-fire)
            trig[t][b]  =>  Eff(read at b, write b+1)   (effects ride the cascade)

        @param t: the timestep
        @returns: list of Z3 formulas asserting the trigger semantics
        """
        B = self.cascade_bound
        triggers = []
        for grounded_trigger in self.task.triggers:
            key = str_repr(grounded_trigger)
            for b in range(B - 1):
                trig_var = self.up_triggers_to_z3[key][t][b]

                pre_z3 = [self._expr_to_z3(p, t, b=b) for p in grounded_trigger.preconditions]
                pre_expr = z3.And(pre_z3) if len(pre_z3) > 0 else z3.BoolVal(True, ctx=self.ctx)
                # biconditional — the defining feature of an event/trigger
                triggers.append(trig_var == pre_expr)

                eff_z3 = [self._expr_to_z3(e, t, b=b, b_write=b + 1) for e in grounded_trigger.effects]
                eff_expr = z3.And(eff_z3) if len(eff_z3) > 0 else z3.BoolVal(True, ctx=self.ctx)
                triggers.append(z3.Implies(trig_var, eff_expr, ctx=self.ctx))
        return triggers

    def encode_utilities(self, t):
        """!
        Encodes the utility derivation as a definitional axiom on the real
        timeline. For each (:utility ...) block the value of the target
        `character-utility(c)` fluent is recomputed from world state at every
        cascade slot b in 0..B-1 by walking the block's conditional effects
        sequentially:
            value := 0
            for each (when C (assign|increase|decrease u V)):
                value := If(C, apply(value, V), value)
            character-utility(c, t, b) == value

        The believes copy `character-beleives-utility(c)` is a mirror of the
        real utility on the real timeline -- the character does not commit to
        previous mental actions and replans from the current actual state, so
        the believes value is reseeded from the real one every step. The copy
        only diverges inside the mental forward-planning cascade, which is not
        encoded here.

        @param t: the timestep
        @returns: list of Z3 equations defining the utilities at step t
        """
        if not self.task.characters_utility:
            return []

        B = self.cascade_bound
        believes_fluent = next(
            (f for f in self.task.fluents if f.name == 'character-beleives-utility'),
            None,
        )

        constraints = []
        for utility in self.task.characters_utility:
            if not utility.effects:
                continue
            # Ownership: every effect in a utility block targets the same
            # `character-utility(<owner>)` fluent. Read the owner out of arg[0].
            target_fluent_expr = utility.effects[0].fluent
            assert target_fluent_expr.is_fluent_exp() and target_fluent_expr.fluent().name == 'character-utility', (
                f"Utility {utility.name} must target a character-utility fluent; got {target_fluent_expr}"
            )
            owner = target_fluent_expr.args[0]

            for b in range(B):
                if target_fluent_expr.type.is_int_type():
                    value_expr = z3.IntVal(0, ctx=self.ctx)
                else:
                    value_expr = z3.RealVal(0, ctx=self.ctx)
                for eff in utility.effects:
                    eff_value = self._expr_to_z3(eff.value, t, b=b)
                    if eff.kind == EffectKind.ASSIGN:
                        branch = eff_value
                    elif eff.kind == EffectKind.INCREASE:
                        branch = value_expr + eff_value
                    elif eff.kind == EffectKind.DECREASE:
                        branch = value_expr - eff_value
                    else:
                        raise NotImplementedError(
                            f"Utility effect kind {eff.kind} not supported in {utility.name}"
                        )
                    if eff.is_conditional() and not eff.condition.is_true():
                        cond = self._expr_to_z3(eff.condition, t, b=b)
                        value_expr = z3.If(cond, branch, value_expr)
                    else:
                        value_expr = branch

                util_var = self._expr_to_z3(target_fluent_expr, t, b=b)
                constraints.append(util_var == value_expr)

                if believes_fluent is not None:
                    believes_expr = self._em.FluentExp(believes_fluent, [owner])
                    believes_var = self._expr_to_z3(believes_expr, t, b=b)
                    constraints.append(believes_var == util_var)

        return constraints

    # TODO: remove t, as it is not needed
    def encode_frame(self, t):
        """!
        Encodes the explanatory frame axiom over the cascade.

        Within step t, for each transition (t, b-1) -> (t, b) where b in 1..B-1:
            f[t][b-1] != f[t][b]  ->  some trigger at slot b-1 (or some action
            at b == B-1) that can change f has fired, and its conditional
            guard held at slot b-1.

        Across steps, (t, B-1) and (t+1, 0) are tied by identity (no TILs).
        """
        B = self.cascade_bound
        frame = []

        grounded_up_fluents = [f for f, _ in self.task.initial_values.items()]
        for grounded_fluent in grounded_up_fluents:
            # Derived fluents (utility, believes-utility) are pinned at every
            # cascade slot by encode_utilities. Frame axioms would say "no
            # action/trigger writes me, therefore I cannot change", which
            # contradicts the derivation as soon as state changes.
            if grounded_fluent.is_fluent_exp() and grounded_fluent.fluent().name in self.DERIVED_FLUENT_NAMES:
                continue
            key = str_repr(grounded_fluent)

            # within-step cascade frames
            for b in range(1, B):
                var_prev = self.up_fluent_to_z3[key][t][b - 1]
                var_curr = self.up_fluent_to_z3[key][t][b]

                changers = []

                # triggers at slot b-1 can flip the fluent at slot b
                trigger_or = []
                trigger_or.extend(self.frame_trigger_add[key])
                trigger_or.extend(self.frame_trigger_del[key])
                trigger_or.extend(self.frame_trigger_num[key])
                for (cond, trig_key) in trigger_or:
                    trig_var = self.up_triggers_to_z3[trig_key][t][b - 1]
                    changers.append(z3.And(self._expr_to_z3(cond, t, b=b - 1), trig_var))

                # actions only land at the action boundary b == B-1, with
                # their conditional guard read at the action's pre slot (B-2)
                if b == B - 1:
                    action_or = []
                    action_or.extend(self.frame_add[key])
                    action_or.extend(self.frame_del[key])
                    action_or.extend(self.frame_num[key])
                    for (cond, act_key) in action_or:
                        act_var = self.up_actions_to_z3[act_key][t]
                        changers.append(z3.And(self._expr_to_z3(cond, t, b=B - 2), act_var))

                if len(changers) == 0:
                    who_can_change_fluent = z3.BoolVal(False, ctx=self.ctx)
                else:
                    who_can_change_fluent = z3.Or(changers)

                frame.append(z3.Implies(var_prev != var_curr, who_can_change_fluent, ctx=self.ctx))

            # cross-step frame: state at end of step t equals state at start of step t+1
            var_end_t   = self.up_fluent_to_z3[key][t][B - 1]
            var_start_t1 = self.up_fluent_to_z3[key][t + 1][0]
            frame.append(var_end_t == var_start_t1)

        return frame

    def encode_mental_frame(self, t):
        """!
        Encodes the explanatory frame axiom over the mental cascade.

        For each mental fluent f and each transition (t, m-1) -> (t, m) where
        m in 1..M:
            f[t][m-1] != f[t][m]  ->  some believe-action at slot m-1 that
            can change f has fired, and its conditional guard held at slot
            m-1.

        No cross-step mental identity: each step's mental cascade is rooted
        independently at the actor's beliefs at the consent point. Step 4
        seeds mental slot 0 from the real-side `believes-*` state.
        """
        M = self.mental_depth
        frame = []

        for grounded_fluent in self.mental_fluents:
            key = str_repr(grounded_fluent)
            for m in range(1, M + 1):
                var_prev = self.up_mental_fluent_to_z3[key][t][m - 1]
                var_curr = self.up_mental_fluent_to_z3[key][t][m]

                changers = []
                changer_entries = []
                changer_entries.extend(self.frame_mental_add[key])
                changer_entries.extend(self.frame_mental_del[key])
                changer_entries.extend(self.frame_mental_num[key])
                for (cond, ba_key) in changer_entries:
                    ba_var = self.up_believe_actions_to_z3[ba_key][t][m - 1]
                    changers.append(z3.And(self._expr_to_z3(cond, t, mental_slot=m - 1), ba_var))

                if len(changers) == 0:
                    who_can_change = z3.BoolVal(False, ctx=self.ctx)
                else:
                    who_can_change = z3.Or(changers)

                frame.append(z3.Implies(var_prev != var_curr, who_can_change, ctx=self.ctx))

        return frame

    def _expr_to_z3(self, expr, t, c=None, b=None, b_write=None, mental_slot=None, mental_slot_write=None):
        """!
        Traverses a UP AST in in-order and converts it to a Z3 expression.

        @param expr: The tree expression node.
        @param t: The timestep for the Fluents to be considered.
        @param c: The context, which can be used to take into account free params.
        @param b: The cascade slot at which fluents are read (defaults to the
            last slot, B-1, so callers that don't care about cascade still
            see the post-step state).
        @param b_write: For Effects only — the cascade slot at which the
            target fluent is written. Defaults to B-1 (the action boundary).
            Triggers pass b_write=b+1 to chain effects up the cascade.
        @param mental_slot: When set, mental-believes-* fluent reads route to
            the mental table at this slot instead of the real `b` table. World
            facts and real `believes-*` still read from the real table at b.
            This is how believe-action Pre/Eff get encoded against the mental
            cascade while still seeing world facts (when their conditions
            reference unsubstituted real fluents).
        @param mental_slot_write: For Effects only — the mental slot at which
            mental-believes-* targets are written. Defaults to mental_slot.
        @returns: An equivalent Z3 expression
        """
        if b is None:
            b = self.cascade_bound - 1

        kw = dict(b=b, mental_slot=mental_slot)

        if isinstance(expr, int): # A python Integer
            return z3.IntVal(expr, ctx=self.ctx)
        elif isinstance(expr, bool): # A python Boolean
            return z3.BoolVal(expr, ctx=self.ctx)
        elif isinstance(expr, float):
            return z3.RealVal(expr, ctx=self.ctx)

        elif isinstance(expr, Effect): # A UP Effect
            bw = b_write if b_write is not None else self.cascade_bound - 1
            mw = mental_slot_write if mental_slot_write is not None else mental_slot
            eff = None
            if expr.kind == EffectKind.ASSIGN:
                eff = self._expr_to_z3(expr.fluent, t, c, b=bw, mental_slot=mw) == self._expr_to_z3(expr.value, t, c, **kw)
            if expr.kind == EffectKind.DECREASE:
                eff = self._expr_to_z3(expr.fluent, t, c, b=bw, mental_slot=mw) == self._expr_to_z3(expr.fluent, t, c, **kw) - self._expr_to_z3(expr.value, t, c, **kw)
            if expr.kind == EffectKind.INCREASE:
                eff = self._expr_to_z3(expr.fluent, t, c, b=bw, mental_slot=mw) == self._expr_to_z3(expr.fluent, t, c, **kw) + self._expr_to_z3(expr.value, t, c, **kw)
            if expr.is_conditional():
                return z3.Implies(self._expr_to_z3(expr.condition, t, c, **kw), eff, ctx=self.ctx)
            else:
                return eff

        elif isinstance(expr, FNode): # A UP FNode ( can be anything really )
            if expr.is_object_exp(): # A UP object
                raise ValueError(f"{expr} should not be evaluated")
            elif expr.is_constant(): # A UP constant
                return expr.constant_value()
            elif expr.is_or():  # A UP or
                return z3.Or([self._expr_to_z3(x, t, c, **kw) for x in expr.args])
            elif expr.is_and():  # A UP and
                return z3.And([self._expr_to_z3(x, t, c, **kw) for x in expr.args])
            elif expr.is_fluent_exp(): # A UP fluent
                if mental_slot is not None and expr.fluent().name.startswith('mental-believes-'):
                    return self.up_mental_fluent_to_z3[str_repr(expr)][t][mental_slot]
                return self.up_fluent_to_z3[str_repr(expr)][t][b]
            elif expr.is_parameter_exp():
                raise ValueError(f"{expr} should not be evaluated")
            elif expr.is_lt():
                return self._expr_to_z3(expr.args[0], t, c, **kw) < self._expr_to_z3(expr.args[1], t, c, **kw)
            elif expr.is_le():
                return self._expr_to_z3(expr.args[0], t, c, **kw) <= self._expr_to_z3(expr.args[1], t, c, **kw)
            elif expr.is_times():
                return self._expr_to_z3(expr.args[0], t, c, **kw) * self._expr_to_z3(expr.args[1], t, c, **kw)
            elif expr.is_div():
                return self._expr_to_z3(expr.args[0], t, c, **kw) / self._expr_to_z3(expr.args[1], t, c, **kw)
            elif expr.is_plus():
                return z3.Sum([self._expr_to_z3(x, t, c, **kw) for x in expr.args])
            elif expr.is_minus():
                return self._expr_to_z3(expr.args[0], t, c, **kw) - self._expr_to_z3(expr.args[1], t, c, **kw)
            elif expr.is_not():
                return z3.Not(self._expr_to_z3(expr.args[0], t, c, **kw))
            elif expr.is_equals():
                return self._expr_to_z3(expr.args[0], t, c, **kw) == self._expr_to_z3(expr.args[1], t, c, **kw)
            elif expr.is_implies():
                return z3.Implies(self._expr_to_z3(expr.args[0], t, c, **kw), self._expr_to_z3(expr.args[1], t, c, **kw))
            else:
                raise TypeError(f"Unsupported expression: {expr} of type {type(expr)}")
        elif isinstance(expr, Fraction):
            return z3.RealVal(f"{expr.numerator}/{expr.denominator}", ctx=self.ctx)
        else:
            raise TypeError(f"Unsupported expression: {expr} of type {type(expr)}")


class EncoderSequential(EncoderGrounded):
    """
    Implementation of the classical sequential encoding of Kautz & Selman 1992
    where each timestep can have exactly one action.
    """
    def __init__(self, task, cascade_bound=2, mental_depth=1):
        super().__init__("seq", task, LinearModifier(), parallel=False,
                         cascade_bound=cascade_bound, mental_depth=mental_depth)


class EncoderForall(EncoderGrounded):
    """
    Forall-step encoding, allowing parallelisation in a real-world manner by permitting multiple
    actions per step.
    """
    def __init__(self, task, cascade_bound=2):
        super().__init__("parForall", task,
                         ParallelModifier(MutexSemantics.FORALL, lazy=False), parallel=True,
                         cascade_bound=cascade_bound)

class EncoderExists(EncoderGrounded):
    """
    Exists-step encoding allowing a more relaxed parallelisation than forall.
    """
    def __init__(self, task, cascade_bound=2):
        super().__init__("parExists", task,
                         ParallelModifier(MutexSemantics.EXISTS, lazy=False), parallel=True,
                         cascade_bound=cascade_bound)

class EncoderForallLazy(EncoderGrounded):
    """
    Lazy Forall-step encoding, initially adds no interference mutexes and determines
    when to add them lazily
    """
    def __init__(self, task, cascade_bound=2):
        super().__init__("parLazyForall", task,
                         ParallelModifier(MutexSemantics.FORALL, lazy=True), parallel=True,
                         cascade_bound=cascade_bound)

class EncoderExistsLazy(EncoderGrounded):
    """
    Lazy Exists-step encoding, initially adds no interference mutexes and determines
    when to add them lazily
    """
    def __init__(self, task, cascade_bound=2):
        super().__init__("parLazyExists", task,
                         ParallelModifier(MutexSemantics.EXISTS, lazy=True), parallel=True,
                         cascade_bound=cascade_bound)
