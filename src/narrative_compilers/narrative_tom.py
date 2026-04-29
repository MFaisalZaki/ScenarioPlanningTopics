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
        new_problem.clear_actions()
        
        self._env = new_problem.environment
        self._tm  = new_problem.environment.type_manager
        self._em  = new_problem.environment.expression_manager
                
        defined_in_believes = list(map(lambda f: f.signature[1].name, filter(lambda f: f.name in ['believes'], problem.fluents)))
        not_defined_in_believes = set(f.name for f in problem.fluents) - set(defined_in_believes + ['believes'])
        
        parameter_obj = up.model.parameter.Parameter
        
        actor_type = next(filter(lambda t: t.name == 'character', new_problem.user_types), None)
        assert actor_type is not None, "There should be a character type defined in the problem."
        
        for f in not_defined_in_believes:
            # fluent  = up.model.Fluent('believes', self._tm.BoolType(), params, self._env)
            params  = []
            params += [parameter_obj(f'actor-{str(actor_type)}', actor_type, self._env)]
            fluent = next(filter(lambda o: o.name == f, new_problem.fluents), None)
            assert fluent is not None, f"The fluent {f} should be defined in the problem"
            if not fluent.type.is_bool_type(): continue
            params += [parameter_obj(fluent.name, fluent.type, self._env)]
            new_problem.add_fluent(up.model.Fluent('believes', self._tm.BoolType(), params, self._env))
            new_problem.add_fluent(up.model.Fluent('mental-believes', self._tm.BoolType(), params, self._env))
        
        # create the mental-believes fluents for the fluents that are already defined in believes. This is for the believe-actions to operate on the mental copy of the beliefs.
        for f in defined_in_believes:
            # we need to change the signature of the believes fluent to add the actor parameter.
            old_fluent = next(filter(lambda o: o.name == 'believes' and o.signature[1].name == f, new_problem.fluents), None)
            assert old_fluent is not None, f"The fluent believes with signature {f} should be defined in the problem"
            params  = []
            params += [parameter_obj(f'actor-{str(actor_type)}', actor_type, self._env)]
            params += [parameter_obj(f, old_fluent.type, self._env)]
            new_problem.add_fluent(up.model.Fluent('mental-believes', self._tm.BoolType(), params, self._env))

        assert len(new_problem.fluents) == len(set(new_problem.fluents)), "There should be no duplicate fluents in the new problem."

        # now we need to compile out the observing conditions by making them effects that update the believes fluents that this action 
        # touches.
        for action in problem.actions:
            new_action = self._compile_observing(action, new_problem)
            new_problem.add_action(new_action)
            # The TOM compiler only rewrites :observing into conditional belief-update effects. The compiled action keeps the same name
            # and parameters, so the trace template is identity.
            template = [
                self._em.ParameterExp(new_action.parameter(p.name))
                for p in action.parameters
            ]
            self.trace_back_map[new_action] = (action, template)

        # now we need to create copy of actions which updates the believes fluents for the actor.
        for action in problem.actions:
            for a in self._create_believe_action(action, new_problem):
                new_problem.add_believe_action(a)
        
        # now we need to a justified action predicate that will be used for consenting.
        action_name_type = UserType("action-name")
        for a in problem.actions:
            new_problem.add_object(Object(f'action-constant-{a.name}', action_name_type))

        justified_action_fluent = up.model.Fluent('justified-action', self._tm.BoolType(), [parameter_obj('actor', actor_type, self._env), parameter_obj('action-name', action_name_type, self._env)], self._env)
        new_problem.add_fluent(justified_action_fluent)

        # remove quantifiers from the utility functions.
        expression_quantifier_remover = ExpressionQuantifiersRemover(
            problem.environment
        )

        new_problem.clear_characters_utility()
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
            new_problem.add_characters_utility(_new_utility)
        
        # now we need to add a fluent to represent the characters' belivees utilities.
        utility_fluent = up.model.Fluent('character-beleives-utility', self._tm.IntType(), [parameter_obj('actor', actor_type, self._env)], self._env)
        new_problem.add_fluent(utility_fluent)
        # start the value with 0.
        for character in filter(lambda o: o.type == actor_type, new_problem.all_objects):
            new_problem.set_initial_value(self._em.FluentExp(utility_fluent, [character]), self._em.Int(0))

        # we say that the characters have the same beliefs of the initial state.
        _to_update_fluents = set()
        for truefluent, value in filter(lambda e:  not (e[0]._content.payload.name in ['believes']) and e[1].is_true(), new_problem.initial_values.items()):
            for character in filter(lambda o: o.type == actor_type, new_problem.all_objects):
                believes_fluent = next(filter(lambda f: f.name == 'believes' and f.signature[1].name == truefluent._content.payload.name, new_problem.fluents), None)
                assert believes_fluent is not None, f"There should be a believes fluent for {truefluent._content.payload.name}"
                _to_update_fluents.add(self._em.FluentExp(believes_fluent, [character, truefluent]))

        # TODO: Check for the believes fluents and set the init state for the mental believes fluents as well. 
        _to_set_mental_believes_fluents = set()
        for truefluent, value in filter(lambda e: e[0]._content.payload.name == 'believes' and e[1].is_true(), new_problem.explicit_initial_values.items()):
            _fluent_name = truefluent.args[1]._content.payload
            _mental_believes_fluent = next(filter(lambda f: f.name == 'mental-believes' and f.signature[1].name == _fluent_name.name, new_problem.fluents), None)
            _to_set_mental_believes_fluents.add(self._em.FluentExp(_mental_believes_fluent, list(truefluent.args)))
        
        for fluent in _to_set_mental_believes_fluents:
            new_problem.set_initial_value(fluent, self._em.TRUE())


        # # I am not sure that we force this, but let's do it for now and decide later.
        # # A side note, triggers do run before the actions, so the believes are updated.
        # for fluent in _to_update_fluents:
        #     new_problem.set_initial_value(fluent, self._em.TRUE())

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

    def _create_believe_action(self, action: Action, problem: Problem) -> List[Action]:
        ret_actions = []
        for idx, actor in action.actors:
            new_a = action.clone()
            new_a.clear_preconditions()
            new_a.clear_effects()
            new_a.clear_actors()
            new_a.clear_observing()
            new_a.name = f"{actor.name}-do-on-beleives-{action.name}"
            for p in action.preconditions:
                # we need to extract all predicates for a precondition.
                updated_p = self._substitute_believes(p, actor, problem)
                new_a.add_precondition(updated_p)
            
            for e in action.effects:
                new_a.add_effect(self._substitute_believes(e.fluent, actor, problem), e.value, e.condition, e.forall)
            
            ret_actions.append(new_a)
        return ret_actions
    
    def _substitute_believes(self, expr: FNode, actor: Parameter, problem: Problem) -> FNode:
        # Believe-actions operate on the mental copy of the actor's beliefs,
        # not the real `believes` fluents. Real beliefs are owned by the real
        # timeline (updated by observing/triggers); the mental layer is the
        # character's hypothetical scratch space and never writes back to
        # `believes`. We therefore wrap world facts with `mental-believes`
        # here -- and pass through anything already wrapped in either kind.
        if expr.is_fluent_exp():
            if expr.fluent().name in ['believes', 'mental-believes']:
                return expr
            mental_believes_fluent = next(
                filter(
                    lambda f: f.name == 'mental-believes' and f.signature[1].name == expr._content.payload.name,
                    problem.fluents,
                ),
                None,
            )
            assert mental_believes_fluent is not None, f"There should be a mental-believes fluent for {expr._content.payload.name}"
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
        else:
            raise NotImplementedError(f"_substitute_believes: Unsupported expression type: {expr}")
    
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

        return new_action
    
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
        
        self._env = new_problem.environment
        self._tm  = new_problem.environment.type_manager
        self._em  = new_problem.environment.expression_manager
        
        _p0 = new_problem.initial_values.copy()
        
        # Fluents
        for fluent in problem.fluents:
            new_problem.add_fluent(self._flattern_fluent(fluent, new_problem))
        
        _p1 = new_problem.initial_values.copy()
        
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
        
        _p2 = new_problem.initial_values.copy()
        
        # Triggers
        for trigger in problem.triggers:
            new_problem.add_trigger(self._adapt_action(trigger, new_problem))

        # Believe actions — pre/eff still reference the un-flattened
        # believes(actor, P) fluent that clear_fluents() above wiped, so
        # they need the same expression rewrite as actions/triggers.
        for believe_action in problem.believe_actions:
            new_problem.add_believe_action(self._adapt_action(believe_action, new_problem))

        _p3 = new_problem.initial_values.copy()

        # Initial state
        for fluent_expr, value in problem.initial_values.items():
            # if not value.bool_constant_value(): continue  # skip false fluents in initial state
            _flattern_fluent = self._flattern_expr(fluent_expr, new_problem)
            new_problem.set_initial_value(_flattern_fluent.args[0] if _flattern_fluent.is_not() else _flattern_fluent, value)
        
        _p4 = new_problem.initial_values.copy()
        
        # Goals
        for goal in problem.goals:
            flattened_goal = self._flattern_expr(goal, new_problem)
            new_problem.add_goal(flattened_goal)
            
        _p5 = new_problem.initial_values.copy()
        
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