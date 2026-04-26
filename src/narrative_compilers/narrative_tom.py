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
            params += [parameter_obj(fluent.name, fluent.type, self._env)]
            believes_fluent = up.model.Fluent('believes', self._tm.BoolType(), params, self._env)
            new_problem.add_fluent(believes_fluent)
        
        assert len(new_problem.fluents) == len(set(new_problem.fluents)), "There should be no duplicate fluents in the new problem."

        # The TOM compiler only adds believes-* fluents; action shapes are
        # unchanged. For each cloned action we record the original lifted
        # action with an identity parameter template -- the lifter just swaps
        # the action object and passes actual_parameters through.
        for new_action in new_problem.actions:
            original_action = next(
                a for a in problem.actions if a.name == new_action.name
            )
            template = [
                self._em.ParameterExp(new_action.parameter(p.name))
                for p in original_action.parameters
            ]
            self.trace_back_map[new_action] = (original_action, template)

        return CompilerResult(
            new_problem,
            partial(lift_action_instance, map=self.trace_back_map),
            engine_name=self.name,
        )

