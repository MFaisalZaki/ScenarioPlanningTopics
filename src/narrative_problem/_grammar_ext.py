from unified_planning.io.pddl_reader import (
    PDDLGrammar, 
    nested_expr, 
    Suppress, 
    Group, 
    Optional,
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
)

def __narrative_grammar_ext_init__(self):
    name = Word(alphas, alphanums + "_" + "-")
    variable = Suppress("?") + name

    require_def = (
        Suppress("(")
        + ":requirements"
        + OneOrMore(
            one_of(
                ":strips :typing :negative-preconditions :disjunctive-preconditions :equality :existential-preconditions :universal-preconditions :quantified-preconditions :conditional-effects :fluents :numeric-fluents :adl :durative-actions :duration-inequalities :timed-initial-literals :timed-initial-effects :action-costs :hierarchy :method-preconditions :constraints :contingent :preferences :expression-variables :delegation :intentionality :belief :domain-axioms"
            )
        )
        + Suppress(")")
    )

    types_def = (
        Suppress("(")
        + ":types"
        - set_results_name(
            OneOrMore(
                Group(Group(OneOrMore(name)) + Optional(Suppress("-") + name))
            ),
            "types",
        )
        + Suppress(")")
    )

    constants_def = (
        Suppress("(")
        + ":constants"
        - set_results_name(
            ZeroOrMore(
                Group(
                    Located(Group(OneOrMore(name)) + Optional(Suppress("-") + name))
                )
            ),
            "constants",
        )
        + Suppress(")")
    )

    predicate = (
        Suppress("(")
        + Group(
            name
            + Group(
                ZeroOrMore(
                    Group(
                        Located(
                            Group(OneOrMore(variable))
                            + Optional(Suppress("-") + name)
                        )
                    )
                )
            )
        )
        + Suppress(")")
    )

    predicates_def = (
        Suppress("(")
        + ":predicates"
        - set_results_name(Group(OneOrMore(predicate)), "predicates")
        + Suppress(")")
    )

    functions_def = (
        Suppress("(")
        + ":functions"
        - set_results_name(
            Group(OneOrMore(predicate + Optional(Suppress("- number")))),
            "functions",
        )
        + Suppress(")")
    )

    parameters = set_results_name(
        ZeroOrMore(
            Group(
                Located(Group(OneOrMore(variable)) + Optional(Suppress("-") + name))
            )
        ),
        "params",
    )

    cons = set_results_name(
        Suppress("(")
        - ZeroOrMore(
            Group(
                Located(Group(OneOrMore(variable)) + Optional(Suppress("-") + name))
            )
        )
        + Suppress(")"),
        "cons",
    )

    action_def = Group(
        Suppress("(")
        + ":action"
        - set_results_name(name, "name")
        + ":parameters"
        - Suppress("(")
        + parameters
        + Suppress(")")
        + Optional(":precondition" - set_results_name(nested_expr(), "pre"))
        + Optional(":effect"       - set_results_name(nested_expr(), "eff"))
        + Optional(":consenting"   - cons)
        + Optional(":observing"    - set_results_name(nested_expr(), "obsc"))
        + Suppress(")")
    )

    trigger_def = Group(
        Suppress("(")
        + ":trigger"
        - set_results_name(name, "name")
        + ":parameters"
        - Suppress("(")
        + parameters
        + Suppress(")")
        + Optional(":precondition" - set_results_name(nested_expr(), "pre"))
        + Optional(":effect"       - set_results_name(nested_expr(), "eff"))
        + Suppress(")")
    )

    utility_def = Group(
        Suppress("(")
        + ":utility"
        - set_results_name(name, "name")
        + ":parameters"
        - Suppress("(")
        + parameters
        + Suppress(")")
        + Optional(":precondition" - set_results_name(nested_expr(), "pre"))
        + Optional(":effect"       - set_results_name(nested_expr(), "eff"))
        + Suppress(")")
    )


    dur_action_def = Group(
        Suppress("(")
        + ":durative-action"
        - set_results_name(name, "name")
        + ":parameters"
        - Suppress("(")
        + parameters
        + Suppress(")")
        + ":duration"
        - set_results_name(nested_expr(), "duration")
        + ":condition"
        - set_results_name(nested_expr(), "cond")
        + ":effect"
        - set_results_name(nested_expr(), "eff")
        + Suppress(")")
    )

    task_def = Group(
        Suppress("(")
        + ":task"
        - set_results_name(name, "name")
        + ":parameters"
        - Suppress("(")
        + parameters
        + Suppress(")")
        + Suppress(")")
    )

    method_def = Group(
        Suppress("(")
        + ":method"
        - set_results_name(name, "name")
        + ":parameters"
        - Suppress("(")
        + parameters
        + Suppress(")")
        + ":task"
        - set_results_name(nested_expr(), "task")
        + Optional(
            ":precondition" - set_results_name(nested_expr(), "precondition")
        )
        + Optional(
            one_of(":ordered-subtasks :ordered-tasks")
            - set_results_name(nested_expr(), "ordered-subtasks")
        )
        + Optional(
            one_of(":subtasks :tasks") - set_results_name(nested_expr(), "subtasks")
        )
        + Optional(":ordering" - set_results_name(nested_expr(), "ordering"))
        + Optional(":constraints" - set_results_name(nested_expr(), "constraints"))
        + Suppress(")")
    )

    domain = (
        Suppress("(")
        + "define"
        + Suppress("(")
        + "domain"
        + set_results_name(name, "name")
        + Suppress(")")
        + set_results_name(Optional(require_def), "features")
        + Optional(types_def)
        + Optional(constants_def)
        + Optional(predicates_def)
        + Optional(functions_def)
        + set_results_name(Group(ZeroOrMore(task_def)), "tasks")
        + set_results_name(Group(ZeroOrMore(method_def)), "methods")
        + set_results_name(
            Group(ZeroOrMore(action_def | dur_action_def)), "actions"
        )
        + set_results_name(
            Group(ZeroOrMore(trigger_def)), "triggers"
        )
        + set_results_name(
            Group(ZeroOrMore(utility_def)), "utilities"
        )
        + Suppress(")")
    )

    objects = set_results_name(
        ZeroOrMore(Group(Group(OneOrMore(name)) + Optional(Suppress("-") + name))),
        "objects",
    )

    htn_def = Group(
        Suppress("(")
        + ":htn"
        - Optional(":parameters" - Suppress("(") + parameters + Suppress(")"))
        + Optional(
            one_of(":ordered-tasks :ordered-subtasks")
            - set_results_name(nested_expr(), "ordered-tasks")
        )
        + Optional(
            one_of(":tasks :subtasks") - set_results_name(nested_expr(), "tasks")
        )
        + Optional(":ordering" - set_results_name(nested_expr(), "ordering"))
        + Optional(":constraints" - set_results_name(nested_expr(), "constraints"))
        + Suppress(")")
    )

    metric = set_results_name(
        (Keyword("minimize") | Keyword("maximize")), "optimization"
    ) + set_results_name((name | nested_expr()), "metric")

    problem = (
        Suppress("(")
        + "define"
        + Suppress("(")
        + "problem"
        + set_results_name(name, "name")
        + Suppress(")")
        + Suppress("(")
        + ":domain"
        + name
        + Suppress(")")
        + Optional(require_def)
        + Optional(Suppress("(") + ":objects" + objects + Suppress(")"))
        + Optional(set_results_name(htn_def, "htn"))
        + Suppress("(")
        + ":init"
        + set_results_name(ZeroOrMore(nested_expr()), "init")
        + Suppress(")")
        + Optional(
            Suppress("(")
            + ":goal"
            + set_results_name(nested_expr(), "goal")
            + Suppress(")")
        )
        + Optional(
            Suppress("(")
            + ":constraints"
            + set_results_name(OneOrMore(nested_expr()), "constraints")
            + Suppress(")")
        )
        + Optional(Suppress("(") + ":metric" + metric + Suppress(")"))
        + Suppress(")")
    )

    domain.ignore(";" + rest_of_line)
    problem.ignore(";" + rest_of_line)

    self._domain = domain
    self._problem = problem
    self._parameters = parameters

setattr(PDDLGrammar, '__init__', __narrative_grammar_ext_init__)