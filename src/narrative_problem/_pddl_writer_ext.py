import unified_planning as up
from unified_planning.io.pddl_writer import (
    PDDLWriter,
    IO,
    UPProblemDefinitionError,
    _get_pddl_name,
    _write_effect,
    _write_continuous_effects,
    _update_domain_objects,
    ObjectsExtractor,
    List,
    cast, 
    _UserType,
    UPTypeError,
    ConverterToPDDLString,
    UPException,
    DurativeAction,
    HierarchicalProblem,
    Optional,
    Dict,
    Union,
)

def _narrative_write_domain(self, out: IO[str]):
        if self.problem_kind.has_intermediate_conditions_and_effects():
            raise UPProblemDefinitionError(
                "PDDL does not support ICE.\nICE are Intermediate Conditions and Effects therefore when an Effect (or Condition) are not at StartTIming(0) or EndTIming(0)."
            )
        if self.problem_kind.has_timed_goals():
            raise UPProblemDefinitionError("PDDL does not support timed goals.")
        obe = ObjectsExtractor()
        out.write("(define ")
        if self.problem.name is None:
            name = "pddl"
        else:
            name = _get_pddl_name(self.problem, self.pddl_keywords)
        out.write(f"(domain {name}-domain)\n")

        if self.needs_requirements:
            out.write(" (:requirements :strips")
            if self.problem_kind.has_flat_typing():
                out.write(" :typing")
            if self.problem_kind.has_negative_conditions():
                out.write(" :negative-preconditions")
            if self.problem_kind.has_disjunctive_conditions():
                out.write(" :disjunctive-preconditions")
            if self.problem_kind.has_equalities():
                out.write(" :equality")
            if (
                self.problem_kind.has_int_fluents()
                or self.problem_kind.has_real_fluents()
                or self.problem_kind.has_fluents_in_actions_cost()
            ):
                out.write(" :numeric-fluents")
            if self.problem_kind.has_conditional_effects():
                out.write(" :conditional-effects")
            if self.problem_kind.has_existential_conditions():
                out.write(" :existential-preconditions")
            if (
                self.problem_kind.has_trajectory_constraints()
                or self.problem_kind.has_state_invariants()
            ):
                out.write(" :constraints")
            if self.problem_kind.has_universal_conditions():
                out.write(" :universal-preconditions")
            if (
                self.problem_kind.has_continuous_time()
                or self.problem_kind.has_discrete_time()
            ):
                out.write(" :durative-actions")
            if self.problem_kind.has_duration_inequalities():
                out.write(" :duration-inequalities")
            if (
                self.problem_kind.has_increase_continuous_effects()
                or self.problem_kind.has_decrease_continuous_effects()
            ):
                out.write(" :continuous-effects")
            if (
                self.problem_kind.has_actions_cost()
                or self.problem_kind.has_plan_length()
            ):
                out.write(" :action-costs")
            if self.problem_kind.has_timed_effects():
                only_bool = True
                for le in self.problem.timed_effects.values():
                    for e in le:
                        if not e.fluent.type.is_bool_type():
                            only_bool = False
                if not only_bool:
                    out.write(" :timed-initial-effects")
                else:
                    out.write(" :timed-initial-literals")
            if self.problem_kind.has_hierarchical():
                out.write(" :hierarchy")  # HTN / HDDL
            if self.problem_kind.has_method_preconditions():
                out.write(" :method-preconditions")
            if self.problem_kind.has_processes() or self.problem_kind.has_events():
                out.write(" :time")
            out.write(")\n")

        if self.problem_kind.has_hierarchical_typing():
            user_types_hierarchy = self.problem.user_types_hierarchy
            out.write(f" (:types\n")
            stack: List["up.model.Type"] = (
                user_types_hierarchy[None] if None in user_types_hierarchy else []
            )
            out.write(
                f'    {" ".join(self._get_mangled_name(t) for t in stack)} - object\n'
            )
            while stack:
                current_type = stack.pop()
                direct_sons: List["up.model.Type"] = user_types_hierarchy[current_type]
                if direct_sons:
                    stack.extend(direct_sons)
                    out.write(
                        f'    {" ".join([self._get_mangled_name(t) for t in direct_sons])} - {self._get_mangled_name(current_type)}\n'
                    )
            out.write(" )\n")
        else:
            pddl_types = [
                self._get_mangled_name(t)
                for t in self.problem.user_types
                if cast(_UserType, t).name != "object"
            ]
            out.write(
                f' (:types {" ".join(pddl_types)})\n' if len(pddl_types) > 0 else ""
            )

        if self.domain_objects is None:
            # This method populates the self._domain_objects map
            self._populate_domain_objects(obe)
        assert self.domain_objects is not None

        if len(self.domain_objects) > 0:
            out.write(" (:constants")
            for ut, os in self.domain_objects.items():
                if len(os) > 0:
                    out.write(
                        f'\n   {" ".join([self._get_mangled_name(o) for o in os])} - {self._get_mangled_name(ut)}'
                    )
            out.write("\n )\n")

        predicates = []
        functions = []
        for f in self.problem.fluents:
            if f.name in ['mental-believes-true', 'mental-believes-false', 'believes-true', 'believes-false']:
                continue
            
            if f.name in ['believes']:
                _predicate = next(filter(lambda o: f.signature[1].name == o.name, self.problem.fluents), None)
                assert _predicate is not None, f"Cannot find the predicate corresponding to the fluent {f.name} with signature {f.signature}"
                params = []
                if _predicate.type.is_bool_type():
                    i = 0
                    for param in _predicate.signature:
                        if param.type.is_user_type():
                            params.append(
                                f" {self._get_mangled_name(param)} - {self._get_mangled_name(param.type)}"
                            )
                            i += 1
                        else:
                            raise UPTypeError("PDDL supports only user type parameters")
                    _predicate_str = f'({self._get_mangled_name(_predicate)}{"".join(params)})'
                    predicates.append(f"(believes {self._get_mangled_name(f.signature[0])} - {self._get_mangled_name(f.signature[0].type)} {_predicate_str})")
                    
                elif _predicate.type.is_int_type() or _predicate.type.is_real_type():
                    params = []
                    i = 0
                    for param in _predicate.signature:
                        if param.type.is_user_type():
                            params.append(
                                f" {self._get_mangled_name(param)} - {self._get_mangled_name(param.type)}"
                            )
                            i += 1
                        else:
                            raise UPTypeError("PDDL supports only user type parameters")
                    _predicate_str = f'({self._get_mangled_name(_predicate)}{"".join(params)})'
                    functions.append(f"(believes {self._get_mangled_name(f.signature[0])} - {self._get_mangled_name(f.signature[0].type)} {_predicate_str})")  
                else:
                    raise UPTypeError("PDDL supports only boolean and numerical fluents")
                
                pass
            else:
                if f.type.is_bool_type():
                    params = []
                    i = 0
                    for param in f.signature:
                        if param.type.is_user_type():
                            params.append(
                                f" {self._get_mangled_name(param)} - {self._get_mangled_name(param.type)}"
                            )
                            i += 1
                        else:
                            raise UPTypeError("PDDL supports only user type parameters")
                    predicates.append(f'({self._get_mangled_name(f)}{"".join(params)})')
                elif f.type.is_int_type() or f.type.is_real_type():
                    params = []
                    i = 0
                    for param in f.signature:
                        if param.type.is_user_type():
                            params.append(
                                f" {self._get_mangled_name(param)} - {self._get_mangled_name(param.type)}"
                            )
                            i += 1
                        else:
                            raise UPTypeError("PDDL supports only user type parameters")
                    functions.append(f'({self._get_mangled_name(f)}{"".join(params)})')
                else:
                    raise UPTypeError("PDDL supports only boolean and numerical fluents")
        if self.problem.kind.has_actions_cost() or self.problem.kind.has_plan_length():
            functions.append("(total-cost)")
        predicates_string = "\n             ".join(predicates)
        out.write(
            f" (:predicates \n             {predicates_string}\n )\n"
            if len(predicates) > 0
            else ""
        )
        functions_string = "\n             ".join(functions)
        out.write(
            f" (:functions \n             {functions_string}\n )\n"
            if len(functions) > 0
            else ""
        )

        converter = ConverterToPDDLString(
            self.problem.environment, self._get_mangled_name
        )
        costs: Dict[
            Union[up.model.NaturalTransition, up.model.Action], Optional[up.model.FNode]
        ] = {}
        metrics = self.problem.quality_metrics
        if len(metrics) == 1:
            metric = metrics[0]
            if isinstance(metric, up.model.metrics.MinimizeActionCosts):
                for a in self.problem.actions:
                    cost_exp = metric.get_action_cost(a)
                    costs[a] = cost_exp
                    if cost_exp is not None:
                        _update_domain_objects(self.domain_objects, obe.get(cost_exp))
            elif metric.is_minimize_sequential_plan_length():
                for a in self.problem.actions:
                    costs[a] = self.problem.environment.expression_manager.Int(1)
        elif len(metrics) > 1:
            raise up.exceptions.UPUnsupportedProblemTypeError(
                "Only one metric is supported!"
            )
        em = self.problem.environment.expression_manager
        if isinstance(self.problem, HierarchicalProblem):
            for task in self.problem.tasks:
                out.write(f" (:task {self._get_mangled_name(task)}")
                out.write(f"\n  :parameters (")
                for ap in task.parameters:
                    if ap.type.is_user_type():
                        out.write(
                            f" {self._get_mangled_name(ap)} - {self._get_mangled_name(ap.type)}"
                        )
                    else:
                        raise UPTypeError("PDDL supports only user type parameters")
                out.write("))\n")

            for m in self.problem.methods:
                out.write(f" (:method {self._get_mangled_name(m)}")
                out.write(f"\n  :parameters (")
                for ap in m.parameters:
                    if ap.type.is_user_type():
                        out.write(
                            f" {self._get_mangled_name(ap)} - {self._get_mangled_name(ap.type)}"
                        )
                    else:
                        raise UPTypeError("PDDL supports only user type parameters")
                out.write(")")

                params_str = " ".join(
                    converter.convert(em.ParameterExp(p))
                    for p in m.achieved_task.parameters
                )
                out.write(
                    f"\n  :task ({self._get_mangled_name(m.achieved_task.task)} {params_str})"
                )
                if len(m.preconditions) > 0:
                    precond_str: List[str] = []
                    for p in (c.simplify() for c in m.preconditions):
                        if not p.is_true():
                            if p.is_and():
                                precond_str.extend(map(converter.convert, p.args))
                            else:
                                precond_str.append(converter.convert(p))
                    out.write(f'\n  :precondition (and {" ".join(precond_str)})')
                elif len(m.preconditions) == 0 and self.empty_preconditions:
                    out.write(f"\n  :precondition ()")
                self._write_task_network(m, out, converter)
                out.write(")\n")

        for a in self.problem.actions:
            if isinstance(a, up.model.InstantaneousAction):
                if any(p.simplify().is_false() for p in a.preconditions):
                    continue
                out.write(f" (:action {self._get_mangled_name(a)}")
                out.write(f"\n  :parameters (")
                self._write_parameters(out, a)
                out.write(")")
                self._write_untimed_preconditions(a, converter, out)
                self._write_untimed_effects(a, converter, out, costs)
                self._write_untimed_consenting(a, converter, out)
                self._write_untimed_observing(a, converter, out)
                out.write(")\n")
            elif isinstance(a, DurativeAction):
                if any(
                    c.simplify().is_false() for cl in a.conditions.values() for c in cl
                ):
                    continue
                out.write(f" (:durative-action {self._get_mangled_name(a)}")
                out.write(f"\n  :parameters (")
                for ap in a.parameters:
                    if ap.type.is_user_type():
                        out.write(
                            f" {self._get_mangled_name(ap)} - {self._get_mangled_name(ap.type)}"
                        )
                    else:
                        raise UPTypeError("PDDL supports only user type parameters")
                out.write(")")
                l, r = a.duration.lower, a.duration.upper
                if l == r:
                    out.write(f"\n  :duration (= ?duration {converter.convert(l)})")
                else:
                    out.write(f"\n  :duration (and ")
                    if a.duration.is_left_open():
                        out.write(f"(> ?duration {converter.convert(l)})")
                    else:
                        out.write(f"(>= ?duration {converter.convert(l)})")
                    if a.duration.is_right_open():
                        out.write(f"(< ?duration {converter.convert(r)})")
                    else:
                        out.write(f"(<= ?duration {converter.convert(r)})")
                    out.write(")")
                if len(a.conditions) > 0:
                    out.write(f"\n  :condition (and ")
                    for interval, cl in a.conditions.items():
                        for c in (cond.simplify() for cond in cl):
                            out.write(f"\n                 ")
                            if c.is_true():
                                continue
                            if interval.lower == interval.upper:
                                if interval.lower.is_from_start():
                                    out.write(f"(at start {converter.convert(c)})")
                                else:
                                    out.write(f"(at end {converter.convert(c)})")
                            else:
                                if not interval.is_left_open():
                                    out.write(f"(at start {converter.convert(c)})")
                                out.write(f"(over all {converter.convert(c)})")
                                if not interval.is_right_open():
                                    out.write(f"(at end {converter.convert(c)})")
                    out.write(f"\n             )")
                elif len(a.conditions) == 0 and self.empty_preconditions:
                    out.write(f"\n  :condition (and )")
                if (len(a.effects) + len(a.continuous_effects)) > 0 or a in costs:
                    out.write(f"\n  :effect (and")
                    if len(a.effects) > 0:
                        for t, el in a.effects.items():
                            for e in el:
                                out.write(f"\n             ")
                                _write_effect(
                                    e,
                                    t,
                                    out,
                                    converter,
                                    self.rewrite_bool_assignments,
                                    self._get_mangled_name,
                                )
                    if a in costs:
                        out.write(f"\n             ")
                        out.write(
                            f" (at end (increase (total-cost) {converter.convert(costs[a])}))"
                        )
                    for interval, el in a.continuous_effects.items():
                        for ce in el:
                            out.write(f"\n")
                            if (
                                interval.lower.is_from_start()
                                and interval.upper.is_from_end()
                            ):
                                _write_effect(
                                    ce,
                                    None,
                                    out,
                                    converter,
                                    self.rewrite_bool_assignments,
                                    self._get_mangled_name,
                                )
                            else:
                                raise UPException(
                                    "PDDL only supports intervals from start to end for continuous effects"
                                )
                    out.write(f"\n          )")
                out.write("\n )\n")
            else:
                raise NotImplementedError
        
        
        for a in self.problem.triggers:
            if isinstance(a, up.model.InstantaneousAction):
                if any(p.simplify().is_false() for p in a.preconditions):
                    continue
                out.write(f" (:trigger {self._get_mangled_name(a)}")
                out.write(f"\n  :parameters (")
                self._write_parameters(out, a)
                out.write(")")
                self._write_untimed_preconditions(a, converter, out)
                self._write_untimed_effects(a, converter, out, costs)
                out.write(")\n")
            else:
                raise NotImplementedError
        
        for a in self.problem.must_do_actions:
            if isinstance(a, up.model.InstantaneousAction):
                if any(p.simplify().is_false() for p in a.preconditions):
                    continue
                out.write(f" (:action {self._get_mangled_name(a)}")
                out.write(f"\n  :parameters (")
                self._write_parameters(out, a)
                out.write(")")
                self._write_untimed_preconditions(a, converter, out)
                self._write_untimed_effects(a, converter, out, costs)
                out.write(")\n")
            else:
                raise NotImplementedError
        
        for character, believe_actions in self.problem.believe_actions.items():
            for a in believe_actions:
                if isinstance(a, up.model.InstantaneousAction):
                    if any(p.simplify().is_false() for p in a.preconditions):
                        continue
                    out.write(f" (:action {character.name}-mental-action-{self._get_mangled_name(a)}")
                    out.write(f"\n  :parameters (")
                    self._write_parameters(out, a)
                    out.write(")")
                    self._write_untimed_preconditions(a, converter, out)
                    self._write_untimed_effects(a, converter, out, costs)
                    self._write_untimed_consenting(a, converter, out)
                    self._write_untimed_observing(a, converter, out)
                    out.write(")\n")
                else:
                    raise NotImplementedError
        
        for character, triggers in self.problem.believe_triggers.items():
            for a in triggers:
                if isinstance(a, up.model.InstantaneousAction):
                    if any(p.simplify().is_false() for p in a.preconditions):
                        continue
                    out.write(f" (:trigger {character.name}-believe-trigger-{self._get_mangled_name(a)}")
                    out.write(f"\n  :parameters (")
                    self._write_parameters(out, a)
                    out.write(")")
                    self._write_untimed_preconditions(a, converter, out)
                    self._write_untimed_effects(a, converter, out, costs)
                    out.write(")\n")
                else:
                    raise NotImplementedError
        
        for proc in self.problem.processes:

            if any(p.simplify().is_false() for p in proc.preconditions):
                continue
            out.write(f" (:process {self._get_mangled_name(proc)}")
            out.write(f"\n  :parameters (")
            self._write_parameters(out, proc)
            out.write(")")
            self._write_untimed_preconditions(proc, converter, out)
            if len(proc.effects) > 0:
                out.write("\n  :effect (and")
                for e in proc.effects:
                    _write_continuous_effects(
                        e,
                        out,
                        converter,
                    )
                out.write(")")
            out.write(")\n")
        for eve in self.problem.events:

            if any(p.simplify().is_false() for p in eve.preconditions):
                continue
            out.write(f" (:event {self._get_mangled_name(eve)}")
            out.write(f"\n  :parameters (")
            self._write_parameters(out, eve)
            out.write(")")
            self._write_untimed_preconditions(eve, converter, out)
            self._write_untimed_effects(eve, converter, out, costs)
            out.write(")\n")
        out.write(")\n")


def _write_untimed_consenting(self, item, converter, out):
    if len(item._consenting_actors) > 0:
        precond_str: list[str] = []
        for idx, (argpos, actor) in enumerate(item._consenting_actors):
            precond_str.append(f'?{actor.name}')
        out.write(f'\n  :consenting ({" ".join(precond_str)})')

def _write_untimed_observing(self, item, converter, out):
    if len(item._observing_preconditions) > 0:
        precond_str: list[str] = []
        for p in (c.simplify() for c in item._observing_preconditions):
            if not p.is_true():
                if p.is_and():
                    precond_str.extend(map(converter.convert, p.args))
                else:
                    precond_str.append(converter.convert(p))
        out.write(f'\n  :observing (and {" ".join(precond_str)})')

def _narrative_write_problem(self, out: IO[str]):
    if self.problem.name is None:
        name = "pddl"
    else:
        name = _get_pddl_name(self.problem, self.pddl_keywords)
    out.write(f"(define (problem {name}-problem)\n")
    out.write(f" (:domain {name}-domain)\n")
    if self.domain_objects is None:
        # This method populates the self._domain_objects map
        self._populate_domain_objects(ObjectsExtractor())
    assert self.domain_objects is not None
    if len(self.problem.user_types) > 0:
        out.write(" (:objects")
        for t in self.problem.user_types:
            constants_of_this_type = self.domain_objects.get(
                cast(_UserType, t), None
            )
            if constants_of_this_type is None:
                objects = [o for o in self.problem.all_objects if o.type == t]
            else:
                objects = [
                    o
                    for o in self.problem.all_objects
                    if o.type == t and o not in constants_of_this_type
                ]
            if len(objects) > 0:
                out.write(
                    f'\n   {" ".join([self._get_mangled_name(o) for o in objects])} - {self._get_mangled_name(t)}'
                )
        out.write("\n )\n")
    converter = ConverterToPDDLString(
        self.problem.environment, self._get_mangled_name
    )
    if isinstance(self.problem, up.model.htn.HierarchicalProblem):
        out.write(" (:htn")
        self._write_task_network(self.problem.task_network, out, converter)
        out.write(")\n")
    out.write(" (:init")
    for f, v in self.problem.initial_values.items():
        
        if f._content.payload.name in ['believes']:
            if v.is_true():
                out.write(f"\n             ")
                out.write(f"({f._content.payload.name} {converter.convert(f.args[0])} {converter.convert(f.args[1])})")
            elif v.is_false():
                pass
            continue
        
        if v.is_true():
            out.write(f"\n             ")
            out.write(f" {converter.convert(f)}")
        elif v.is_false():
            pass
        else:
            out.write(f"\n             ")
            out.write(f" (= {converter.convert(f)} {converter.convert(v)})")
    if self.problem.kind.has_actions_cost() or self.problem.kind.has_plan_length():
        out.write(f"\n             ")
        out.write(" (= (total-cost) 0)")
    for tm, le in self.problem.timed_effects.items():
        for e in le:
            out.write(f"\n             ")
            out.write(f" (at {str(converter.convert_fraction(tm.delay))}")
            _write_effect(
                e,
                None,
                out,
                converter,
                self.rewrite_bool_assignments,
                self._get_mangled_name,
            )
            out.write(f")")
    out.write(f"\n )\n")
    goals_str: List[str] = []
    for g in (c.simplify() for c in self.problem.goals):
        if g.is_and():
            goals_str.extend(map(converter.convert, g.args))
        else:
            goals_str.append(converter.convert(g))
    goals_string = "\n           ".join(goals_str)
    out.write(f" (:goal (and \n           {goals_string}\n        )\n )\n")
    if len(self.problem.trajectory_constraints) > 0:
        trajectory_constraints_str = "\n             ".join(
            [converter.convert(c) for c in self.problem.trajectory_constraints]
        )
        out.write(f" (:constraints {trajectory_constraints_str})\n")
    metrics = self.problem.quality_metrics
    if len(metrics) == 1:
        metric = metrics[0]
        out.write(" (:metric ")
        if metric.is_minimize_expression_on_final_state():
            assert isinstance(
                metric, up.model.metrics.MinimizeExpressionOnFinalState
            )
            out.write(f"minimize {converter.convert(metric.expression)}")
        elif metric.is_maximize_expression_on_final_state():
            assert isinstance(
                metric, up.model.metrics.MaximizeExpressionOnFinalState
            )
            out.write(f"maximize {converter.convert(metric.expression)}")
        elif (
            metric.is_minimize_action_costs()
            or metric.is_minimize_sequential_plan_length()
        ):
            out.write(f"minimize (total-cost)")
        elif metric.is_minimize_makespan():
            out.write(f"minimize (total-time)")
        else:
            raise NotImplementedError
        out.write(")\n")
    elif len(metrics) > 1:
        raise up.exceptions.UPUnsupportedProblemTypeError(
            "Only one metric is supported!"
        )
    out.write(")\n")


setattr(PDDLWriter, '_write_domain', _narrative_write_domain)
setattr(PDDLWriter, '_write_problem', _narrative_write_problem)
setattr(PDDLWriter, '_write_untimed_consenting', _write_untimed_consenting)
setattr(PDDLWriter, '_write_untimed_observing', _write_untimed_observing)