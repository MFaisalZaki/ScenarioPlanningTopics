# This compiler should create a copy for the state variables for each character.
"""This module defines the dnf remover class."""

from collections import OrderedDict, defaultdict
from copy import deepcopy
from itertools import chain

import unified_planning as up
import unified_planning.engines as engines
from unified_planning.engines.mixins.compiler import CompilationKind, CompilerMixin
from unified_planning.shortcuts import OperatorKind
from unified_planning.engines.compilers.utils import (
    lift_action_instance,
    create_action_with_given_subs,
)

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
from unified_planning.model.variable import Variable
from unified_planning.model.problem_kind_versioning import LATEST_PROBLEM_KIND_VERSION
from unified_planning.model.walkers.dag import DagWalker
from typing import Iterator, List, Optional, Tuple, Dict, cast
from itertools import product
from functools import partial
from unified_planning.model.parameter import Parameter

from enum import Enum

class ObservingRemoverCompiler(engines.engine.Engine, CompilerMixin):
    """
    This compiler removes the observing part from the action and compiles it into
    the effect directly, and removes the believes updates from the triggers.
    """

    def __init__(self):
        engines.engine.Engine.__init__(self)
        CompilerMixin.__init__(self, None)

    @property
    def name(self):
        return "ObservingRemoverCompiler"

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
        return problem_kind <= ObservingRemoverCompiler.supported_kind()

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
        new_problem.name = f"{problem.name}-or"
        
        self._env = new_problem.environment
        self._tm  = new_problem.environment.type_manager
        self._em  = new_problem.environment.expression_manager
        self._updated_believes = set()

        new_problem.clear_actions()
        new_problem.clear_triggers()

        for action in problem.actions:
            new_action = self._compile_action(action, problem)
            new_problem.add_action(new_action)
        
        for trigger in problem.triggers:
            new_trigger = self._compile_trigger(trigger, problem)
            if new_trigger is None: continue
            new_problem.add_trigger(new_trigger)
        
        pass
        
        # TODO: I'll need to add the traceback map for the actions.
        return CompilerResult(
            new_problem,
            partial(lift_action_instance, map=self.trace_back_map),
            engine_name=self.name,
        )

    def _compile_action(self, action: Action, problem: Problem) -> Action:
        new_action = action.clone()
        
        # If there are no observing preconditions, then we can return the action as is.
        if len(action.observing_preconditions) == 0:
            return new_action

        # clear the observing preconditions from the action and add them to the effect.
        new_action.clear_observing()
        # get the observing preconditions and add them to the effect.
        condition = next(iter(action.observing_preconditions))

        # now add conditional effects
        for eff in action.effects:
            _eff_fluent = eff.fluent._content.payload
            problem_fluent = next(filter(lambda f: f.name in ['believes'] and f.signature[1].name == _eff_fluent.name, problem.fluents), None)
            assert problem_fluent is not None, f"The fluent {str(_eff_fluent)} should be defined in the problem."
            if eff.value.is_true():
                _new_effect = self._em.FluentExp(problem_fluent, [condition._content.payload[0], eff.fluent])
                _new_value = self._em.TRUE()
            else:
                _new_effect = self._em.FluentExp(problem_fluent, [condition._content.payload[0], self._em.Not(eff.fluent)])
                _new_value = self._em.FALSE()

            new_action.add_effect(_new_effect, _new_value, condition.args, condition._content.payload)
            self._updated_believes.add(problem_fluent)

        return new_action
    
    def _compile_trigger(self, trigger: Action, problem: Problem) -> Action:
        new_trigger = trigger.clone()
        new_trigger.clear_effects()
        for eff in trigger.effects:
            if eff.fluent._content.payload in self._updated_believes: continue
            new_trigger.add_effect(eff.fluent, eff.value, eff.condition, eff.forall)
        
        return None if len(new_trigger.effects) == 0 else new_trigger
