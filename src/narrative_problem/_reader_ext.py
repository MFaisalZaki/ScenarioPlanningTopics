import unified_planning as up
from unified_planning.shortcuts import (
    OperatorKind
)
from unified_planning.io.pddl_reader import (
    PDDLGrammar, 
    PDDLReader, 
    nested_expr, 
    CustomParseResults,
    TypesMap,
    Suppress, 
    Group, 
    Optional,
    Object,
    Word,
    alphas,
    alphanums,
    OneOrMore,
    ZeroOrMore,
    Keyword,
    one_of,
    set_results_name,
    Located,
    rest_of_line,
    typing,
    Union,
    htn,
    Dict,
    Callable,
    List,
    ParseResults,
    lineno, col,
    Fraction,
    OrderedDict,
    cast,
    ContingentProblem,
    UPUnsupportedProblemTypeError,
    Tuple
)


def _parse_exp_narrative_(
    self,
    problem: up.model.Problem,
    act: typing.Optional[Union[up.model.Transition, htn.Method, htn.TaskNetwork]],
    types_map: TypesMap,
    var: Dict[str, up.model.Variable],
    exp: CustomParseResults,
    complete_str: str,
) -> up.model.FNode:
    stack = [(var, exp, False)]
    solved: List[up.model.FNode] = []
    while len(stack) > 0:
        var, exp, status = stack.pop()
        if status:
            if exp[0].value == "-" and len(exp) == 2:  # unary minus
                solved.append(self._em.Times(-1, solved.pop()))
            elif exp[0].value in self._operators:  # n-ary operators
                op: Callable = self._operators[exp[0].value]
                solved.append(op(*[solved.pop() for _ in range(1, len(exp))]))
            elif exp[0].value in ["exists", "forall"]:  # quantifier operators
                q_op: Callable = (
                    self._em.Exists if exp[0].value == "exists" else self._em.Forall
                )
                solved.append(q_op(solved.pop(), *var.values()))
            elif (
                exp[0].value in self._trajectory_constraints
            ):  # trajectory_constraints reference
                t_op: Callable = self._trajectory_constraints[exp[0].value]
                solved.append(t_op(*[solved.pop() for _ in range(1, len(exp))]))
            elif problem.has_fluent(exp[0].value):  # fluent reference
                f = problem.fluent(exp[0].value)
                args = [solved.pop() for _ in range(1, len(exp))]
                try:
                    solved.append(self._em.FluentExp(f, tuple(args)))
                except Exception as e:
                    start_line, start_col = exp.line_start(
                        complete_str
                    ), exp.col_start(complete_str)
                    end_line, end_col = exp.line_end(complete_str), exp.col_end(
                        complete_str
                    )
                    raise SyntaxError(
                        repr(e)
                        + f"\nError from line: {start_line}, col {start_col} to line: {end_line}, col {end_col}"
                    )
            else:
                start_line, start_col = exp.line_start(complete_str), exp.col_start(
                    complete_str
                )
                end_line, end_col = exp.line_end(complete_str), exp.col_end(
                    complete_str
                )
                raise up.exceptions.UPUnreachableCodeError(
                    f"Invalid expression from line: {start_line}, col {start_col} to line: {end_line}, col {end_col}"
                )
        else:
            if isinstance(exp.value, ParseResults):
                if len(exp) == 0:  # empty precodition
                    solved.append(self._em.TRUE())
                elif exp[0].value == "-" and len(exp) == 2:  # unary minus
                    stack.append((var, exp, True))
                    stack.append((var, exp[1], False))
                elif exp[0].value in self._operators:  # n-ary operators
                    stack.append((var, exp, True))
                    for i in range(1, len(exp)):
                        stack.append((var, exp[i], False))
                elif exp[0].value in ["intends", "delegated", "believes"]:
                    params  = []
                    parameter_obj = up.model.parameter.Parameter #(param_name, param_type, self._env)
                    
                    actor   = self._parse_exp(problem, act, types_map, var, exp[1], complete_str)
                    # Check if the actor is OBJECT_EXP then we need to handle this differently.
                    if actor.node_type == OperatorKind.OBJECT_EXP: params += [parameter_obj(f'actor-{actor.type.name}', actor.type, self._env)]
                    else: params += [parameter_obj(f'actor-{str(actor)}', actor.type, self._env)]
                    
                    fact    = self._parse_exp(problem, act, types_map, var, exp[2], complete_str)
                    if fact.is_not(): params += [parameter_obj(fact.args[0]._content.payload.name, fact.type, self._env)]
                    else: params += [parameter_obj(fact._content.payload.name, fact.type, self._env)]
                        
                    # I think this is a problem. 
                    # So we need to have a fluent as intends(target, F)
                    fluent  = up.model.Fluent(exp[0].value, self._tm.BoolType(), params, self._env)
                    _new_fluent_key = (fluent.name, fluent.signature[1].name)
                    if not _new_fluent_key in list(map(lambda f: (f.name, f.signature[1].name), filter(lambda f: f.name in ['believes'], problem.fluents))):
                        problem.add_fluent(fluent)
                    solved.append(self._em.FluentExp(fluent, (actor, fact)))
                elif exp[0].value in ["justified"]:
                    assert False, "The justified operator is not supported in the current version of the narrative extension."
                elif exp[0].value in ["exists", "forall"]:  # quantifier operators
                    vars_string = " ".join([e.value for e in exp[1]])
                    vars_res = self._pp_parameters.parseString(vars_string)
                    new_vars = {}
                    for g in vars_res["params"]:
                        try:
                            t = types_map[
                                g.value[1] if len(g.value) > 1 else Object
                            ]
                        except KeyError:
                            g_start_line, g_start_col = lineno(
                                g.locn_start, complete_str
                            ), col(g.locn_start, complete_str)
                            g_end_line, g_end_col = lineno(
                                g.locn_end, complete_str
                            ), col(g.locn_end, complete_str)
                            raise SyntaxError(
                                f"Undefined variable's type: {g[1]}."
                                + f"\nError from line: {g_start_line}, col: {g_start_col} to line: {g_end_line}, col: {g_end_col}."
                            )
                        for o in g.value[0]:
                            new_vars[o] = up.model.Variable(o, t, self._env)
                    # new_vars are the variables defined by the quantifier currently being solved
                    # all_vars are the variables defined by all the quantifiers around this expression
                    stack.append((new_vars, exp, True))
                    all_vars = var.copy()
                    all_vars.update(new_vars)
                    stack.append((all_vars, exp[2], False))
                elif (
                    exp[0].value in self._trajectory_constraints
                ):  # trajectory_constraints reference
                    stack.append((var, exp, True))
                    for i in range(1, len(exp)):
                        stack.append((var, exp[i], False))
                elif problem.has_fluent(exp[0].value):  # fluent reference
                    stack.append((var, exp, True))
                    for i in range(1, len(exp)):
                        stack.append((var, exp[i], False))
                elif len(exp) == 1:  # expand an element inside brackets
                    stack.append((var, exp[0], False))
                else:
                    start_line, start_col = exp.line_start(
                        complete_str
                    ), exp.col_start(complete_str)
                    end_line, end_col = exp.line_end(complete_str), exp.col_end(
                        complete_str
                    )
                    raise SyntaxError(
                        f"Not able to handle: {complete_str[exp.locn_start: exp.locn_end]} found at line: {start_line}, col {start_col} to line: {end_line}, col {end_col}"
                    )
            elif isinstance(exp.value, str):
                if (
                    exp.value[0] == "?" and exp.value[1:] in var
                ):  # variable in a quantifier expression
                    solved.append(self._em.VariableExp(var[exp.value[1:]]))
                elif exp.value[0] == "?":  # action parameter
                    assert act is not None
                    try:
                        solved.append(
                            self._em.ParameterExp(act.parameter(exp.value[1:]))
                        )
                    except ValueError:
                        start_line, start_col = exp.line_start(
                            complete_str
                        ), exp.col_start(complete_str)
                        end_line, end_col = exp.line_end(complete_str), exp.col_end(
                            complete_str
                        )
                        raise SyntaxError(
                            f"Undefined name found: {exp.value[1:]}.\nError in expression from"
                            + f" line: {start_line}, col {start_col} to line: {end_line}, col {end_col}"
                        )
                elif problem.has_fluent(exp.value):  # fluent
                    solved.append(self._em.FluentExp(problem.fluent(exp.value)))
                elif problem.has_object(exp.value):  # object
                    solved.append(self._em.ObjectExp(problem.object(exp.value)))
                else:  # number
                    try:
                        n = Fraction(exp.value)
                    except ValueError:
                        start_line, start_col = exp.line_start(
                            complete_str
                        ), exp.col_start(complete_str)
                        end_line, end_col = exp.line_end(complete_str), exp.col_end(
                            complete_str
                        )
                        raise SyntaxError(
                            f"Found invalid expression: {complete_str[exp.locn_start:exp.locn_end]}. From line: {start_line}, col {start_col} to line: {end_line}, col {end_col}"
                        )
                    if n.denominator == 1:
                        solved.append(self._em.Int(n.numerator))
                    else:
                        solved.append(self._em.Real(n))
            else:
                start_line, start_col = exp.line_start(complete_str), exp.col_start(
                    complete_str
                )
                end_line, end_col = exp.line_end(complete_str), exp.col_end(
                    complete_str
                )
                raise SyntaxError(
                    f"Not able to handle: {exp}, from line: {start_line}, col {start_col} to line: {end_line}, col {end_col}"
                )
    assert len(solved) == 1  # sanity check
    return solved.pop()

def _parse_problem_narrative_ext(
    self,
    domain_res: ParseResults,
    domain_str: str,
    problem_res: typing.Optional[ParseResults],
    problem_str=typing.Optional[str],
) -> "up.model.Problem":
    problem: up.model.Problem
    if ":hierarchy" in set(domain_res.get("features", [])):
        problem = htn.HierarchicalProblem(
            domain_res["name"],
            self._env,
            initial_defaults={self._tm.BoolType(): self._em.FALSE()},
        )
    elif ":contingent" in set(domain_res.get("features", [])):
        problem = up.model.ContingentProblem(
            domain_res["name"],
            self._env,
            initial_defaults={self._tm.BoolType(): self._em.FALSE()},
        )
    else:
        problem = up.model.Problem(
            domain_res["name"],
            self._env,
            initial_defaults={self._tm.BoolType(): self._em.FALSE()},
        )

    types_map: TypesMap = {}
    object_type_needed: bool = self._check_if_object_type_is_needed(domain_res)

    # extract all type declarations into a dictionary
    type_declarations: Dict[str, typing.Optional[str]] = {}
    for type_line in domain_res.get("types", []):
        father_name = None if len(type_line) <= 1 else str(type_line[1])
        if father_name is None and object_type_needed:
            father_name = Object
        for declared_type in type_line[0]:
            declared_type = str(declared_type)
            if declared_type in type_declarations:
                raise SyntaxError(
                    f"Type {declared_type} is declared more than once"
                )
            type_declarations[declared_type] = father_name

    # Processes a type and adds it to the `types_map`.
    # If the father was not previously declared, it will be recursively declared as well.
    def declare_type(
        type: str,
        father_name: typing.Optional[str],
    ):
        if type in types_map:
            # type was already processed which might happen if it already appeared as the parent of another type
            return
        father: typing.Optional["up.model.Type"]
        if father_name is None:
            father = None
        elif father_name in types_map:
            father = types_map[father_name]
        elif father_name in type_declarations:
            # father exists but was not processed yet. Force processing immediately
            declare_type(father_name, type_declarations[father_name])
            father = types_map[father_name]
        elif father_name == Object and not object_type_needed:
            father = None
        else:  # not "object" and not explicitly declared
            father = self._env.type_manager.UserType(str(father_name), None)
            types_map[father_name] = father
        # we identified the father, add the type to our map
        types_map[type] = self._env.type_manager.UserType(str(type), father)
        # Force declaration of the type in the `Problem`, even if it is not explicitly used yet
        problem._add_user_type(types_map[type])

    # declare all types
    for declared_type, father_name in type_declarations.items():
        declare_type(declared_type, father_name)

    if object_type_needed and Object not in types_map:
        # The object type is needed, but has not been defined explicitly. We manually define it
        types_map[Object] = self._env.type_manager.UserType("object", None)

    has_actions_cost = False

    for p in domain_res.get("predicates", []):
        n = p[0]
        params = OrderedDict()
        for g in p[1]:
            try:
                param_type = types_map[g.value[1] if len(g.value) > 1 else Object]
            except KeyError:
                g_start_line, g_start_col = lineno(g.locn_start, domain_str), col(
                    g.locn_start, domain_str
                )
                g_end_line, g_end_col = lineno(g.locn_end, domain_str), col(
                    g.locn_end, domain_str
                )
                raise SyntaxError(
                    f"Undefined parameter's type: {g.value[1]}."
                    + f"\nError from line: {g_start_line}, col: {g_start_col} to line: {g_end_line}, col: {g_end_col}."
                )
            for param_name in g.value[0]:
                params[param_name] = param_type
        f = up.model.Fluent(n, self._tm.BoolType(), params, self._env)
        problem.add_fluent(f)

    for p in domain_res.get("functions", []):
        n = p[0]
        params = OrderedDict()
        for g in p[1]:
            g_start_line, g_start_col = lineno(g.locn_start, domain_str), col(
                g.locn_start, domain_str
            )
            g_end_line, g_end_col = lineno(g.locn_end, domain_str), col(
                g.locn_end, domain_str
            )
            try:
                param_type = types_map[g.value[1] if len(g.value) > 1 else Object]
            except KeyError:
                raise SyntaxError(
                    f"Undefined parameter's type: {g.value[1]}."
                    + f"\nError from line: {g_start_line}, col: {g_start_col} to line: {g_end_line}, col: {g_end_col}."
                )
            for param_name in g.value[0]:
                if param_name not in params:
                    params[param_name] = param_type
                else:
                    g_start_line, g_start_col = lineno(
                        g.locn_start, domain_str
                    ), col(g.locn_start, domain_str)
                    g_end_line, g_end_col = lineno(g.locn_end, domain_str), col(
                        g.locn_end, domain_str
                    )
                    raise SyntaxError(
                        f"In definition of function {n} the parameter {param_name} "
                        + f"is defined twice.\nError from line: {g_start_line}, col: {g_start_col}"
                        + f" to line: {g_end_line}, col: {g_end_col}."
                    )
        f = up.model.Fluent(n, self._tm.RealType(), params, self._env)
        if n == "total-cost":
            has_actions_cost = True
            self._totalcost = cast(up.model.FNode, self._em.FluentExp(f))
        problem.add_fluent(f)

    for g in domain_res.get("constants", []):
        try:
            t = types_map[g.value[1] if len(g.value) > 1 else Object]
        except KeyError:
            g_start_line, g_start_col = lineno(g.locn_start, domain_str), col(
                g.locn_start, domain_str
            )
            g_end_line, g_end_col = lineno(g.locn_end, domain_str), col(
                g.locn_end, domain_str
            )
            raise SyntaxError(
                f"Undefined variable's type: {g.value[1]}."
                + f"\nError from line: {g_start_line}, col: {g_start_col} to line: {g_end_line}, col: {g_end_col}."
            )
        for o in g.value[0]:
            problem.add_object(up.model.Object(o, t, problem.environment))

    for task in domain_res.get("tasks", []):
        assert isinstance(problem, htn.HierarchicalProblem)
        name = task["name"]
        task_params = OrderedDict()
        for g in task.get("params", []):
            try:
                t = types_map[g.value[1] if len(g.value) > 1 else Object]
            except KeyError:
                g_start_line, g_start_col = lineno(g.locn_start, domain_str), col(
                    g.locn_start, domain_str
                )
                g_end_line, g_end_col = lineno(g.locn_end, domain_str), col(
                    g.locn_end, domain_str
                )
                raise SyntaxError(
                    f"Undefined parameter's type: {g.value[1]}."
                    + f"\nError from line: {g_start_line}, col: {g_start_col} to line: {g_end_line}, col: {g_end_col}."
                )
            for p in g.value[0]:
                task_params[p] = t
        task = htn.Task(name, task_params)
        problem.add_task(task)

    for a in domain_res.get("actions", []):
        n = a["name"]
        a_params = OrderedDict()
        for g in a.get("params", []):
            try:
                t = types_map[g.value[1] if len(g.value) > 1 else Object]
            except KeyError:
                g_start_line, g_start_col = lineno(g.locn_start, domain_str), col(
                    g.locn_start, domain_str
                )
                g_end_line, g_end_col = lineno(g.locn_end, domain_str), col(
                    g.locn_end, domain_str
                )
                raise SyntaxError(
                    f"Undefined parameter's type: {g.value[1]}."
                    + f"\nError from line: {g_start_line}, col: {g_start_col} to line: {g_end_line}, col: {g_end_col}."
                )
            for p in g.value[0]:
                a_params[p] = t
        if "duration" in a:
            dur_act = up.model.DurativeAction(n, a_params, self._env)
            dur = CustomParseResults(a["duration"][0])
            if dur[0].value == "=":
                dur_act.set_fixed_duration(
                    self._parse_exp(
                        problem, dur_act, types_map, {}, dur[2], domain_str
                    )
                )
            elif dur[0].value == "and":
                upper = None
                lower = None
                for j in range(1, len(dur)):
                    if dur[j][0].value == ">=" and lower is None:
                        lower = self._parse_exp(
                            problem, dur_act, types_map, {}, dur[j][2], domain_str
                        )
                    elif dur[j][0].value == "<=" and upper is None:
                        upper = self._parse_exp(
                            problem, dur_act, types_map, {}, dur[j][2], domain_str
                        )
                    else:
                        raise SyntaxError(
                            f"Not able to handle duration constraint of action {n}"
                            + f"Line: {dur.line_start(domain_str)}, col: {dur.col_start(domain_str)}",
                        )
                if lower is None or upper is None:
                    raise SyntaxError(
                        f"Not able to handle duration constraint of action {n}"
                        + f"Line: {dur.line_start(domain_str)}, col: {dur.col_start(domain_str)}",
                    )
                d = up.model.ClosedDurationInterval(lower, upper)
                dur_act.set_duration_constraint(d)
            else:
                raise SyntaxError(
                    f"Not able to handle duration constraint of action {n}"
                    + f"Line: {dur.line_start(domain_str)}, col: {dur.col_start(domain_str)}",
                )
            cond = CustomParseResults(a["cond"][0])
            self._add_condition(problem, dur_act, cond, types_map, domain_str)
            eff = CustomParseResults(a["eff"][0])
            self._add_timed_effects(problem, dur_act, types_map, eff, domain_str)
            problem.add_action(dur_act)
            has_actions_cost = has_actions_cost and self._durative_action_has_cost(
                dur_act
            )
        else:
            act: typing.Optional[
                Union[up.model.SensingAction, up.model.InstantaneousAction]
            ] = None
            if "obs" in a:
                act = up.model.SensingAction(n, a_params, self._env)
                obs_fluent = CustomParseResults(a["obs"][0])
                if obs_fluent[0].value == "and":  # more than 1 fluent
                    for i in range(1, len(obs_fluent)):
                        act.add_observed_fluent(
                            self._parse_exp(
                                problem,
                                act,
                                types_map,
                                {},
                                obs_fluent[i],
                                domain_str,
                            )
                        )
                else:
                    act.add_observed_fluent(
                        self._parse_exp(
                            problem, act, types_map, {}, obs_fluent, domain_str
                        )
                    )
            else:
                act = up.model.InstantaneousAction(n, a_params, self._env)
            if "pre" in a:
                act.add_precondition(
                    self._parse_exp(
                        problem,
                        act,
                        types_map,
                        {},
                        CustomParseResults(a["pre"][0]),
                        domain_str,
                    )
                )
            if "eff" in a:
                self._add_effect(
                    problem,
                    act,
                    types_map,
                    CustomParseResults(a["eff"][0]),
                    domain_str,
                )

            if "cons" in a and len(a["cons"]) > 0:
                self._add_consenting(
                    problem,
                    act,
                    types_map,
                    CustomParseResults(a["cons"][0]),
                    domain_str
                )
            
            if "obsc" in a and len(a["obsc"]) > 0:
                act.add_observing(
                    self._parse_exp(
                        problem,
                        act,
                        types_map,
                        {},
                        CustomParseResults(a["obsc"][0]),
                        domain_str,
                    )
                )

            problem.add_action(act)
            has_actions_cost = (
                has_actions_cost and self._instantaneous_action_has_cost(act)
            )

    for a in domain_res.get("triggers", []):
        n = a["name"]
        a_params = OrderedDict()
        for g in a.get("params", []):
            try:
                t = types_map[g.value[1] if len(g.value) > 1 else Object]
            except KeyError:
                g_start_line, g_start_col = lineno(g.locn_start, domain_str), col(
                    g.locn_start, domain_str
                )
                g_end_line, g_end_col = lineno(g.locn_end, domain_str), col(
                    g.locn_end, domain_str
                )
                raise SyntaxError(
                    f"Undefined parameter's type: {g.value[1]}."
                    + f"\nError from line: {g_start_line}, col: {g_start_col} to line: {g_end_line}, col: {g_end_col}."
                )
            for p in g.value[0]:
                a_params[p] = t
        
        act = up.model.InstantaneousAction(n, a_params, self._env)
        if "pre" in a:
            act.add_precondition(
                self._parse_exp(
                    problem,
                    act,
                    types_map,
                    {},
                    CustomParseResults(a["pre"][0]),
                    domain_str,
                )
            )
        if "eff" in a:
            self._add_effect(
                problem,
                act,
                types_map,
                CustomParseResults(a["eff"][0]),
                domain_str,
            )

        pass
        problem.add_trigger(act)
        has_actions_cost = (
            has_actions_cost and self._instantaneous_action_has_cost(act)
        )
    
    for a in domain_res.get("utilities", []):
        n = a["name"]
        a_params = OrderedDict()
        for g in a.get("params", []):
            try:
                t = types_map[g.value[1] if len(g.value) > 1 else Object]
            except KeyError:
                g_start_line, g_start_col = lineno(g.locn_start, domain_str), col(
                    g.locn_start, domain_str
                )
                g_end_line, g_end_col = lineno(g.locn_end, domain_str), col(
                    g.locn_end, domain_str
                )
                raise SyntaxError(
                    f"Undefined parameter's type: {g.value[1]}."
                    + f"\nError from line: {g_start_line}, col: {g_start_col} to line: {g_end_line}, col: {g_end_col}."
                )
            for p in g.value[0]:
                a_params[p] = t
        
        act = up.model.InstantaneousAction(n, a_params, self._env)
        if "pre" in a:
            act.add_precondition(
                self._parse_exp(
                    problem,
                    act,
                    types_map,
                    {},
                    CustomParseResults(a["pre"][0]),
                    domain_str,
                )
            )
        if "eff" in a:
            self._add_effect(
                problem,
                act,
                types_map,
                CustomParseResults(a["eff"][0]),
                domain_str,
            )
            
        problem.add_characters_utility(act)

    for m in domain_res.get("methods", []):
        assert isinstance(problem, htn.HierarchicalProblem)
        name = m["name"]
        method_params = OrderedDict()
        for g in m.get("params", []):
            t = types_map[g.value[1] if len(g.value) > 1 else Object]
            for p in g.value[0]:
                method_params[p] = t

        method = htn.Method(name, method_params)
        achieved_task = CustomParseResults(m["task"][0])
        pnames = []
        for i in range(1, len(achieved_task)):
            pname = achieved_task[i].value
            if pname[0] != "?":
                raise SyntaxError(
                    f"All arguments of the task {achieved_task} should be parameters."
                    + f"Line: {achieved_task.line_start(domain_str)}, col: {achieved_task.col_start(domain_str)}",
                )
            pnames.append(pname)
        achieved_task_params = [method.parameter(pname[1:]) for pname in pnames]
        method.set_task(
            problem.get_task(achieved_task[0].value), *achieved_task_params
        )
        if "ordered-subtasks" in m:
            ost = CustomParseResults(m.get("ordered-subtasks")[0])
            ord_subs = self._parse_subtasks(
                ost, method, problem, types_map, domain_str
            )
            for s in ord_subs:
                method.add_subtask(s)
            method.set_ordered(*ord_subs)
        if "subtasks" in m:
            st = CustomParseResults(m.get("subtasks")[0])
            subs = self._parse_subtasks(st, method, problem, types_map, domain_str)
            for s in subs:
                method.add_subtask(s)
        if "ordering" in m:
            stack = [CustomParseResults(m.get("ordering")[0])]
            while stack:
                ordering = stack.pop(0)
                if len(ordering) == 0:
                    pass
                elif ordering[0].value == "and":
                    # add the rest of the expression to the queue
                    for i in range(1, len(ordering)):
                        stack.append(ordering[i])
                elif ordering[0].value == "<":
                    if len(ordering) != 3:
                        raise SyntaxError(
                            f"Wrong number of parameters in ordering relation: {ordering}"
                            + f"Line: {ordering.line_start(domain_str)}, col: {ordering.col_start(domain_str)}",
                        )
                    left = method.get_subtask(ordering[1].value)
                    right = method.get_subtask(ordering[2].value)
                    method.set_strictly_before(left, right)
                else:
                    raise SyntaxError(
                        f"Invalid expression in ordering, expected 'and' or '<' but got '{ordering[0]}"
                        + f"Line: {ordering.line_start(domain_str)}, col: {ordering.col_start(domain_str)}",
                    )
        if "precondition" in m:
            method.add_precondition(
                self._parse_exp(
                    problem,
                    method,
                    types_map,
                    {},
                    CustomParseResults(m["precondition"][0]),
                    domain_str,
                )
            )
        problem.add_method(method)

    if problem_res is not None:
        assert problem_str is not None
        problem.name = problem_res["name"]

        for g in problem_res.get("objects", []):
            t = types_map[g[1] if len(g) > 1 else Object]
            for o in g[0]:
                problem.add_object(up.model.Object(o, t, problem.environment))

        tasknet = problem_res.get("htn", None)
        if tasknet is not None:
            assert isinstance(problem, htn.HierarchicalProblem)

            for tn_variables in tasknet.get("params", []):
                tn_var_type = types_map[
                    tn_variables.value[1] if len(tn_variables.value) > 1 else Object
                ]
                for tn_var_name in tn_variables.value[0]:
                    problem.task_network.add_variable(tn_var_name, tn_var_type)

            ta = tasknet.get("tasks", None)
            if ta:
                subtasks = self._parse_subtasks(
                    CustomParseResults(ta[0]),
                    problem.task_network,
                    problem,
                    types_map,
                    problem_str,
                )
                for task in subtasks:
                    problem.task_network.add_subtask(task)

            ot = tasknet.get("ordered-tasks", None)
            if ot:
                subtasks = self._parse_subtasks(
                    CustomParseResults(ot[0]),
                    problem.task_network,
                    problem,
                    types_map,
                    problem_str,
                )
                prev = None
                for task in subtasks:
                    cur = problem.task_network.add_subtask(task)
                    if prev is not None:
                        problem.task_network.set_strictly_before(prev, cur)
                    prev = cur

            oq = tasknet.get("ordering", None)
            stack = []
            if oq:
                stack.append(CustomParseResults(oq[0]))
            while len(stack) > 0:
                ordering = stack.pop(0)
                if len(ordering) == 0:
                    pass
                elif ordering[0].value == "and":
                    # add the rest of the expression to the queue
                    for i in range(1, len(ordering)):
                        stack.append(ordering[i])
                elif ordering[0].value == "<":
                    if len(ordering) != 3:
                        raise SyntaxError(
                            f"Wrong number of parameters in ordering relation: {ordering}"
                            + f"Line: {ordering.line_start(domain_str)}, col: {ordering.col_start(domain_str)}",
                        )
                    left = problem.task_network.get_subtask(ordering[1].value)
                    right = problem.task_network.get_subtask(ordering[2].value)
                    problem.task_network.set_strictly_before(left, right)
                else:
                    raise SyntaxError(
                        f"Invalid expression in ordering, expected 'and' or '<' but got '{ordering[0]}"
                        + f"Line: {ordering.line_start(domain_str)}, col: {ordering.col_start(domain_str)}",
                    )

            cs = tasknet.get("constraints", None)
            if cs:
                constraints = CustomParseResults(cs[0])
                for i in range(len(constraints)):
                    constraint = constraints[i]
                    problem.task_network.add_constraint(
                        self._parse_exp(
                            problem,
                            problem.task_network,
                            types_map,
                            {},
                            constraint,
                            problem_str,
                        )
                    )

        init_list = problem_res.get("init", [])
        if len(init_list) == 1 and list(init_list[0].value[0].value) == ["and"]:
            init_list = init_list[0].value[1:]
        for j in init_list:
            init = CustomParseResults(j)
            operator = init[0].value
            if operator == "=":
                problem.set_initial_value(
                    self._parse_exp(
                        problem, None, types_map, {}, init[1], problem_str
                    ),
                    self._parse_exp(
                        problem, None, types_map, {}, init[2], problem_str
                    ),
                )
            elif (
                len(init) == 3
                and operator == "at"
                and init[1].value.replace(".", "", 1).isdigit()
            ):
                try:
                    ti = up.model.StartTiming(Fraction(init[1].value))
                except ValueError:
                    start_line, start_col = init.line_start(
                        problem_str
                    ), init.col_start(problem_str)
                    end_line, end_col = init.line_end(problem_str), init.col_end(
                        problem_str
                    )
                    raise SyntaxError(
                        f"Expected number, found {init[1].value} in expression from line: {start_line}, col {start_col} to line: {end_line}, col {end_col}"
                    )
                if init[2][0].value in ["assign", "increase", "decrease"]:
                    fe = self._parse_exp(
                        problem, None, types_map, {}, init[2][1], problem_str
                    )
                    va = self._parse_exp(
                        problem, None, types_map, {}, init[2][2], problem_str
                    )
                    if init[2][0].value == "assign":
                        problem.add_timed_effect(ti, fe, va)
                    elif init[2][0].value == "increase":
                        problem.add_increase_effect(ti, fe, va)
                    elif init[2][0].value == "decrease":
                        problem.add_decrease_effect(ti, fe, va)
                else:
                    va = self._parse_exp(
                        problem, None, types_map, {}, init[2], problem_str
                    )
                    if va.is_fluent_exp():
                        problem.add_timed_effect(ti, va, self._em.TRUE())
                    elif va.is_not():
                        problem.add_timed_effect(ti, va.arg(0), self._em.FALSE())
                    else:
                        raise SyntaxError(
                            f"Not able to handle this TIL {init}"
                            + f"Line: {init.line_start(problem_str)}, col: {init.col_start(problem_str)}",
                        )
            elif operator == "oneof":
                assert isinstance(problem, ContingentProblem)
                fluents = [
                    self._parse_exp(
                        problem, None, types_map, {}, init[x], problem_str
                    )
                    for x in range(1, len(init))
                ]
                problem.add_oneof_initial_constraint(fluents)
            elif operator == "or":
                assert isinstance(problem, ContingentProblem)
                fluents = [
                    self._parse_exp(
                        problem, None, types_map, {}, init[x], problem_str
                    )
                    for x in range(1, len(init))
                ]
                problem.add_or_initial_constraint(fluents)
            elif operator == "unknown":
                assert isinstance(problem, ContingentProblem)
                if len(init) != 2:
                    raise SyntaxError(
                        "`unknown` constraint requires exactly one argument."
                        + f"Line: {init.line_start(problem_str)}, col: {init.col_start(problem_str)}",
                    )
                arg = self._parse_exp(
                    problem, None, types_map, {}, init[1], problem_str
                )
                problem.add_unknown_initial_constraint(arg)
            else:
                exp = self._parse_exp(
                    problem, None, types_map, {}, init, problem_str
                )
                _exp_fluent = exp._content.payload
                if _exp_fluent.name in ['believes']:
                    _init_value_ = self._em.FALSE() if exp.args[-1].is_not() else self._em.TRUE()
                    _actor = exp.args[0]
                    _content = exp.args[-1].args[0] if exp.args[-1].is_not() else exp.args[1]
                    _new_exp = self._em.FluentExp(_exp_fluent, (_actor, _content))
                    # check if the fluent is not, the the initial value is false, otherwise true.
                    # also, we will need to remove the not.
                    problem.set_initial_value(
                        _new_exp,
                        _init_value_
                    )
                elif not exp.is_not():
                    if not exp.is_fluent_exp():
                        raise SyntaxError(
                            f"In init expected predicate, found {exp}\n"
                            + f"Line: {init.line_start(problem_str)}, col: {init.col_start(problem_str)}",
                        )
                    problem.set_initial_value(
                        exp,
                        self._em.TRUE(),
                    )
                elif not exp.arg(0).is_fluent_exp():
                    raise SyntaxError(
                        f"In init expected (not predicate), found {exp}\n"
                        + f"Line: {init.line_start(problem_str)}, col: {init.col_start(problem_str)}",
                    )
        if "goal" in problem_res:
            problem.add_goal(
                self._parse_exp(
                    problem,
                    None,
                    types_map,
                    {},
                    CustomParseResults(problem_res["goal"][0]),
                    problem_str,
                )
            )
        elif not isinstance(problem, htn.HierarchicalProblem):
            raise SyntaxError("Missing goal section in problem file.")

        if "constraints" in problem_res:
            for tc in problem_res["constraints"]:
                problem.add_trajectory_constraint(
                    self._parse_exp(
                        problem,
                        None,
                        types_map,
                        {},
                        CustomParseResults(tc),
                        problem_str,
                    )
                )

        has_actions_cost = has_actions_cost and self._problem_has_actions_cost(
            problem
        )
        optimization = problem_res.get("optimization", None)
        m = problem_res.get("metric", None)

        if m is not None:
            metric = CustomParseResults(m[0])
            if (
                optimization == "minimize"
                and len(metric) == 1
                and metric[0].value == "total-time"
            ):
                problem.add_quality_metric(up.model.metrics.MinimizeMakespan())
            else:
                metric_exp = self._parse_exp(
                    problem, None, types_map, {}, metric, problem_str
                )
                if (
                    has_actions_cost
                    and optimization == "minimize"
                    and metric_exp == self._totalcost
                ):
                    costs: Dict[up.model.Action, up.model.Expression] = {}
                    problem._fluents.remove(self._totalcost.fluent())
                    if self._totalcost in problem._initial_value:
                        problem._initial_value.pop(self._totalcost)
                    start_timing, end_timing = (
                        up.model.StartTiming(),
                        up.model.EndTiming(),
                    )
                    for a in problem.actions:
                        if isinstance(a, up.model.InstantaneousAction):
                            cost = None
                            for e in a.effects:
                                if e.fluent == self._totalcost:
                                    cost = e
                                    break
                            if cost is not None:
                                costs[a] = cost.value
                                a._effects.remove(cost)
                                if cost.value != 1:
                                    use_plan_length = False
                            else:
                                use_plan_length = False
                        else:
                            assert isinstance(a, up.model.DurativeAction)
                            use_plan_length = False
                            cost, effects_list = None, None
                            for timing, el in a.effects.items():
                                if timing in (start_timing, end_timing):
                                    for e in el:
                                        if e.fluent == self._totalcost:
                                            if cost is not None:
                                                raise UPUnsupportedProblemTypeError(
                                                    f"Action {a.name} has more than one effect modifying it's cost"
                                                )
                                            cost, effects_list = e, el
                                            break
                            if cost is not None:
                                assert effects_list is not None
                                costs[a] = cost.value
                                effects_list.remove(cost)
                            else:
                                use_plan_length = False
                    if use_plan_length:
                        problem.add_quality_metric(
                            up.model.metrics.MinimizeSequentialPlanLength()
                        )
                    else:
                        problem.add_quality_metric(
                            up.model.metrics.MinimizeActionCosts(
                                costs, self._em.Int(0)
                            )
                        )
                else:
                    if optimization == "minimize":
                        problem.add_quality_metric(
                            up.model.metrics.MinimizeExpressionOnFinalState(
                                metric_exp
                            )
                        )
                    elif optimization == "maximize":
                        problem.add_quality_metric(
                            up.model.metrics.MaximizeExpressionOnFinalState(
                                metric_exp
                            )
                        )
    return problem

def _add_consenting(
    self,
    problem: up.model.Problem,
    act: Union[up.model.InstantaneousAction, up.model.DurativeAction],
    types_map: TypesMap,
    exp: CustomParseResults,
    complete_str: str,
    cond: Union[up.model.FNode, bool] = True,
    timing: typing.Optional[up.model.Timing] = None,
    forall_variables: typing.Optional[Dict[str, up.model.Variable]] = None,
):
    for i, p in enumerate(exp.value[0]):
        try:
            act.add_agent(self._em.ParameterExp(act.parameter(p)))
        except ValueError:
            pass


setattr(PDDLReader, '_parse_exp',     _parse_exp_narrative_)
setattr(PDDLReader, '_parse_problem', _parse_problem_narrative_ext)
setattr(PDDLReader, '_add_consenting', _add_consenting)