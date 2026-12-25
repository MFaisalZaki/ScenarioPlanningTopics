"""
Every topic, on every instance: it builds, it fits its criteria, and the
backends agree with the judge.

    within a small budget, the asp backend tells exactly the scenarios the
    judge passes, found by brute force over every applicable sequence; and
    the compiled backend, solved by pyBehaviourPlanningASP, reaches exactly
    their outcomes;
    within the instance's own budget, the scenarios the asp backend tells
    pass the judge, and every action of the domain is told in some scenario
    of some instance.

One test per topic and check, so they can be run apart: `pytest -k flooding`.
"""

import warnings
from dataclasses import replace
from functools import lru_cache
from importlib.util import find_spec
from itertools import permutations

import pytest
from polyscene.criteria import Reading, violations
from unified_planning.exceptions import UPUsageError
from unified_planning.shortcuts import (
    Always,
    Not,
    SequentialSimulator,
    get_environment,
)

from nrr_topics import RISKS, TOPICS, Instance, RiskTopic, load
from nrr_topics.check import (
    BROKEN_FOR_GOOD,
    Judge,
    behaviour_planner,
    brute_budget,
    compiled_outcomes,
    judged_outcomes,
    judged_scenarios,
    told_scenarios,
    unused_actions,
)
from nrr_topics.geopolitics.cameo import DOCTRINE
from nrr_topics.sources import FileSource
from nrr_topics.sources.news import GdeltSource

get_environment().credits_stream = None
warnings.filterwarnings("ignore", category=UserWarning)
needs_asp = pytest.mark.skipif(not find_spec("clingo"), reason="needs clingo")

INSTANCES = [(key, name) for key in TOPICS for name in FileSource().names(key)]
on_instances = pytest.mark.parametrize("key,name", INSTANCES)


def small(key, name):
    problem, criteria = TOPICS[key]().problem(FileSource().instance(key, name))
    return problem, replace(criteria, budget=brute_budget(key, name))


@lru_cache(maxsize=None)
def judged(key, name):
    """The judge's scenarios of an instance within the small budget."""
    return judged_scenarios(*small(key, name))


@pytest.mark.parametrize("key", TOPICS)
def test_every_topic_has_a_development_instance(key):
    assert "dev" in FileSource().names(key)
    assert TOPICS[key].title


def test_a_risk_names_its_number_in_the_register():
    assert all(issubclass(t, RiskTopic) and t.nrr for t in RISKS)


@on_instances
def test_the_criteria_fit_the_problem(key, name):
    problem, criteria = TOPICS[key]().problem(FileSource().instance(key, name))
    Reading(problem, criteria)
    assert set(criteria.happenings) <= {a.name for a in problem.actions}


def test_an_instance_must_fit_the_domain():
    dev = FileSource().instance("power_outage", "dev")
    wrong = Instance.from_dict({**dev.__dict__, "init": ["(grid_up nowhere)"]})
    with pytest.raises(UPUsageError):
        TOPICS["power_outage"]().problem(wrong)
    with pytest.raises(UPUsageError):
        TOPICS["flooding"]().problem(dev)


def test_numeric_opening_facts():
    problem, _ = load("paper_walls_act1")
    breath = problem.fluent("breath")(problem.object("marta"))
    unnoticed = problem.fluent("attention")(problem.object("berta"))
    assert problem.initial_value(breath).constant_value() == 3
    assert problem.initial_value(unnoticed).constant_value() == 0


def test_a_country_of_cameo_opens_on_one_rung_with_every_other():
    rungs = ("neutral", "tense", "hostile", "in-conflict")
    both_ways = (*rungs, "partners", "talks", "allied")
    for name in FileSource().names("cameo"):
        instance = FileSource().instance("cameo", name)
        problem, _ = TOPICS["cameo"]().problem(instance)
        countries = [problem.object(c) for c in instance.objects["country"]]
        for a, b in permutations(countries, 2):
            held = {
                (f, x, y)
                for f in both_ways
                for x, y in ((a, b), (b, a))
                if problem.initial_value(problem.fluent(f)(x, y)).is_true()
            }
            assert sum(f in rungs for f, x, _ in held if x == a) == 1, (name, a, b)
            assert {(f, y, x) for f, x, y in held} == held, (name, a, b)


def test_cameos_constants_have_a_value():
    problem, _ = load("cameo")
    constants = {f.name: f() for f in problem.fluents if f.arity == 0}
    assert set(constants) == set(DOCTRINE)
    for name, value in DOCTRINE.items():
        assert problem.initial_value(constants[name]).constant_value() == value


def test_the_brute_force_judges_as_polyscene_does():
    """`check` prunes its walk and judges on a cut-down problem: neither may
    change what polyscene's own judge says of every sequence."""
    problem, criteria = small("water_supply", "tap_water_outbreak")
    # no topic has a state invariant, which `consistent` judges: give it one
    dry = problem.fluent("site_dry")(problem.object("school"))
    problem.add_trajectory_constraint(Always(Not(dry)))
    reading = Reading(problem, criteria)
    actions = list(reading.physics.actions)
    simulator = SequentialSimulator(reading.physics)
    said = {}

    def walk(state, told):
        for action in actions:
            telling = (*told, action)
            applicable = simulator.is_applicable(state, action())
            if applicable or not told:  # an opening that cannot happen, too
                names = tuple(a.name for a in telling)
                said[names] = violations(reading, criteria, telling)
            if applicable and len(telling) < criteria.budget:
                walk(simulator.apply(state, action()), telling)

    walk(simulator.get_initial_state(), ())
    passed = {names for names, broken in said.items() if not broken}
    assert passed
    assert judged_scenarios(problem, criteria) == passed
    # one telling for each set of criteria broken, those the walk prunes by too
    kinds = {frozenset(c for c, _ in broken): n for n, broken in said.items()}
    assert BROKEN_FOR_GOOD <= frozenset.union(*kinds)
    judge = Judge(problem, criteria)
    for names in kinds.values():
        assert judge.violations(names) == said[names]


def test_news_sources_are_not_built_yet():
    with pytest.raises(NotImplementedError):
        GdeltSource().instance("flooding", "today")


@needs_asp
@on_instances
def test_asp_tells_exactly_the_judges_scenarios(key, name):
    problem, criteria = small(key, name)
    told = told_scenarios(problem, criteria, 10**9)
    assert len(told) == len(set(told))
    assert set(told) == judged(key, name)


@needs_asp
@on_instances
def test_the_judge_passes_what_asp_tells(key, name):
    problem, criteria = TOPICS[key]().problem(FileSource().instance(key, name))
    judge = Judge(problem, criteria)
    told = told_scenarios(problem, criteria, 100)
    assert told
    for telling in told:
        assert judge.violations(telling) == []


@needs_asp
@pytest.mark.parametrize("key", TOPICS)
def test_every_action_is_told(key):
    source, topic = FileSource(), TOPICS[key]()
    instances = [source.instance(key, name) for name in source.names(key)]
    # the smallest first, each asked only for what none before it tells
    instances.sort(key=lambda instance: len(instance.init))
    dead = {action.name for action in topic.domain().actions}
    for instance in instances:
        dead = set(unused_actions(*topic.problem(instance), among=dead))
        if not dead:
            break
    assert dead == set()


@pytest.mark.skipif(not behaviour_planner(), reason="needs pyBehaviourPlanningASP")
@on_instances
def test_compiled_reaches_exactly_the_judges_outcomes(key, name):
    problem, criteria = small(key, name)
    found, refused, finished = compiled_outcomes(
        problem, criteria, behaviour_planner(), timeout=120
    )
    wanted = judged_outcomes(problem, criteria, judged(key, name))
    assert refused == 0
    # the numeric worlds may not finish: what is found must still be right
    assert found == wanted if finished else found <= wanted
