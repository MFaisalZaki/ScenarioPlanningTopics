import unified_planning as up
from unified_planning.engines.compilers.grounder import (
    Grounder,
    GrounderHelper,
    ground_minimize_action_costs_metric,
    lift_action_instance,
    CompilerResult,
    Problem,
    Dict,
    Tuple,
    List,
    Action, 
    FNode,
    MinimizeActionCosts,
    partial,
    engines,
    CompilerMixin,
    CompilationKind,
    ProblemKind,
    LATEST_PROBLEM_KIND_VERSION,
    Optional,
    Iterator
)

from unified_planning.shortcuts import OperatorKind


class NarrativeGrounder(engines.engine.Engine, CompilerMixin):
    """
    Grounder class: the `Grounder` takes a :class:`~unified_planning.model.Problem` where the :class:`Actions <unified_planning.model.Action>`
    have :func:`Parameters <unified_planning.model.Action.parameters>` (meaning the `Actions` are lifted) and, through the :func:`~unified_planning.engines.mixins.CompilerMixin.compile`
    method, returns a `Problem` where every `Action` does not have `Parameters` (meaning the `Actions` are grounded).

    When an `Action` grounding creates an `Action` without :func:`Effects <unified_planning.model.InstantaneousAction.effects>`, or an `Action` with impossible
    :func:`conditions <unified_planning.model.InstantaneousAction.preconditions>`, the `Action` is discarded and not added to the final `Problem`.

    At construction time, the Grounder class can optionally take a map from `Action` to `List[Tuple[FNode, ...]]`. If this map is not None,
    it will be used for grounding instead of the implemented algorithm; the use of this parameter is mainly created to easily support
    the integration of external grounders inside the library. To see a practical example, checkout the :class:`~unified_planning.engines.compilers.TarskiGrounder` `_compile`
    implementation.
    The Grounder class can also optionally take a flag prune_actions to enable/disable the pruning of actions exploiting the simplification of static fluents.

    This `Compiler` supports only the the `GROUNDING` :class:`~unified_planning.engines.CompilationKind`.
    """

    def __init__(
        self,
        grounding_actions_map: Optional[Dict[Action, List[Tuple[FNode, ...]]]] = None,
        prune_actions: bool = True,
    ):
        engines.engine.Engine.__init__(self)
        CompilerMixin.__init__(self, CompilationKind.GROUNDING)
        self._grounding_actions_map = grounding_actions_map
        self._prune_actions = prune_actions

    @property
    def name(self):
        return "narrative-grounder"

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
        supported_kind.set_effects_kind("FORALL_EFFECTS")
        supported_kind.set_effects_kind("STATIC_FLUENTS_IN_BOOLEAN_ASSIGNMENTS")
        supported_kind.set_effects_kind("STATIC_FLUENTS_IN_NUMERIC_ASSIGNMENTS")
        supported_kind.set_effects_kind("STATIC_FLUENTS_IN_OBJECT_ASSIGNMENTS")
        supported_kind.set_effects_kind("FLUENTS_IN_BOOLEAN_ASSIGNMENTS")
        supported_kind.set_effects_kind("FLUENTS_IN_NUMERIC_ASSIGNMENTS")
        supported_kind.set_effects_kind("FLUENTS_IN_OBJECT_ASSIGNMENTS")
        supported_kind.set_time("CONTINUOUS_TIME")
        supported_kind.set_time("DISCRETE_TIME")
        supported_kind.set_time("INTERMEDIATE_CONDITIONS_AND_EFFECTS")
        supported_kind.set_time("EXTERNAL_CONDITIONS_AND_EFFECTS")
        supported_kind.set_time("TIMED_EFFECTS")
        supported_kind.set_time("TIMED_GOALS")
        supported_kind.set_time("DURATION_INEQUALITIES")
        supported_kind.set_time("SELF_OVERLAPPING")
        supported_kind.set_expression_duration("STATIC_FLUENTS_IN_DURATIONS")
        supported_kind.set_expression_duration("FLUENTS_IN_DURATIONS")
        supported_kind.set_expression_duration("INT_TYPE_DURATIONS")
        supported_kind.set_expression_duration("REAL_TYPE_DURATIONS")
        supported_kind.set_simulated_entities("SIMULATED_EFFECTS")
        supported_kind.set_constraints_kind("STATE_INVARIANTS")
        supported_kind.set_constraints_kind("TRAJECTORY_CONSTRAINTS")
        supported_kind.set_quality_metrics("ACTIONS_COST")
        supported_kind.set_quality_metrics("PLAN_LENGTH")
        supported_kind.set_quality_metrics("OVERSUBSCRIPTION")
        supported_kind.set_quality_metrics("TEMPORAL_OVERSUBSCRIPTION")
        supported_kind.set_quality_metrics("MAKESPAN")
        supported_kind.set_quality_metrics("FINAL_VALUE")
        supported_kind.set_actions_cost_kind("STATIC_FLUENTS_IN_ACTIONS_COST")
        supported_kind.set_actions_cost_kind("FLUENTS_IN_ACTIONS_COST")
        supported_kind.set_actions_cost_kind("INT_NUMBERS_IN_ACTIONS_COST")
        supported_kind.set_actions_cost_kind("REAL_NUMBERS_IN_ACTIONS_COST")
        supported_kind.set_oversubscription_kind("INT_NUMBERS_IN_OVERSUBSCRIPTION")
        supported_kind.set_oversubscription_kind("REAL_NUMBERS_IN_OVERSUBSCRIPTION")
        return supported_kind

    @staticmethod
    def supports(problem_kind):
        return problem_kind <= NarrativeGrounder.supported_kind()

    @staticmethod
    def supports_compilation(compilation_kind: CompilationKind) -> bool:
        return compilation_kind == CompilationKind.GROUNDING

    @staticmethod
    def resulting_problem_kind(
        problem_kind: ProblemKind, compilation_kind: Optional[CompilationKind] = None
    ) -> ProblemKind:
        return problem_kind.clone()

    def _compile(
        self,
        problem: "up.model.AbstractProblem",
        compilation_kind: "up.engines.CompilationKind",
    ) -> CompilerResult:
        """
        Takes an instance of a :class:`~unified_planning.model.Problem` and the `GROUNDING` :class:`~unified_planning.engines.CompilationKind`
        and returns a `CompilerResult` where the problem does not have actions with parameters; so every action is grounded.

        :param problem: The instance of the `Problem` that must be grounded.
        :param compilation_kind: The `CompilationKind` that must be applied on the given problem;
            only `GROUNDING` is supported by this compiler
        :return: The resulting `CompilerResult` data structure.
        """
        assert isinstance(
            problem, Problem
        ), "The given problem is not a class supported by the Grounder"
        self.grounder_helper = GrounderHelper(
            problem, self._grounding_actions_map, self._prune_actions
        )
        # Believe-actions reference mental-believes-X fluents whose initial
        # values are deliberately not seeded at the UP level (the SMT encoder
        # owns that via encode_mental_seed). With pruning on, mental-believes-X
        # for static world facts (path, captain, ...) defaults to False and the
        # static-fluent simplifier prunes any believe-action that reads them.
        # Use a separate non-pruning helper for believe-actions; the encoder
        # rules out impossible param combos via Pre constraints anyway.
        self.believe_actions_grounder_helper = GrounderHelper(
            problem, None, prune_actions=False
        )
        trace_back_map: Dict[Action, Tuple[Action, List[FNode]]] = {}

        new_problem = problem.clone()
        new_problem.name = f"{problem.name}-{self.name}"
        

        self._env = new_problem.environment
        self._tm  = new_problem.environment.type_manager
        self._em  = new_problem.environment.expression_manager

        new_problem.clear_actions()
        for (
            old_action,
            parameters,
            new_action,
        ) in self.grounder_helper.get_grounded_actions():
            if new_action is not None:
                new_action = self._remove_believe_true_false_conditions(new_action)
                self._update_actors(old_action, parameters, new_action)
                new_action.set_lifted_name(old_action.name)
                new_problem.add_action(new_action)
                trace_back_map[new_action] = (old_action, list(parameters))

        new_problem.clear_triggers()
        for (
            old_trigger,
            parameters,
            new_trigger,
        ) in self.get_grounded_triggers(problem):
            if new_trigger is not None:
                new_trigger = self._remove_believe_true_false_conditions(new_trigger)
                new_problem.add_trigger(new_trigger)
        
        new_problem.clear_believe_actions()
        for (
            character,
            old_believe_action,
            parameters,
            new_believe_action,
        ) in self.get_grounded_believe_actions(problem):
            if new_believe_action is not None:
                new_believe_action = self._remove_believe_true_false_conditions(new_believe_action)
                new_problem.add_believe_action(character, new_believe_action)

        new_problem.clear_believe_triggers()
        for (
            character,
            old_believe_trigger,
            parameters,
            new_believe_trigger,
        ) in self.get_grounded_believe_triggers(problem):
            if new_believe_trigger is not None:
                new_believe_trigger = self._remove_believe_true_false_conditions(new_believe_trigger)
                new_problem.add_believe_trigger(character, new_believe_trigger)

        new_problem.clear_must_do_actions()
        for (
            old_must_do_action,
            parameters,
            new_must_do_action,
        ) in self.get_grounded_must_do_actions(problem):
            if new_must_do_action is not None:
                new_must_do_action = self._remove_believe_true_false_conditions(new_must_do_action)
                if new_must_do_action.name in ['reset-mental-believes-path_zoe_sship_sship']:
                    pass
                new_problem.add_must_do_action(new_must_do_action)

        new_problem.clear_quality_metrics()
        for qm in problem.quality_metrics:
            if qm.is_minimize_action_costs():
                assert isinstance(qm, MinimizeActionCosts)
                new_metric = ground_minimize_action_costs_metric(
                    qm, trace_back_map, self.grounder_helper.simplifier
                )
                new_problem.add_quality_metric(new_metric)
            else:
                new_problem.add_quality_metric(qm)

        return CompilerResult(
            new_problem,
            partial(lift_action_instance, map=trace_back_map),
            self.name,
        )
    
    def _update_actors(self, old_action, parameters, new_action) -> None:
        for a in map(lambda x: parameters[x[0]], old_action.actors):
            new_action.add_consenting_actor_grounded(a)
    
    def _remove_believe_true_false_conditions(
        self,
        action: Action,
    ) -> Action:
        new_action = action.clone()
        new_action.clear_preconditions()
        new_action.clear_effects()
        for p in action.preconditions:
            new_condition = self._detect_expr(p)
            if new_condition is None: continue
            new_action.add_precondition(new_condition)
            pass
        for eff in action.effects:
            _new_eff = self._detect_expr(eff.fluent)
            if _new_eff is None: continue
            new_action.add_effect(_new_eff, eff.value, eff.condition, eff.forall)
            pass
        return new_action
    
    def _detect_expr(self, expr: FNode) -> FNode:
        if expr.node_type == OperatorKind.NOT:
            _ret_expr = self._detect_expr(expr.args[0])
            return self._em.Not(_ret_expr) if _ret_expr is not None else None
        elif expr.node_type == OperatorKind.FLUENT_EXP:
            if expr._content.payload.name not in ['intends', 'delegates', 'justifies', 'believes']: return expr
            if expr.args[1].is_true() or expr.args[1].is_false():
                return None
            return expr
        elif expr.node_type == OperatorKind.EQUALS:
            return self._em.Equals(self._detect_expr(expr.args[0]), self._detect_expr(expr.args[1]))
        elif expr.node_type in [OperatorKind.PARAM_EXP, OperatorKind.VARIABLE_EXP, OperatorKind.OBJECT_EXP, OperatorKind.BOOL_CONSTANT, OperatorKind.INT_CONSTANT, OperatorKind.REAL_CONSTANT]:
            return expr
        elif expr.node_type in [OperatorKind.AND, OperatorKind.OR]:
            _updated_args = list(map(lambda arg: self._detect_expr(arg), expr.args))
            _operation = self._em.And if expr.node_type == OperatorKind.AND else self._em.Or
            return _operation(_updated_args)
        elif expr.node_type == OperatorKind.IMPLIES:
            return self._em.Implies(self._detect_expr(expr.args[0]), self._detect_expr(expr.args[1]))
        elif expr.node_type == OperatorKind.IFF:
            pass
        elif expr.node_type == OperatorKind.EXISTS:
            return self._em.Exists(self._detect_expr(expr.args[0]), *list(expr._content.payload))
        elif expr.node_type == OperatorKind.FORALL:
            return self._em.Forall(self._detect_expr(expr.args[0]), *list(expr._content.payload))
        else:
            assert False, f"Unsupported expression type {expr.node_type} in action preconditions for intention compilation"
        assert False, f"Expression flattening is not implemented yet for intention compilation."

    def _get_grounded_actions_from_list(self,
        actionslist,
        helper=None,
    ) -> Iterator[Tuple[Action, Tuple[FNode, ...], Optional[Action]]]:
        
        if helper is None:
            helper = self.grounder_helper
        for old_action in actionslist:
            for grounded_params in helper.get_possible_parameters(old_action):
                assert isinstance(grounded_params, tuple)
                new_action = helper.ground_action(old_action, grounded_params)
                yield (old_action, grounded_params, new_action)

    def get_grounded_must_do_actions(
        self,
        problem,
    ) -> Iterator[Tuple[Action, Tuple[FNode, ...], Optional[Action]]]:
        self.must_do_actions_grounder_helper = GrounderHelper(problem, None, prune_actions=False)
        return self._get_grounded_actions_from_list(problem.must_do_actions, helper=self.must_do_actions_grounder_helper)

    def get_grounded_triggers(
        self,
        problem,
    ) -> Iterator[Tuple[Action, Tuple[FNode, ...], Optional[Action]]]:
        
        return self._get_grounded_actions_from_list(problem.triggers)

    def get_grounded_believe_actions(
        self,
        problem,
    ) -> Iterator[Tuple[Action, Tuple[FNode, ...], Optional[Action]]]:

        for character, believe_actions in problem.believe_actions.items():
            for old_action, grounded_params, new_action in self._get_grounded_actions_from_list(believe_actions, helper=self.believe_actions_grounder_helper):
                yield (character, old_action, grounded_params, new_action)

    def get_grounded_believe_triggers(
        self,
        problem,
    ) -> Iterator[Tuple[Action, Tuple[FNode, ...], Optional[Action]]]:
        
        for character, believe_actions in problem.believe_triggers.items():
            for old_action, grounded_params, new_action in self._get_grounded_actions_from_list(believe_actions, helper=self.believe_actions_grounder_helper):
                yield (character, old_action, grounded_params, new_action)