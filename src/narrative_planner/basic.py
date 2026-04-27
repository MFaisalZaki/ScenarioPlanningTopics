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

    def __init__(self, name, task, modifier, parallel, cascade_bound=2):
        self.task = task # The UP problem
        self.name = name
        self.modifier = modifier
        self.ctx = z3.Context() # The context where we will store the problem
        self.parallel = parallel
        self.cascade_bound = cascade_bound
        # TODO: Add a check that there are no trigger mutexes. (I'll need to work on the definition for it also).
        assert (len(self.task.triggers) == 0) or (len(self.task.triggers) > 0 and self.cascade_bound > 1), "This encoding is only useful for problems with triggers and cascade_bound > 1"        
        
        # cache all fluents in the problem.
        self.all_fluents = list(chain.from_iterable([list(get_all_fluent_exp(task, f)) for f in task.fluents])) 

        # The main idea here is that we have lists representing
        # the layers (steps) containing the respective variables

        # this is a mapping from the UP ground actions to z3 and back
        self.z3_actions_to_up = dict() # multiple z3 vars point to one grounded fluent
        self.up_actions_to_z3 = defaultdict(list)
        
        self.z3_triggers_to_up = dict() # multiple z3 vars point to one grounded fluent
        self.up_triggers_to_z3 = defaultdict(list)

        # mapping from up fluent to Z3 var
        self.up_fluent_to_z3 = defaultdict(list)
        
        # auxiliary fluent layer: post-action / pre-trigger state, only
        # populated when the task has triggers. up_fluent_aux_to_z3[key][t]
        # is the value of the fluent immediately after action a_t and before
        # any trigger fires at step t.
        self.up_fluent_aux_to_z3 = defaultdict(list)

        # frame index, indexing what actions can modify which fluent
        self.frame_add = defaultdict(list)
        self.frame_del = defaultdict(list)
        self.frame_num = defaultdict(list)

        # frame index, indexing what triggers can modify which fluent
        self.trigger_frame_add = defaultdict(list)
        self.trigger_frame_del = defaultdict(list)
        self.trigger_frame_num = defaultdict(list)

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
    
    def get_trigger_var(self, name, t):
        """!
        Given a str representation of a trigger and a timestep,
        returns the respective Z3 var.

        @param name: str representation of a trigger
        @param t: the timestep we are interested in
        @returns: the corresponding Z3 variable
        """
        return self.up_triggers_to_z3[name][t]

    def _populate_modifiers(self):
        """!
        Populates an index on which grounded actions can modify which fluents.
        These are used afterwards for encoding the frame.
        """
        for action in self.task.actions:
            str_action = str_repr(action)
            for effect in action.effects:
               var_modified = str_repr(effect.fluent)
               condition = effect.condition # get the condition of the effect
               if effect.value.is_true(): # boolean effect
                   self.frame_add[var_modified].append((condition, str_action))
               elif effect.value.is_false():
                   self.frame_del[var_modified].append((condition, str_action))
               else: # is a numeric or complex expression
                   self.frame_num[var_modified].append((condition, str_action))
        
        # same indexing for triggers
        for trigger in self.task.triggers:
            str_trigger = str_repr(trigger)
            for effect in trigger.effects:
               var_modified = str_repr(effect.fluent)
               condition = effect.condition # get the condition of the effect
               if effect.value.is_true(): # boolean effect
                   self.trigger_frame_add[var_modified].append((condition, str_trigger))
               elif effect.value.is_false():
                   self.trigger_frame_del[var_modified].append((condition, str_trigger))
               else: # is a numeric or complex expression
                   self.trigger_frame_num[var_modified].append((condition, str_trigger))

    def extract_plan(self, model, horizon):
        """!
        Given a model of the encoding generated by this class and its horizon,
        extract a plan from it.
        @returns: an instance of a SMTSequentialPlan
        """
        plan = SequentialPlan([])
        if not model: return SMTSequentialPlan(plan, self.task)
        if self.parallel:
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

        list_substitutions_actions  = []
        list_substitutions_triggers = []
        list_substitutions_fluents  = []
        
        for key in self.up_actions_to_z3.keys():
            list_substitutions_actions.append(
                (self.up_actions_to_z3[key][0],
                 self.up_actions_to_z3[key][t]))
        
        for key in self.up_triggers_to_z3.keys():
            for r_idx in range(self.cascade_bound):
                list_substitutions_triggers.append(
                    (self.up_triggers_to_z3[key][0][r_idx],
                     self.up_triggers_to_z3[key][t][r_idx]))
        
        for key in self.up_fluent_to_z3.keys():
            list_substitutions_fluents.append(
                (self.up_fluent_to_z3[key][0],
                 self.up_fluent_to_z3[key][t]))
            list_substitutions_fluents.append(
                (self.up_fluent_to_z3[key][1],
                 self.up_fluent_to_z3[key][t + 1]))
        
        # aux fluents: each step holds a list of cascade_bound-1 layers
        for key in self.up_fluent_aux_to_z3.keys():
            for r_idx in range(self.cascade_bound - 1):
                list_substitutions_fluents.append(
                    (self.up_fluent_aux_to_z3[key][0][r_idx],
                     self.up_fluent_aux_to_z3[key][t][r_idx]))
 
        encoded_formula = dict()
        encoded_formula['initial'] = self.formula['initial']
        encoded_formula['goal']    = z3.substitute(self.formula['goal'], list_substitutions_fluents)
        encoded_formula['actions'] = z3.substitute(self.formula['actions'], list_substitutions_fluents + list_substitutions_actions)
        encoded_formula['frame']   = z3.substitute(self.formula['frame'], list_substitutions_fluents + list_substitutions_actions)
        if 'triggers' in self.formula.keys():
            encoded_formula['triggers'] = z3.substitute(self.formula['triggers'], list_substitutions_fluents + list_substitutions_triggers)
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
        self.formula['frame']   = z3.And(self.encode_frame(0))  # Encode explanatory frame axioms
        
        trigger_axioms = self.encode_triggers(0) # Encode trigger axioms
        if len(trigger_axioms) > 0:
            self.formula['triggers'] = z3.And(trigger_axioms)
        
        execution_semantics     = self.encode_execution_semantics()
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

        @param t: the timestep
        """
        # increment the formula lenght
        self.formula_length += 1

        # for actions
        for grounded_action in self.task.actions:
            key   = str_repr(grounded_action)
            keyt  = str_repr(grounded_action, t)
            act_var = z3.Bool(keyt, ctx=self.ctx)
            self.up_actions_to_z3[key].append(act_var)
            self.z3_actions_to_up[act_var] = key
        
        # for triggers: one boolean per round per step
        # round_idx ranges 1..cascade_bound-1 ; we store them in a list of
        # length (cascade_bound - 1), where index r-1 corresponds to round r.
        for grounded_trigger in self.task.triggers:
            key  = str_repr(grounded_trigger)
            round_vars = []
            for round_idx in range(1, self.cascade_bound):
                keyt = f"tr_{str_repr(grounded_trigger, t)}_r{round_idx}"
                tr_var = z3.Bool(keyt, ctx=self.ctx)
                round_vars.append(tr_var)
                self.z3_triggers_to_up[tr_var] = key
            self.up_triggers_to_z3[key].append(round_vars)

        # for fluents
        for fe in self.all_fluents:
            key  = str_repr(fe)
            keyt = str_repr(fe, t)
            if fe.type.is_real_type():
                self.up_fluent_to_z3[key].append(z3.Real(keyt, ctx=self.ctx))
            elif fe.type.is_int_type():
                self.up_fluent_to_z3[key].append(z3.Int(keyt, ctx=self.ctx))
            elif fe.type.is_bool_type():
                self.up_fluent_to_z3[key].append(z3.Bool(keyt, ctx=self.ctx))
            else:
                raise TypeError
        
        # auxiliary fluent layers: one per layer 1..cascade_bound-1, only when
        # the task has triggers. Stored as a list of length (cascade_bound - 1)
        # per (fluent, step), where index l-1 corresponds to layer l.
        if len(self.task.triggers) > 0:
            for fe in self.all_fluents:
                key = str_repr(fe)
                layer_vars = []
                for layer in range(1, self.cascade_bound):
                    keyt = f"aux_{str_repr(fe, t)}_l{layer}"
                    if fe.type.is_real_type():
                        layer_vars.append(z3.Real(keyt, ctx=self.ctx))
                    elif fe.type.is_int_type():
                        layer_vars.append(z3.Int(keyt, ctx=self.ctx))
                    elif fe.type.is_bool_type():
                        layer_vars.append(z3.Bool(keyt, ctx=self.ctx))
                    else:
                        raise TypeError
                self.up_fluent_aux_to_z3[key].append(layer_vars)
        
        pass

    def encode_initial_state(self):
        """!
        Encodes formula defining initial state
        @returns: Z3 formula asserting initial state
        """
        t = 0
        initial = []
        for FNode, initial_value in self.task.initial_values.items():
            fluent = self._expr_to_z3(FNode, t)
            value  = self._expr_to_z3(initial_value, t)
            initial.append(fluent == value)
        
        return initial

    # TODO: remove t, as it is not needed
    def encode_goal_state(self, t):
        """!
        Encodes formula defining goal state

        @param t: the timestep
        @returns: Z3 formula asserting propositional and numeric subgoals
        """
        goal = []
        for goal_pred in self.task.goals:
            goal.append(self._expr_to_z3(goal_pred, t + 1))
        return goal

    # TODO: remove t, as it is not needed
    def encode_actions(self, t):
        """!
        Encodes the transition function. That is, the actions.
        a -> Pre
        a -> Eff

        @param t: the timestep
        @returns: list of Z3 formulas asserting the actions
        """
        actions = []
        for grounded_action in self.task.actions:
            key = str_repr(grounded_action)
            action_var = self.up_actions_to_z3[key][t]

            # translate the action precondition
            action_pre = []
            for pre in grounded_action.preconditions:
                action_pre.append(self._expr_to_z3(pre, t))
            # translate the action effect
            action_eff = []
            for eff in grounded_action.effects:
               action_eff.append(self._expr_to_z3(eff, t))

            # the proper encoding
            action_pre = z3.And(action_pre) if len(action_pre) > 0 else z3.BoolVal(True, ctx=self.ctx)
            actions.append(z3.Implies(action_var, action_pre, ctx=self.ctx))
            action_eff = z3.And(action_eff) if len(action_eff) > 0 else z3.BoolVal(True, ctx=self.ctx)
            actions.append(z3.Implies(action_var, action_eff, ctx=self.ctx))
        return z3.And(actions)

    def encode_triggers(self, t):
        """!
        Encodes triggers (read from `task.triggers`) at timestep t.

        With cascade_bound = c, there are c-1 trigger rounds per step, each
        going from layer r to layer r+1 for r = 1 ... c-1. In every round,
        each trigger's boolean is biconditional with its precondition
        evaluated at the round's input layer; the trigger's effects, if it
        fires, are written to the round's output layer.

        For each grounded trigger e and round r:
            e_{t,r}  <->  pre(e)[layer r]
            e_{t,r}   ->  eff(e) reading from layer r and writing to layer r+1

        @param t: the timestep
        @returns: list of Z3 formulas (empty if the task has no triggers)
        """
        formulas = []
        if len(self.task.triggers) == 0: return formulas

        for round_idx in range(1, self.cascade_bound):  # rounds 1..c-1
            for grounded_trigger in self.task.triggers:
                key = str_repr(grounded_trigger)
                trigger_var = self._trigger_var_at(key, t, round_idx)

                # precondition: evaluated at layer round_idx
                trigger_pre = []
                for pre in grounded_trigger.preconditions:
                    trigger_pre.append(self._expr_to_z3(pre, t, read_layer=round_idx))
                trigger_pre = z3.And(trigger_pre) if len(trigger_pre) > 0 else z3.BoolVal(True, ctx=self.ctx)

                # biconditional: triggers fire iff their precondition holds.
                formulas.append(trigger_var == trigger_pre)

                # effects: read from layer round_idx, write to layer round_idx+1
                trigger_eff = []
                for eff in grounded_trigger.effects:
                    trigger_eff.append(self._expr_to_z3(eff, t, read_layer=round_idx, write_layer=round_idx + 1))
                    
                if len(trigger_eff) > 0:
                    trigger_eff = z3.And(trigger_eff)
                    formulas.append(z3.Implies(trigger_var, trigger_eff, ctx=self.ctx))
        return formulas

    # TODO: remove t, as it is not needed
    def encode_frame(self, t):
        """!
        Encodes the explanatory frame axiom

        basically for each fluent, to change in value it means
        that some action that can make it change has been executed
        f(x,y,z, t) != f(x,y,z, t+1) -> (a /\\ g(y)) \\/ b \\/ (c /\\ (x > 3))
        Note conditional effects are embedded in the action. 
        """
        frame = [] # the whole frame

        # for each grounded fluent, we say its different from t to t + 1
        grounded_up_fluents = [f for f, _ in self.task.initial_values.items()]
        for grounded_fluent in grounded_up_fluents:
            key    = str_repr(grounded_fluent)
            var_t  = self.up_fluent_to_z3[key][t]
            var_t1 = self.up_fluent_to_z3[key][t + 1]

            # for each possible modification
            or_actions = []
            or_actions.extend(self.frame_add[key])
            or_actions.extend(self.frame_del[key])
            or_actions.extend(self.frame_num[key])

            # simplify the list in case its empty
            if len(or_actions) == 0:
                who_can_change_fluent = z3.BoolVal(False, ctx=self.ctx)
            else:
                who_can_change_fluent = z3.Or([
                     z3.And(self._expr_to_z3(cond, t), self.up_actions_to_z3[x][t]) for (cond, x) in or_actions
                     ])

            frame.append(z3.Implies(var_t != var_t1, who_can_change_fluent, ctx=self.ctx))
            
            # ---- trigger sub-frames: one per round r = 1..c-1 ----
            if len(self.task.triggers) == 0:
                continue

            or_triggers = []
            or_triggers.extend(self.trigger_frame_add[key])
            or_triggers.extend(self.trigger_frame_del[key])
            or_triggers.extend(self.trigger_frame_num[key])

            for round_idx in range(1, self.cascade_bound):
                var_r  = self._fluent_var_at(key, t, round_idx)
                var_r1 = self._fluent_var_at(key, t, round_idx + 1)

                trigger_explanations = [
                    z3.And(self._expr_to_z3(cond, t, read_layer=round_idx),
                           self._trigger_var_at(x, t, round_idx))
                    for (cond, x) in or_triggers
                ]
                if len(trigger_explanations) == 0:
                    trigger_who = z3.BoolVal(False, ctx=self.ctx)
                else:
                    trigger_who = z3.Or(trigger_explanations)
                frame.append(z3.Implies(var_r != var_r1, trigger_who, ctx=self.ctx))
        return frame

    def _fluent_var_at(self, key, t, layer):
        """!
        Returns the Z3 variable for fluent `key` at step `t`, layer `layer`.

        Layer indexing within a step:
          0                 = pre-action state f[t]
          1, ..., c-1       = aux layers (only exist if has_triggers)
          c (= cascade_bound) = post-cascade state f[t+1]
          (when has_triggers is False, only layers 0 and 1 exist; layer 1 is
           f[t+1] directly.)
        """
        if layer == 0:
            return self.up_fluent_to_z3[key][t]
        if len(self.task.triggers) == 0:
            if layer == 1:
                return self.up_fluent_to_z3[key][t + 1]
            raise ValueError(
                f"layer {layer} is invalid when has_triggers is False")
        if layer == self.cascade_bound:
            return self.up_fluent_to_z3[key][t + 1]
        if 1 <= layer < self.cascade_bound:
            return self.up_fluent_aux_to_z3[key][t][layer - 1]
        raise ValueError(
            f"layer {layer} out of range [0, {self.cascade_bound}]")

    def _trigger_var_at(self, key, t, round_idx):
        """!
        Returns the Z3 boolean for trigger `key` in round `round_idx` of
        step `t`. round_idx ranges 1..cascade_bound-1 (round 0 is the action
        round, which has no trigger boolean).
        """
        if not (1 <= round_idx < self.cascade_bound):
            raise ValueError(
                f"round_idx {round_idx} out of range [1, {self.cascade_bound - 1}]")
        return self.up_triggers_to_z3[key][t][round_idx - 1]

    def _expr_to_z3(self, expr, t, c=None, read_layer=0, write_layer=None):
        """!
        Traverses a UP AST in in-order and converts it to a Z3 expression.

        @param expr: The tree expression node. (Can be a value, variable name, or operator)
        @param t: The timestep for the Fluents to be considered 
        @param c: The context, which can be used to take into account free params
        @param read_layer: Integer in [0, cascade_bound]. Which layer of step t
            to read fluent values from. Default 0 = the pre-action state f[t].
            Used by: action preconditions/effect-RHS (read_layer=0); trigger
            preconditions/effect-RHS in round r (read_layer=r). Propagated
            through every recursive call.
        @param write_layer: Integer in [1, cascade_bound] or None. Only
            meaningful for Effect nodes -- determines where the LHS is
            written. None defaults to cascade_bound (= f[t+1]). Action
            effects pass write_layer=1; trigger round-r effects pass r+1.
        @returns: An equivalent Z3 expression
        """
        if isinstance(expr, int):
            return z3.IntVal(expr, ctx=self.ctx)
        elif isinstance(expr, bool):
            return z3.BoolVal(expr, ctx=self.ctx)
        elif isinstance(expr, float):
            return z3.RealVal(expr, ctx=self.ctx)

        elif isinstance(expr, Effect):
            fluent_key = str_repr(expr.fluent)
            wl = write_layer if write_layer is not None else self.cascade_bound

            # LHS of the effect: where the new value is written
            lhs_var = self._fluent_var_at(fluent_key, t, wl)

            # pre-state value of the same fluent (used for INCREASE / DECREASE)
            pre_var = self._fluent_var_at(fluent_key, t, read_layer)

            # RHS expression: read from the read layer
            rhs = self._expr_to_z3(expr.value, t, c,
                                   read_layer=read_layer,
                                   write_layer=write_layer)

            eff = None
            if expr.kind == EffectKind.ASSIGN:
                eff = lhs_var == rhs
            elif expr.kind == EffectKind.INCREASE:
                eff = lhs_var == pre_var + rhs
            elif expr.kind == EffectKind.DECREASE:
                eff = lhs_var == pre_var - rhs

            if expr.is_conditional():
                cond = self._expr_to_z3(expr.condition, t, c, read_layer=read_layer)
                return z3.Implies(cond, eff, ctx=self.ctx)
            else:
                return eff

        elif isinstance(expr, FNode):
            if expr.is_object_exp():
                raise ValueError(f"{expr} should not be evaluated")
            elif expr.is_constant():
                return expr.constant_value()
            elif expr.is_or():
                return z3.Or([self._expr_to_z3(x, t, c, read_layer=read_layer) for x in expr.args])
            elif expr.is_and():
                return z3.And([self._expr_to_z3(x, t, c, read_layer=read_layer) for x in expr.args])
            elif expr.is_fluent_exp():
                return self._fluent_var_at(str_repr(expr), t, read_layer)
            elif expr.is_parameter_exp():
                raise ValueError(f"{expr} should not be evaluated")
            elif expr.is_lt():
                return self._expr_to_z3(expr.args[0], t, c, read_layer=read_layer) < self._expr_to_z3(expr.args[1], t, c, read_layer=read_layer)
            elif expr.is_le():
                return self._expr_to_z3(expr.args[0], t, c, read_layer=read_layer) <= self._expr_to_z3(expr.args[1], t, c, read_layer=read_layer)
            elif expr.is_times():
                return self._expr_to_z3(expr.args[0], t, c, read_layer=read_layer) * self._expr_to_z3(expr.args[1], t, c, read_layer=read_layer)
            elif expr.is_div():
                return self._expr_to_z3(expr.args[0], t, c, read_layer=read_layer) / self._expr_to_z3(expr.args[1], t, c, read_layer=read_layer)
            elif expr.is_plus():
                return z3.Sum([self._expr_to_z3(x, t, c, read_layer=read_layer) for x in expr.args])
            elif expr.is_minus():
                return self._expr_to_z3(expr.args[0], t, c, read_layer=read_layer) - self._expr_to_z3(expr.args[1], t, c, read_layer=read_layer)
            elif expr.is_not():
                return z3.Not(self._expr_to_z3(expr.args[0], t, c, read_layer=read_layer))
            elif expr.is_equals():
                return self._expr_to_z3(expr.args[0], t, c, read_layer=read_layer) == self._expr_to_z3(expr.args[1], t, c, read_layer=read_layer)
            elif expr.is_implies():
                return z3.Implies(self._expr_to_z3(expr.args[0], t, c, read_layer=read_layer), self._expr_to_z3(expr.args[1], t, c, read_layer=read_layer))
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
    def __init__(self, task):
        super().__init__("seq", task, LinearModifier(), parallel=False)


class EncoderForall(EncoderGrounded):
    """
    Forall-step encoding, allowing parallelisation in a real-world manner by permitting multiple
    actions per step.
    """
    def __init__(self, task):
        super().__init__("parForall", task, 
                         ParallelModifier(MutexSemantics.FORALL, lazy=False), parallel=True)

class EncoderExists(EncoderGrounded):
    """
    Exists-step encoding allowing a more relaxed parallelisation than forall.
    """
    def __init__(self, task):
        super().__init__("parExists", task, 
                         ParallelModifier(MutexSemantics.EXISTS, lazy=False), parallel=True)

class EncoderForallLazy(EncoderGrounded):
    """
    Lazy Forall-step encoding, initially adds no interference mutexes and determines
    when to add them lazily
    """
    def __init__(self, task):
        super().__init__("parLazyForall", task, 
                         ParallelModifier(MutexSemantics.FORALL, lazy=True), parallel=True)

class EncoderExistsLazy(EncoderGrounded):
    """
    Lazy Exists-step encoding, initially adds no interference mutexes and determines
    when to add them lazily
    """
    def __init__(self, task):
        super().__init__("parLazyExists", task,
                         ParallelModifier(MutexSemantics.EXISTS, lazy=True), parallel=True)
