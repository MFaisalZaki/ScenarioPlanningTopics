# This compiler grounds the consenting actor parameters of each action.
"""This module defines the consenting remover compiler."""

from collections import OrderedDict
from itertools import product
from functools import partial
from typing import List, Optional, Tuple, Dict

import unified_planning as up
import unified_planning.engines as engines
from unified_planning.engines.mixins.compiler import CompilationKind, CompilerMixin
from unified_planning.engines.compilers.utils import (
    lift_action_instance,
)

from unified_planning.engines.results import CompilerResult
from unified_planning.model import (
    FNode,
    Problem,
    InstantaneousAction,
    Action,
    ProblemKind,
)
from unified_planning.model.problem_kind_versioning import LATEST_PROBLEM_KIND_VERSION


class ConsentingRemoverCompiler(engines.engine.Engine, CompilerMixin):
    """
    Pre-grounds the consenting actor parameter(s) of each action: for every
    binding of those params to objects of the corresponding type, emits a new
    action with the consenting params substituted in and the :consenting field
    cleared. The actor identity is preserved on the new action's
    `_consenting_actors_grounded` attribute as a tuple of Object instances.

    Actions with empty :consenting (environmental actions) pass through with
    `_consenting_actors_grounded = ()`. After this compiler, UP's standard
    grounder can ground the remaining parameters without touching :consenting
    metadata.
    """

    def __init__(self):
        engines.engine.Engine.__init__(self)
        CompilerMixin.__init__(self, None)

    @property
    def name(self):
        return "ConsentingRemoverCompiler"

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
        return problem_kind <= ConsentingRemoverCompiler.supported_kind()

    @staticmethod
    def supports_compilation(compilation_kind: CompilationKind) -> bool:
        return True

    @staticmethod
    def resulting_problem_kind(
        problem_kind: ProblemKind, compilation_kind: Optional[CompilationKind] = None
    ) -> ProblemKind:
        return problem_kind.clone()

    def _compile(
        self,
        problem: "up.model.AbstractProblem",
        compilation_kind: Optional[CompilationKind] = None,
    ) -> CompilerResult:
        assert isinstance(problem, Problem)

        self.trace_back_map: Dict[Action, Tuple[Action, List[FNode]]] = {}
        new_problem = problem.clone()
        new_problem.name = f"{problem.name}-cons"

        self._env = new_problem.environment
        self._em = new_problem.environment.expression_manager
        self._substituter = new_problem.environment.substituter

        new_problem.clear_actions()

        for action in problem.actions:
            for variant in self._compile_action(action, new_problem):
                new_problem.add_action(variant)

        return CompilerResult(
            new_problem,
            partial(lift_action_instance, map=self.trace_back_map),
            engine_name=self.name,
        )

    def _compile_action(self, action: Action, problem: Problem) -> List[Action]:
        if not isinstance(action, InstantaneousAction):
            # Only InstantaneousAction is handled; pass others through unchanged.
            new_a = action.clone()
            new_a._consenting_actors_grounded = tuple()
            return [new_a]

        consenting_param_idxs = [i for i, _ in action._consenting_actors]
        if not consenting_param_idxs:
            new_a = action.clone()
            new_a.clear_actors()
            new_a._consenting_actors_grounded = tuple()
            return [new_a]

        consenting_idx_set = set(consenting_param_idxs)
        consenting_params = [action.parameters[i] for i in consenting_param_idxs]
        candidate_objects_per_param = [
            list(problem.objects(p.type)) for p in consenting_params
        ]

        # Parameter list of the variant: original params minus consenting ones.
        remaining_param_pairs = [
            (p.name, p.type)
            for i, p in enumerate(action.parameters)
            if i not in consenting_idx_set
        ]

        out: List[Action] = []
        for combo in product(*candidate_objects_per_param):
            new_name = self._build_variant_name(problem, action.name, combo)
            new_action = InstantaneousAction(
                new_name, OrderedDict(remaining_param_pairs), self._env
            )

            # Build a substitution that rewrites every reference to a parameter
            # of the original action. Consenting params get the chosen object;
            # remaining params get the new action's freshly-allocated Parameter.
            subs: Dict[FNode, FNode] = {}
            for i, p in enumerate(action.parameters):
                if i in consenting_idx_set:
                    obj = combo[consenting_param_idxs.index(i)]
                    subs[self._em.ParameterExp(p)] = self._em.ObjectExp(obj)
                else:
                    new_p = new_action.parameter(p.name)
                    subs[self._em.ParameterExp(p)] = self._em.ParameterExp(new_p)

            for pre in action.preconditions:
                new_action.add_precondition(self._substituter.substitute(pre, subs))

            for eff in action.effects:
                new_action.add_effect(
                    self._substituter.substitute(eff.fluent, subs),
                    self._substituter.substitute(eff.value, subs),
                    self._substituter.substitute(eff.condition, subs),
                    forall=eff.forall,
                )

            new_action._consenting_actors_grounded = tuple(combo)

            # Build a template indexed by the ORIGINAL action's parameters:
            # consenting positions get the grounded ObjectExp, remaining
            # positions get a ParameterExp to the variant's same-named param
            # so the lifter can fill them from action_instance.actual_parameters.
            template: List[FNode] = []
            for i, p in enumerate(action.parameters):
                if i in consenting_idx_set:
                    obj = combo[consenting_param_idxs.index(i)]
                    template.append(self._em.ObjectExp(obj))
                else:
                    template.append(self._em.ParameterExp(new_action.parameter(p.name)))
            self.trace_back_map[new_action] = (action, template)
            out.append(new_action)
        return out

    def _build_variant_name(self, problem: Problem, base: str, combo) -> str:
        # Use double underscore as delimiter so the actor segment is easy to
        # parse back out (single underscore could collide with names that
        # already contain it).
        candidate = base + "__" + "__".join(o.name for o in combo)
        original = candidate
        count = 0
        while problem.has_name(candidate):
            candidate = f"{original}__{count}"
            count += 1
        return candidate