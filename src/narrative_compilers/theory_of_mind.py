# This compiler should create a copy for the state variables for each character.
"""This module defines the dnf remover class."""

from collections import OrderedDict, defaultdict
from copy import deepcopy
from itertools import chain
from fractions import Fraction

import unified_planning as up
import unified_planning.engines as engines
from unified_planning.engines.mixins.compiler import CompilationKind, CompilerMixin
from unified_planning.shortcuts import OperatorKind, UserType, Object
from unified_planning.engines.compilers.utils import (
    lift_action_instance,
    create_action_with_given_subs,
)
from unified_planning.model.walkers import Substituter
from unified_planning.model.walkers import ExpressionQuantifiersRemover
from unified_planning.engines.results import CompilerResult
from unified_planning.model import (
    AbstractProblem,
    FNode,
    Fluent,
    Effect,
    Problem,
    BoolExpression,
    NumericConstant,
    InstantaneousAction,
    DurativeAction,
    TimeInterval,
    Timing,
    Action,
    ProblemKind,
    Oversubscription,
    TemporalOversubscription,
    generate_causal_graph,
    types
)
from unified_planning.model.fluent import get_all_fluent_exp
from unified_planning.model.variable import Variable
from unified_planning.model.problem_kind_versioning import LATEST_PROBLEM_KIND_VERSION
from unified_planning.model.walkers.dag import DagWalker
from typing import Iterator, List, Optional, Tuple, Dict, cast
from itertools import product
from functools import partial
from unified_planning.model.parameter import Parameter

from enum import Enum

class TheoryOfMindCompiler(engines.engine.Engine, CompilerMixin):
    """
    This compiler creates the missing believes facts to easy stuff for the grounder.
    """

    def __init__(self):
        engines.engine.Engine.__init__(self)
        CompilerMixin.__init__(self, None)

    @property
    def name(self):
        return "TheoryOfMindCompiler"

    @staticmethod
    def supported_kind() -> ProblemKind:
        supported_kind = ProblemKind(version=LATEST_PROBLEM_KIND_VERSION)
        supported_kind.set_problem_class("ACTION_BASED")
        supported_kind.set_typing("FLAT_TYPING")
        supported_kind.set_typing("HIERARCHICAL_TYPING")
        supported_kind.set_parameters("BOOL_FLUENT_PARAMETERS")
        supported_kind.set_parameters("BOUNDED_INT_FLUENT_PARAMETERS")
        supported_kind.set_parameters("BOOL_ACTION_PARAMETERS")
        supported_kind.set_parameters("BOUNDED_INT_ACTION_PARAMETERS")
        supported_kind.set_parameters("UNBOUNDED_INT_ACTION_PARAMETERS")
        supported_kind.set_parameters("REAL_ACTION_PARAMETERS")
        supported_kind.set_numbers("BOUNDED_TYPES")
        supported_kind.set_problem_type("SIMPLE_NUMERIC_PLANNING")
        supported_kind.set_problem_type("GENERAL_NUMERIC_PLANNING")
        supported_kind.set_fluents_type("INT_FLUENTS")
        supported_kind.set_fluents_type("REAL_FLUENTS")
        supported_kind.set_fluents_type("OBJECT_FLUENTS")
        supported_kind.set_conditions_kind("NEGATIVE_CONDITIONS")
        supported_kind.set_conditions_kind("DISJUNCTIVE_CONDITIONS")
        supported_kind.set_conditions_kind("EQUALITIES")
        supported_kind.set_conditions_kind("EXISTENTIAL_CONDITIONS")
        supported_kind.set_conditions_kind("UNIVERSAL_CONDITIONS")
        supported_kind.set_effects_kind("CONDITIONAL_EFFECTS")
        supported_kind.set_effects_kind("INCREASE_EFFECTS")
        supported_kind.set_effects_kind("DECREASE_EFFECTS")
        supported_kind.set_effects_kind("STATIC_FLUENTS_IN_BOOLEAN_ASSIGNMENTS")
        supported_kind.set_effects_kind("STATIC_FLUENTS_IN_NUMERIC_ASSIGNMENTS")
        supported_kind.set_effects_kind("STATIC_FLUENTS_IN_OBJECT_ASSIGNMENTS")
        supported_kind.set_effects_kind("FLUENTS_IN_BOOLEAN_ASSIGNMENTS")
        supported_kind.set_effects_kind("FLUENTS_IN_NUMERIC_ASSIGNMENTS")
        supported_kind.set_effects_kind("FLUENTS_IN_OBJECT_ASSIGNMENTS")
        supported_kind.set_effects_kind("FORALL_EFFECTS")
        supported_kind.set_simulated_entities("SIMULATED_EFFECTS")
        supported_kind.set_quality_metrics("ACTIONS_COST")
        supported_kind.set_actions_cost_kind("STATIC_FLUENTS_IN_ACTIONS_COST")
        supported_kind.set_actions_cost_kind("FLUENTS_IN_ACTIONS_COST")
        supported_kind.set_quality_metrics("PLAN_LENGTH")
        supported_kind.set_quality_metrics("MAKESPAN")
        supported_kind.set_quality_metrics("FINAL_VALUE")
        supported_kind.set_actions_cost_kind("INT_NUMBERS_IN_ACTIONS_COST")
        supported_kind.set_actions_cost_kind("REAL_NUMBERS_IN_ACTIONS_COST")
        supported_kind.set_oversubscription_kind("INT_NUMBERS_IN_OVERSUBSCRIPTION")
        supported_kind.set_oversubscription_kind("REAL_NUMBERS_IN_OVERSUBSCRIPTION")
        return supported_kind

    @staticmethod
    def supports(problem_kind):
        return problem_kind <= TheoryOfMindCompiler.supported_kind()

    @staticmethod
    def supports_compilation(compilation_kind: CompilationKind) -> bool:
        return True

    @staticmethod
    def resulting_problem_kind(
        problem_kind: ProblemKind, compilation_kind: Optional[CompilationKind] = None
    ) -> ProblemKind:
        new_kind = problem_kind.clone()
        return new_kind

    def _compile(
        self,
        problem: "up.model.AbstractProblem",
        compilation_kind: Optional[CompilationKind] = None,
    ) -> CompilerResult:
        assert isinstance(problem, Problem)

        self.trace_back_map: Dict[Action, Tuple[Action, List[FNode]]] = {}
        new_problem = problem.clone()
        new_problem.name = f"{problem.name}-tom"
        
        self._env = new_problem.environment
        self._tm  = new_problem.environment.type_manager
        self._em  = new_problem.environment.expression_manager
        
        self.parameter_obj = up.model.parameter.Parameter
        self.actor_type = next(filter(lambda t: t.name == 'character', problem.user_types), None)
        assert self.actor_type is not None, "There should be a character type defined in the problem."
        self._story_characters = list(filter(lambda o: o.type == self.actor_type, problem.all_objects))
        
        # first create character beliefs fluents.
        self._create_character_believe_world_predicates(new_problem)
        
        # second step, match the init value for the mental ones also.
        self._update_init_believes_values(new_problem)
        
        # third step is related to the characters' utilities, 
        # we need to create two fluents, one holding the actual utility value based on the world's state
        # and the second one is used by the character during their mental planning for their utility estimation.
        self._create_characters_utility_fluents(new_problem)

        # fourth step, in sabre actors need to consent to actions.
        # To represent this, we need to have a justification fluent for each action.
        # so we will create constant objects for each action and a justified-action fluent that will be updated by the actions' effects and will be used as a precondition for the consent action.
        self._add_action_justified_fluent(new_problem)
        
        # fifth step is to compile out the observing conditions by making them effects that update the believes 
        # fluents that this action, then remove any quantifiers
        self._compile_observing_actions(new_problem)
        
        # sixth step is to compile the conseting attribute for each action.
        # this will be done by creating a copy of the action for each consenting character and remove the attribute
        # from the action. Note that these actions will be used for the mental action planning only,
        # so they will be using the mental-believes fluents for their preconditions and effects.
        self._compile_consenting_actions(new_problem)
        
        # TODO: seventh step, we need to have an action that seeds the mental beliefs with the current beleive.
        # this action will be helpful because for every step we will force the solver to enable this action and thus make sure 
        # that the mental beliefs are always up to date with the real believes before doing their simulation.
        self._create_mental_believes_reset_action(new_problem)

        # TODO: eigth step, we need to compute the utility as axioms ?!


        pass

        # now we need to flattern the expressions in the problem.
        # this will allow us to easily ground the problem later.
        _flatterned_problem = self._flattern(new_problem)
        

        # TODO: I'll need to rethink this.
        # # The TOM compiler only adds believes-* fluents; action shapes are
        # # unchanged. For each cloned action we record the original lifted
        # # action with an identity parameter template -- the lifter just swaps
        # # the action object and passes actual_parameters through.
        # for new_action in new_problem.actions:
        #     original_action = next(
        #         a for a in problem.actions if a.name == new_action.name
        #     )
        #     template = [
        #         self._em.ParameterExp(new_action.parameter(p.name))
        #         for p in original_action.parameters
        #     ]
        #     self.trace_back_map[new_action] = (original_action, template)

        return CompilerResult(
            _flatterned_problem,
            partial(lift_action_instance, map=self.trace_back_map),
            engine_name=self.name,
        )
    
    def _create_mental_believes_reset_action(self, problem):
        # The aim for this method is to create actions that resets seeds for mental predicates.
        _believes_fluents        = sorted(list(filter(lambda f: f.name == 'believes', problem.fluents)), key=lambda f: f.signature[1].name)
        _mental_believes_fluents = sorted(list(filter(lambda f: f.name == 'mental-believes', problem.fluents)), key=lambda f: f.signature[1].name)
        for idx, fluent in enumerate(filter(lambda f: f.name not in ['believes', 'mental-believes'], problem.fluents)):
            if fluent.name in ['character-justified-action']: 
                continue
            _parameters = OrderedDict()
            _actor_var = self.parameter_obj(f'actor-{str(self.actor_type)}', self.actor_type, self._env)
            _parameters[_actor_var.name] = _actor_var.type
            if fluent.type.is_bool_type():
                _fluents_var = [self.parameter_obj(f'{fluent.name}-{p.name}', p.type, self._env) for p in fluent.signature]
                for p in _fluents_var:
                    _parameters[p.name] = p.type
                _reset_action = InstantaneousAction(f'reset-mental-believes-{fluent.name}', _parameters, self._env)
                _believe_fluent = next(filter(lambda f: f.name == 'believes' and f.signature[1].name == fluent.name, _believes_fluents), None)
                _mental_believes_fluent = next(filter(lambda f: f.name == 'mental-believes' and f.signature[1].name == fluent.name, _mental_believes_fluents), None)

                _believe_exp = self._em.FluentExp(_believe_fluent, [_actor_var, self._em.FluentExp(fluent, _fluents_var)])
                _mental_exp  = self._em.FluentExp(_mental_believes_fluent, [_actor_var, self._em.FluentExp(fluent, _fluents_var)])

                _reset_action.add_effect(_mental_exp, self._em.TRUE(), _believe_exp, [])
                _reset_action.add_effect(_mental_exp, self._em.FALSE(), self._em.Not(_believe_exp), [])
            
            elif fluent.name in ['character-mental-believes-utility', 'character-mental-believes-utility-start']:
                _character_utility_fluent = next(filter(lambda f: f.name == 'character-utility', problem.fluents), None)
                _character_mental_believes_utility_fluent = next(filter(lambda f: f.name == fluent.name, problem.fluents), None)
                _reset_action = InstantaneousAction(f'reset-mental-believes-{fluent.name}', OrderedDict({_actor_var.name: _actor_var.type}), self._env)
                _believe_exp = self._em.FluentExp(_character_utility_fluent, [_actor_var])
                _mental_exp  = self._em.FluentExp(_character_mental_believes_utility_fluent, [_actor_var])
                _reset_action.add_effect(_mental_exp, _believe_exp)
            elif fluent.name in ['character-utility']:
                pass # skip this one.
            else:
                assert False, f"Unhandled fluent type {fluent.type} for mental believes reset action. Only boolean fluents are supported for now."
            problem.add_must_do_action(_reset_action)    
        pass
        
    def _create_character_believe_world_predicates(self, problem):
        # The aim from this method is to create believe world predicates,
        # that are updated by the triggers and actions effects.
        # Also, it would create another copy of these predicates that will be used 
        # for their internal planning state.
        defined_in_believes = list(map(lambda f: f.signature[1].name, filter(lambda f: f.name in ['believes'], problem.fluents)))
        not_defined_in_believes = set(f.name for f in problem.fluents) - set(defined_in_believes + ['believes'])
        
        for f in not_defined_in_believes:
            # fluent  = up.model.Fluent('believes', self._tm.BoolType(), params, self._env)
            params  = []
            params += [self.parameter_obj(f'actor-{str(self.actor_type)}', self.actor_type, self._env)]
            fluent = next(filter(lambda o: o.name == f, problem.fluents), None)
            assert fluent is not None, f"The fluent {f} should be defined in the problem"
            if not fluent.type.is_bool_type(): continue
            params += [self.parameter_obj(fluent.name, fluent.type, self._env)]
            problem.add_fluent(up.model.Fluent('believes', self._tm.BoolType(), params, self._env))
            problem.add_fluent(up.model.Fluent('mental-believes', self._tm.BoolType(), params, self._env))
        
        # create the mental-believes fluents for the fluents that are already defined in believes. This is for the believe-actions to operate on the mental copy of the beliefs.
        for f in defined_in_believes:
            # we need to change the signature of the believes fluent to add the actor parameter.
            old_fluent = next(filter(lambda o: o.name == 'believes' and o.signature[1].name == f, problem.fluents), None)
            assert old_fluent is not None, f"The fluent believes with signature {f} should be defined in the problem"
            params  = []
            params += [self.parameter_obj(f'actor-{str(self.actor_type)}', self.actor_type, self._env)]
            params += [self.parameter_obj(f, old_fluent.type, self._env)]
            problem.add_fluent(up.model.Fluent('mental-believes', self._tm.BoolType(), params, self._env))

        assert len(problem.fluents) == len(set(problem.fluents)), "There should be no duplicate fluents in the problem."
        assert len(list(filter(lambda f: f.name == 'believes', problem.fluents))) == len(list(filter(lambda f: f.name == 'mental-believes', problem.fluents))), "There should be the same number of believes and mental-believes fluents in the problem."

    def _update_init_believes_values(self, problem):
        # this method matches the same values for believes fluents in the initial state
        # to their mental copies.
        _to_update_fluents_values = set()
        for fluent, value in problem.explicit_initial_values.items():
            if fluent._content.payload.name in ['believes']: continue
            if fluent.type.is_bool_type():
                if value.is_false(): continue  # we can skip the false believes, as the default value for the mental copy will be false, so we only need to update the true ones.
                _believe_fluent = next(filter(lambda f: f.name == 'believes' and f.signature[1].name == fluent._content.payload.name, problem.fluents), None)
                # _mental_believe_fluent = next(filter(lambda f: f.name == 'mental-believes' and f.signature[1].name == fluent._content.payload.name, problem.fluents), None)
                assert _believe_fluent is not None, f"The believes fluent for {fluent} should be defined in the problem"
                # assert _mental_believe_fluent is not None, f"The mental-believes fluent for {fluent} should be defined in the problem"
                for character in self._story_characters:
                    _believe_exp = self._em.FluentExp(_believe_fluent, [self._em.ObjectExp(character), fluent])
                    # _mental_exp  = self._em.FluentExp(_mental_believe_fluent, [self._em.ObjectExp(character), fluent])
                    _to_update_fluents_values.add(((_believe_exp, value)))
                    # _to_update_fluents_values.add(((_mental_exp, value)))
            elif fluent._content.payload.name in ['character-utility']:
                pass
        pass
        for fluent, value in _to_update_fluents_values:
            if fluent in problem.explicit_initial_values:
                if value != problem.explicit_initial_values[fluent]:
                    continue # if there is a conflict between the believes initial value and the computed ones.    
            problem.set_initial_value(fluent, value)
        pass
                
        # for fluent, value in filter(lambda i: i[0]._content.payload.name == 'believes', problem.explicit_initial_values.items()):
        #     if fluent.args[1].is_bool_constant(): continue  # skip the believes-(true/false) fluents, they don't have a mental copy.
        #     mental_fluent = next(filter(lambda f: f.name == 'mental-believes' and f.signature[1].name == fluent.args[1]._content.payload.name, problem.fluents), None)
        #     assert mental_fluent is not None, f"The mental-believes fluent for {fluent} should be defined in the problem"
        #     _to_update_fluents_values.append((mental_fluent, fluent, value))
        
        # for mental_fluent, fluent, value in _to_update_fluents_values:
        #     problem.set_initial_value(self._em.FluentExp(mental_fluent, fluent.args), value)
        
        # TODO: This is a question that I have no answer to for now.
        # Do we need to match the initial state to the believes and don't rely
        # on the problem instance to do this for us.
    
    def _create_characters_utility_fluents(self, problem):
        
        _updated_utilities = []
        
        for utility in problem.characters_utility:
            _new_utility = utility.clone()
            _new_utility.clear_effects()
            for eff in utility.effects:
                if eff.is_forall():
                    assert False, f"Utility functions with quantifiers are not supported in the TOM compiler. Found in utility {utility} with effect {eff}"
                # Dispatch on effect kind: the default add_effect produces an
                # ASSIGN, which silently drops INCREASE/DECREASE semantics and
                # collapses utility sums into single-branch picks.
                if eff.kind == up.model.EffectKind.INCREASE:
                    _new_utility.add_increase_effect(eff.fluent, eff.value, eff.condition, eff.forall)
                elif eff.kind == up.model.EffectKind.DECREASE:
                    _new_utility.add_decrease_effect(eff.fluent, eff.value, eff.condition, eff.forall)
                else:
                    _new_utility.add_effect(eff.fluent, eff.value, eff.condition, eff.forall)
            _updated_utilities.append(_new_utility)
        
        problem.clear_characters_utility()
        for u in _updated_utilities:
            problem.add_characters_utility(u)
        
        # now we need to add a fluent to represent the characters' belivees utilities.
        _utility_fluent = next(filter(lambda f: f.name == 'character-utility', problem.fluents), None)
        
        _added_new_utility_fluents = []
        for newfluentnames in ['character-mental-believes-utility', 'character-mental-believes-utility-start']:
            _character_beleive_utility_fluent = next(filter(lambda f: f.name == newfluentnames, problem.fluents), None)
            assert _character_beleive_utility_fluent is None, f"There should be no fluent named {newfluentnames} in the problem before creating it."
            utility_fluent = up.model.Fluent(newfluentnames, _utility_fluent.type, [self.parameter_obj('actor', self.actor_type, self._env)], self._env)
            problem.add_fluent(utility_fluent)
            _added_new_utility_fluents.append(utility_fluent)
        
        _character_utility_fluent = next(filter(lambda f: f.name == 'character-utility', problem.fluents), None)
        assert _character_utility_fluent is not None, "There should be a character-utility fluent defined in the problem"
        
        for character in filter(lambda o: o.type == self.actor_type, problem.all_objects):
            _value = problem.initial_values[self._em.FluentExp(_character_utility_fluent, [character])]
            for f in _added_new_utility_fluents:
                problem.set_initial_value(self._em.FluentExp(f, [character]), _value)
    
    def _compile_observing_actions(self, problem):
        
        _compiled_actions = []
        for action in problem.actions:
            new_action = self._compile_observing(action, problem)
            new_action = self._compile_gating(new_action, problem)
            _compiled_actions.append(new_action)
        
        problem.clear_actions()
        for a in _compiled_actions:
            problem.add_action(a)

    def _compile_observing(self, action: Action, problem: Problem) -> Action:
        new_action = action.clone()

        if len(action.observing_preconditions) == 0:
            return new_action

        assert len(action.observing_preconditions) == 1, (
            f"Action {action.name} has {len(action.observing_preconditions)} observing "
            "predicates; only one is supported."
        )

        condition = next(iter(action.observing_preconditions))
        assert condition.node_type == OperatorKind.FORALL, (
            f"Action {action.name} :observing must be a (forall ...) expression; "
            f"got {condition.node_type}."
        )

        new_action.clear_observing()

        obs_vars = condition._content.payload
        obs_var  = obs_vars[0]
        obs_body = condition.args[0]

        for eff in action.effects:
            _eff_fluent = eff.fluent._content.payload
            problem_fluent = next(
                filter(
                    lambda f: f.name == 'believes' and f.signature[1].name == _eff_fluent.name,
                    problem.fluents,
                ),
                None,
            )
            assert problem_fluent is not None, (
                f"The believes fluent for {_eff_fluent} should be defined in the problem."
            )

            new_fluent = self._em.FluentExp(problem_fluent, [obs_var, eff.fluent])
            new_value  = eff.value
            new_cond   = (
                self._em.And(obs_body, eff.condition)
                if not eff.condition.is_true()
                else obs_body
            )

            new_action.add_effect(new_fluent, new_value, new_cond, obs_vars)

        return self._remove_quantifiers_from_action(new_action, problem)
    
    def _compile_gating(self, action: Action, problem: Problem) -> Action:
        _new_action = action.clone()
        # _new_action.clear_actors()
        _justified_action_fluent = next(filter(lambda f: f.name == 'character-justified-action', problem.fluents), None)
        assert _justified_action_fluent is not None, "There should be a character-justified-action fluent defined in the problem"
        _action_constant = next(filter(lambda o: o.name == f'action-constant-{action.name}', problem.all_objects), None)
        assert _action_constant is not None, "There should be an action constant defined for the action"

        _actors = list(a[1] for a in action.actors)
        for actor in _actors:
            _justify_action_exp = self._em.FluentExp(_justified_action_fluent, [actor, _action_constant])
            _new_action.add_precondition(_justify_action_exp)
        return _new_action
    
    def _add_action_justified_fluent(self, problem):
        action_name_type = UserType("action-name")
        for a in problem.actions:
            problem.add_object(Object(f'action-constant-{a.name}', action_name_type))

        justified_action_fluent = next(filter(lambda f: f.name == 'character-justified-action', problem.fluents), None)
        assert justified_action_fluent is None, "There should be no fluent named character-justified-action in the problem before creating it."
        justified_action_fluent = up.model.Fluent('character-justified-action', self._tm.BoolType(), [self.parameter_obj('actor', self.actor_type, self._env), self.parameter_obj('action-name', action_name_type, self._env)], self._env)
        problem.add_fluent(justified_action_fluent)
    
    def _remove_quantifiers_from_action(self, action, problem):
        expression_quantifier_remover = ExpressionQuantifiersRemover(
            problem.environment
        )
        original_action = problem.action(action.name)
        assert isinstance(original_action, InstantaneousAction)
        action.clear_preconditions()
        for p in original_action.preconditions:
            action.add_precondition(
                expression_quantifier_remover.remove_quantifiers(p, problem)
            )
        original_effects = action.effects
        action.clear_effects()
        for effect in original_effects:
            for e in effect.expand_effect(problem):
                if e.is_conditional():
                    e.set_condition(
                        expression_quantifier_remover.remove_quantifiers(
                            e.condition, problem
                        ).simplify()
                    )
                e.set_value(
                    expression_quantifier_remover.remove_quantifiers(
                        e.value, problem
                    )
                )
                if not e.condition.is_false():
                    action._add_effect_instance(e)
        return action
            
    def _compile_consenting_actions(self, problem):
        # all what we care about here that we clustered the actors actions togther and partially grounded them.
        _ = list(map(lambda a: self._create_believe_action(a, problem), problem.actions))
        _ = list(map(lambda a: self._create_believe_trigger(a, problem), problem.actions))
        _ = list(map(lambda a: self._create_believe_utility(a, problem), problem.characters_utility))
    
    def _create_believe_action(self, action: Action, problem: Problem) -> List[Action]:
        # The aim for this function is to group actions per character and create a new copy for each
        # character to plan based on the mental-believes fluents.
        _story_characters = list(filter(lambda o: o.type == self.actor_type, problem.all_objects))
        assert len(_story_characters) > 0, "There should be at least one character defined in the problem to create consenting actions."
        sub = Substituter(self._env)
        for idx, actor in action.actors:
            for character in _story_characters:
                _new_action_template = self._create_believe_action_on_believes(actor, action, problem)
                _new_action_name = f"{character.name}-does-on-believes-{action.name}"
                _new_action_parameters = OrderedDict()
                for p in filter(lambda p: p != actor, _new_action_template.parameters):
                    _new_action_parameters[p.name] = p.type    
                _preconditions = list(map(lambda p: sub.substitute(p, {actor: character}), _new_action_template.preconditions))      
                _effects = list(map(lambda e: Effect(sub.substitute(e.fluent, {actor: character}), sub.substitute(e.value, {actor: character}), sub.substitute(e.condition, {actor: character}), e.forall), _new_action_template.effects))
                character_action = InstantaneousAction(_new_action_name, _new_action_parameters, self._env)
                for p in _preconditions:
                    character_action.add_precondition(p)
                for e in _effects:
                    character_action._add_effect_instance(e)
                problem.add_believe_action(character, character_action)
        return None
        
    def _create_believe_action_on_believes(self, actor, action, problem):
        new_a = action.clone()
        new_a.clear_preconditions()
        new_a.clear_effects()
        new_a.clear_actors()
        new_a.clear_observing()
        for p in action.preconditions:
            # we need to extract all predicates for a precondition.
            updated_p = self._substitute_believes(p, actor, problem)
            new_a.add_precondition(updated_p)
        for e in action.effects:
            new_a.add_effect(self._substitute_believes(e.fluent, actor, problem), self._substitute_believes(e.value, actor, problem), self._substitute_believes(e.condition, actor, problem), self._substitute_believes(e.forall, actor, problem))
        
        # TODO: Add the justified action as an effect,
        _justified_action_fluent = next(filter(lambda f: f.name == 'character-justified-action', problem.fluents), None)
        assert _justified_action_fluent is not None, "There should be a character-justified-action fluent defined in the problem"
        _action_constant = next(filter(lambda o: o.name == f'action-constant-{action.name}', problem.all_objects), None)
        assert _action_constant is not None, "There should be an action constant defined for the action"

        
        _character_utility_start = next(filter(lambda f: f.name == 'character-mental-believes-utility-start', problem.fluents), None)
        _character_utility = next(filter(lambda f: f.name == 'character-mental-believes-utility', problem.fluents), None)
        assert _character_utility_start is not None, "There should be a character-mental-believes-utility-start fluent defined in the problem"
        assert _character_utility is not None, "There should be a character-mental-believes-utility fluent defined in the problem"
        
        _justify_action_exp = self._em.FluentExp(_justified_action_fluent, [actor, _action_constant])
        _character_start_utility_exp = self._em.FluentExp(_character_utility_start, [actor])
        _character_utility_exp = self._em.FluentExp(_character_utility, [actor])
        _cond = self._em.GT(_character_utility_exp, _character_start_utility_exp)
        new_a.add_effect(_justify_action_exp, self._em.TRUE(), _cond)

        return new_a
    
    def _create_believe_trigger(self, action: Action, problem: Problem) -> List[Action]:
        # The aim for this function is to group actions per character and create a new copy for each
        # character to plan based on the mental-believes fluents.
        _story_characters = list(filter(lambda o: o.type == self.actor_type, problem.all_objects))
        assert len(_story_characters) > 0, "There should be at least one character defined in the problem to create consenting actions."
        sub = Substituter(self._env)
        for idx, actor in action.actors:
            for character in _story_characters:
                _new_action_template = self._create_believe_trigger_on_believes(actor, action, problem)
                _new_action_name = f"{character.name}-triggers-{action.name}"
                _new_action_parameters = OrderedDict()
                for p in filter(lambda p: p != actor, _new_action_template.parameters):
                    _new_action_parameters[p.name] = p.type
                
                _preconditions = list(map(lambda p: sub.substitute(p, {actor: character}), _new_action_template.preconditions))      
                _effects = list(map(lambda e: Effect(sub.substitute(e.fluent, {actor: character}), sub.substitute(e.value, {actor: character}), sub.substitute(e.condition, {actor: character}), e.forall), _new_action_template.effects))
                character_action = InstantaneousAction(_new_action_name, _new_action_parameters, self._env)
                for p in _preconditions:
                    character_action.add_precondition(p)
                for e in _effects:
                    character_action._add_effect_instance(e)
                problem.add_believe_trigger(character, character_action)
        return None
    
    def _create_believe_trigger_on_believes(self, actor, trigger, problem):
        new_a = trigger.clone()
        new_a.clear_preconditions()
        new_a.clear_effects()
        for p in trigger.preconditions:
            # we need to extract all predicates for a precondition.
            updated_p = self._substitute_believes(p, actor, problem)
            new_a.add_precondition(updated_p)
        for e in trigger.effects:
            new_a.add_effect(self._substitute_believes(e.fluent, actor, problem), self._substitute_believes(e.value, actor, problem), self._substitute_believes(e.condition, actor, problem), self._substitute_believes(e.forall, actor, problem))
        return new_a
    
    def _create_believe_utility(self, utility: Action, problem: Problem) -> List[Action]:
        pass
        # _new_utility = utility.clone()
        # _new_utility.name = f"{utility.name}-mental-believes"
        # char = next(filter(lambda c: c.name in _new_utility.name, self._story_characters), None)
        # _new_utility.clear_effects()
        # for e in utility.effects:
        #     _fluent = self._substitute_believes(e.fluent, char, problem)
        #     _value  = self._substitute_believes(e.value, char, problem)
        #     _cond   = self._substitute_believes(e.condition, char, problem)
        #     _new_utility.add_effect(_fluent, _value, _cond, e.forall)
        
        #     pass
        # problem.add_believe_utility(_new_utility)
        

    def _substitute_believes(self, expr: FNode, actor: Parameter, problem: Problem) -> FNode:
        # Believe-actions operate on the mental copy of the actor's beliefs,
        # not the real `believes` fluents. Real beliefs are owned by the real
        # timeline (updated by observing/triggers); the mental layer is the
        # character's hypothetical scratch space and never writes back to
        # `believes`. We therefore wrap world facts with `mental-believes`
        # here -- and pass through anything already wrapped in either kind.
        if isinstance(expr, (tuple, list)):
            return type(expr)(self._substitute_believes(e, actor, problem) for e in expr)
        elif expr.is_fluent_exp():
            if expr.fluent().name in ['mental-believes', 'character-justified-action']:
                return expr
            
            if expr.fluent().name in ['believes']:

                _believe_arg_name = expr.args[1].args[0]._content.payload.name if expr.args[1].is_not() else expr.args[1]._content.payload.name
                
                mental_believes_fluent = next(
                    filter(
                        lambda f: f.name == 'mental-believes' and f.signature[1].name == _believe_arg_name,
                        problem.fluents,
                    ),
                    None,
                )
                assert mental_believes_fluent is not None, f"The mental-believes fluent for {expr.args[1]} should be defined in the problem."
                return self._em.FluentExp(mental_believes_fluent, list(expr.args))
            
            mental_believes_fluent = next(
                filter(
                    lambda f: f.name == 'mental-believes' and f.signature[1].name == expr._content.payload.name,
                    problem.fluents,
                ),
                None,
            )
            assert mental_believes_fluent is not None, f"The mental-believes fluent for {expr._content.payload.name} should be defined in the problem."
            return self._em.FluentExp(mental_believes_fluent, [self._em.ParameterExp(actor), expr])
        elif expr.is_parameter_exp() or expr.is_object_exp():
            return expr
        elif expr.is_and():
            return self._em.And(*[self._substitute_believes(c, actor, problem) for c in expr.args])
        elif expr.is_or():
            return self._em.Or(*[self._substitute_believes(c, actor, problem) for c in expr.args])
        elif expr.is_not():
            return self._em.Not(self._substitute_believes(expr.args[0], actor, problem))
        elif expr.is_implies():
            return self._em.Implies(self._substitute_believes(expr.args[0], actor, problem), self._substitute_believes(expr.args[1], actor, problem))
        elif expr.is_equals():
            return self._em.Equals(self._substitute_believes(expr.args[0], actor, problem), self._substitute_believes(expr.args[1], actor, problem))
        elif expr.is_bool_constant() or expr.is_int_constant() or expr.is_real_constant():
            return expr
        else:
            raise NotImplementedError(f"_substitute_believes: Unsupported expression type: {expr}")
    
    def _flattern(
        self,
        problem: "up.model.AbstractProblem",
    ) -> Problem:
        assert isinstance(problem, Problem)
        self.trace_back_map: Dict[Action, Tuple[Action, List[FNode]]] = {}
        # new_problem = new_p = Problem(f"{problem.name}-tom", problem._env)
        new_problem = problem.clone()  # clone the problem to keep the same environment and types.
        new_problem.name = f"{problem.name}"
        new_problem.clear_actions()
        new_problem.clear_events()
        new_problem.clear_fluents()
        new_problem._initial_value.clear()
        new_problem.clear_goals()
        new_problem.clear_processes()
        new_problem.clear_triggers()
        new_problem.clear_believe_actions()
        new_problem.clear_believe_triggers()
        new_problem.clear_must_do_actions()
        
        self._env = new_problem.environment
        self._tm  = new_problem.environment.type_manager
        self._em  = new_problem.environment.expression_manager
        
        # Fluents
        for fluent in problem.fluents:
            new_problem.add_fluent(self._flattern_fluent(fluent, new_problem))
        
        # Actions
        for action in problem.actions:
            new_action = self._adapt_action(action, new_problem)
            new_problem.add_action(new_action)
            # Flattening rewrites believes(c, P) into believes-P(c, args)
            # inside expressions, but action names and parameters are
            # preserved -- so the trace template is identity.
            template = [
                self._em.ParameterExp(new_action.parameter(p.name))
                for p in action.parameters
            ]
            self.trace_back_map[new_action] = (action, template)
        
        # Triggers
        for trigger in problem.triggers:
            new_problem.add_trigger(self._adapt_action(trigger, new_problem))

        # believe triggers.
        for character, triggers in problem.believe_triggers.items():
            for trigger in triggers:
                new_problem.add_believe_trigger(character, self._adapt_action(trigger, new_problem))

        # Believe actions — pre/eff still reference the un-flattened
        # believes(actor, P) fluent that clear_fluents() above wiped, so
        # they need the same expression rewrite as actions/triggers.
        for character, believe_actions in problem.believe_actions.items():
            for believe_action in believe_actions:
                new_problem.add_believe_action(character, self._adapt_action(believe_action, new_problem))

        # reset mental actions.
        for reset_action in problem.must_do_actions:
            new_problem.add_must_do_action(self._adapt_action(reset_action, new_problem))

        # Initial state
        for fluent_expr, value in problem.initial_values.items():
            # if not value.bool_constant_value(): continue  # skip false fluents in initial state
            _flattern_fluent = self._flattern_expr(fluent_expr, new_problem)
            new_problem.set_initial_value(_flattern_fluent.args[0] if _flattern_fluent.is_not() else _flattern_fluent, value)
        
        # Goals
        for goal in problem.goals:
            flattened_goal = self._flattern_expr(goal, new_problem)
            new_problem.add_goal(flattened_goal)
        
        return new_problem

    def _adapt_action(self, action, problem):
        updated_action = action.clone()
        updated_action.clear_preconditions()
        updated_action.clear_effects()
        for pre in action.preconditions:
            updated_action.add_precondition(self._flattern_expr(pre, problem))
        for eff in action.effects:
            if eff.fluent._content.payload.name in ['intends', 'delegates', 'justifies', 'believes', 'mental-believes']:
                _flattern_fluent = self._flattern_expr(eff.fluent, problem)
                # The flattened expression may carry an outer Not (when the inner fact
                # was negated, e.g. believes(c, not P) -> Not(believes-P(c))). That
                # structural negation flips eff.value: assigning Not(X) := v is the
                # same as assigning X := !v.
                if _flattern_fluent.is_not():
                    _flattern_fluent = _flattern_fluent.args[0]
                    _value = self._em.FALSE() if eff.value.is_true() else self._em.TRUE()
                else:
                    _value = eff.value
                _conditional_effect = self._flattern_expr(eff.condition, problem)
                updated_action.add_effect(_flattern_fluent, _value, _conditional_effect, forall=eff.forall)
            else:
                updated_action.add_effect(self._flattern_expr(eff.fluent, problem), eff.value, self._flattern_expr(eff.condition, problem), forall=eff.forall)
        return updated_action

    def _flattern_names(self, expr):
        if expr.node_type == OperatorKind.BOOL_CONSTANT:
            return str(expr)
        elif expr._content.payload.name in ['intends', 'delegates', 'justifies', 'believes', 'mental-believes']:
            _name = self._flattern_names(expr.args[-1].args[0] if expr.args[-1].is_not() else  expr.args[-1])  
            return expr._content.payload.name + '-' + _name
        else:
            return expr._content.payload.name
    
    def _get_args(self, expr):
        if expr.node_type == OperatorKind.BOOL_CONSTANT:
            return [expr]
        elif expr._content.payload.name in ['intends', 'delegates', 'justifies', 'believes', 'mental-believes']:
            return [expr.args[0]] + self._get_args(expr.args[-1].args[0] if expr.args[-1].is_not() else  expr.args[-1])
        else:
            return list(expr.args)

    def _flattern_expr(self, expr, problem):
        if expr.node_type == OperatorKind.NOT:
            return self._em.Not(self._flattern_expr(expr.args[0], problem))
        elif expr.node_type == OperatorKind.FLUENT_EXP:
            if expr._content.payload.name not in ['intends', 'delegates', 'justifies', 'believes', 'mental-believes']: return expr
            args_list = self._get_args(expr)
            flattened_name = self._flattern_names(expr)
            existing_fluent = next(filter(lambda f: f.name == flattened_name, problem.fluents), None)
            if existing_fluent is not None:
                return self._em.Not(self._em.FluentExp(existing_fluent, args_list)) if expr.args[-1].is_not() else self._em.FluentExp(existing_fluent, args_list)
            # create a new fluent with the same parameters types.
            _params = [Parameter(f'arg{idx}', ptype, self._env)for idx, ptype in enumerate([p.type for p in args_list])]
            new_fluent = up.model.Fluent(flattened_name, self._tm.BoolType(), _params, self._env)
            problem.add_fluent(new_fluent)
            return self._em.Not(self._em.FluentExp(new_fluent, args_list)) if expr.args[-1].is_not() else self._em.FluentExp(new_fluent, args_list)
        elif expr.node_type == OperatorKind.EQUALS:
            return self._em.Equals(self._flattern_expr(expr.args[0], problem), self._flattern_expr(expr.args[1], problem))
        elif expr.node_type in [OperatorKind.PARAM_EXP, OperatorKind.VARIABLE_EXP, OperatorKind.OBJECT_EXP, OperatorKind.BOOL_CONSTANT, OperatorKind.INT_CONSTANT, OperatorKind.REAL_CONSTANT]:
            return expr
        elif expr.node_type in [OperatorKind.AND, OperatorKind.OR]:
            _updated_args = list(map(lambda arg: self._flattern_expr(arg, problem), expr.args))
            _operation = self._em.And if expr.node_type == OperatorKind.AND else self._em.Or
            return _operation(_updated_args)
        elif expr.node_type == OperatorKind.IMPLIES:
            lhs = expr.args[0]
            rhs = expr.args[1]
            return self._em.Implies(self._flattern_expr(lhs, problem), self._flattern_expr(rhs, problem))
        elif expr.node_type == OperatorKind.IFF:
            return self._em.Iff(self._flattern_expr(expr.args[0], problem), self._flattern_expr(expr.args[1], problem))
        elif expr.node_type == OperatorKind.EXISTS:
            return self._em.Exists(self._flattern_expr(expr.args[0], problem), *list(expr._content.payload))
        elif expr.node_type == OperatorKind.FORALL:
            return self._em.Forall(self._flattern_expr(expr.args[0], problem), *list(expr._content.payload))
        elif expr.node_type == OperatorKind.LE:
            return self._em.LE(self._flattern_expr(expr.args[0], problem), self._flattern_expr(expr.args[1], problem))
        elif expr.node_type == OperatorKind.LT:
            return self._em.LT(self._flattern_expr(expr.args[0], problem), self._flattern_expr(expr.args[1], problem))
        elif expr.node_type == OperatorKind.GE:
            return self._em.GE(self._flattern_expr(expr.args[0], problem), self._flattern_expr(expr.args[1], problem))
        elif expr.node_type == OperatorKind.GT:
            return self._em.GT(self._flattern_expr(expr.args[0], problem), self._flattern_expr(expr.args[1], problem))
        else:
            assert False, f"Unsupported expression type {expr.node_type} in action preconditions for intention compilation"

    def _flattern_fluent(self, fluent, problem):
        if fluent.name not in ['intends', 'delegates', 'justifies', 'believes', 'mental-believes']: return fluent
        
        flattened_name = f'{fluent.name}-{fluent.signature[1].name}'
        existing_fluent = next(filter(lambda f: f.name == flattened_name, problem.fluents), None)
        if existing_fluent is not None: return existing_fluent
        
        _current_fluent = next(filter(lambda f: f.name == fluent.signature[1].name, problem.fluents), None)
        assert _current_fluent is not None, f"The fluent {fluent.signature[1].name} should be defined in the problem"
        
        args_list = [fluent.signature[0]] + _current_fluent.signature
        _params = [Parameter(f'arg{idx}', ptype, self._env)for idx, ptype in enumerate([p.type for p in args_list])]
        return up.model.Fluent(flattened_name, self._tm.BoolType(), _params, self._env)
    
    def _initialise_fluents(self, task:Problem):
        """
        Initialize the int and real fluents of a given task with a default value of 0.
        Any Boolean fluent is initialized with a default value of False.
        Args:
            task (Problem): The UP task object
        Updates:
            task.initial_defaults: Adds default values for real and integer types.
            task.explicit_initial_values: Sets initial values for uninitialized fluents.
        """
        # update the initial defaults to account for real and integer types.
        task.initial_defaults.update({self._tm.RealType() : self._em.Real(Fraction(0))})
        task.initial_defaults.update({self._tm.IntType()  : self._em.Int(0)})
        task.initial_defaults.update({self._tm.BoolType() : self._em.Bool(False)})

        # list unitialized fluents.
        fluentslist = list(chain.from_iterable([list(get_all_fluent_exp(task, f)) for f in task.fluents]))
        initialized_fluents  = list(task.explicit_initial_values.keys())
        unintialized_fluents = list(filter(lambda x: not x in initialized_fluents, fluentslist))
        
        # update the initial values for the fluents that are not initialized.
        for fe in unintialized_fluents:
            task.set_initial_value(fe, task.initial_defaults[fe.type]) 