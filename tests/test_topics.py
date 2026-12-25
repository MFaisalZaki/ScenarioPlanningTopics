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
    both_ways = (*rungs, "partners", "talks", "allied", "truce", "detente")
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


@lru_cache(maxsize=None)
def cameo_judge(name, add=(), drop=()):
    """A judge of the cameo instance `name`, with some opening facts changed."""
    instance = FileSource().instance("cameo", name)
    assert set(drop) <= set(instance.init)
    init = [fact for fact in instance.init if fact not in drop] + list(add)
    return Judge(*TOPICS["cameo"]().problem(replace(instance, init=init)))


def physics_break(name, *steps, add=(), drop=()):
    """Where a telling of the cameo instance `name` cannot happen; None if it can."""
    broken = dict(cameo_judge(name, tuple(add), tuple(drop)).violations(steps, ()))
    return broken.get("physics")


def test_what_cameo_no_longer_tells():
    war, truce = "occupied_border", "uneasy_truce"
    ceasefire = "ceasefire_borel_aterra"
    assert physics_break(war, ceasefire) is None
    # who has just settled makes no demands
    assert physics_break(war, ceasefire, "press-demands_aterra_borel") == 2
    # a truce is reopened only by an army massed again
    reopened = "break-truce_aterra_borel_borel-pop"
    assert physics_break(truce, reopened) == 1
    assert physics_break(truce, "mobilize_aterra_borel", reopened) is None
    # the occupied country's army commits no atrocity abroad
    assert physics_break(war, "atrocity_borel_aterra_aterra-pop") == 1
    # nobody rebuilds in wartime, nor twice
    assert physics_break(war, "recover_borel") == 1
    assert physics_break(war, ceasefire, "recover_borel", "recover_borel") == 3


@pytest.mark.parametrize("pair", ["aterra borel", "borel aterra"])
@pytest.mark.parametrize("hold", ["proxies", "energy-cut", "blockades", "detained"])
def test_no_pair_of_cameo_settles_while_one_coerces_the_other(hold, pair):
    held = [f"({hold} {pair})"]
    assert physics_break("winter_gas", "negotiate_aterra_borel", add=held) == 1
    port = ["(blockades aterra borel)"]
    treaty = "sign-peace-treaty_borel_aterra"
    assert physics_break("uneasy_truce", treaty, drop=port) is None
    assert physics_break("uneasy_truce", treaty, add=held, drop=port) == 1
    if hold != "blockades":
        step = "deescalate_borel_aterra"
        assert physics_break("uneasy_truce", step, add=held) == 1


@pytest.mark.parametrize("step", ["negotiate", "concede-demand", "sign-peace-treaty"])
def test_a_truce_of_cameo_ends_in_a_treaty(step):
    calmed = ["ease-blockade_aterra_borel_borel-pop", "deescalate_borel_aterra"]
    broken = physics_break(
        "uneasy_truce", *calmed, f"{step}_borel_aterra", add=["(demanded aterra borel)"]
    )
    assert broken == (None if step == "sign-peace-treaty" else 3)


def test_an_ally_in_cameo_does_not_join_a_war_through_its_own_truce():
    entry, massed = "join-war_cyra_aterra_borel_aterra-pop", "(mobilized cyra aterra)"
    truce = ["(truce cyra aterra)", "(truce aterra cyra)"]
    assert physics_break("allied_war", entry, add=[massed]) is None
    assert physics_break("allied_war", entry, add=[massed, *truce]) == 1


def test_a_broken_accord_of_cameo_brings_sanctions_back():
    accord = [
        "impose-sanctions_israel_iran_iran-pop",
        "step-up-enrichment_iran_israel",
        "admit-inspectors_iran",
        "sign-nuclear-accord_united-states_iran_iran-pop",
    ]
    again, back = accord[1], "targeted-sanctions_united-states_iran_iran-pop"
    assert physics_break("three_capitals", *accord, back) == 5
    assert physics_break("three_capitals", *accord, again, back) is None


def test_a_swap_of_prisoners_in_cameo_settles_nothing_else():
    swap = "swap-prisoners_iran_united-states"
    sanctions = "impose-sanctions_united-states_iran_iran-pop"
    held = ["(detained iran united-states)"]
    free = ["(sanctions united-states iran)"]
    assert physics_break("three_capitals", swap, sanctions, add=held, drop=free) is None


def test_cameo_drafts_no_resolution_without_a_council():
    for drop in ((), ("(council security-council)",)):
        physics = cameo_judge("uneasy_truce", drop=drop).reading.physics
        drafts = [a for a in physics.actions if a.name.startswith("table-resolution")]
        assert bool(drafts) == (not drop)


def test_cameo_eases_no_repression_under_martial_law():
    told = ["crackdown_borel_borel-pop", "ease-repression_borel_borel-pop"]
    assert physics_break("restive_street", *told) is None
    assert physics_break("restive_street", *told, add=["(martial-law borel)"]) == 2


def test_convoys_in_cameo_pass_a_blockade_only_through_a_corridor():
    relief = "deliver-relief_relief-corps_borel-pop_borel"
    corridor = "allow-relief_aterra_borel_borel-pop"
    escort = "escort-shipping_cyra_aterra_borel"
    assert physics_break("uneasy_truce", relief) == 1
    assert physics_break("uneasy_truce", corridor, relief) is None
    assert physics_break("uneasy_truce", escort, relief) is None
    rebuilding = "fund-reconstruction_cyra_borel_borel-pop"
    assert physics_break("uneasy_truce", rebuilding) == 1
    assert physics_break("uneasy_truce", escort, rebuilding) is None


def test_an_army_of_cameo_that_has_left_commits_no_atrocity():
    risen = "resist-occupation_borel-pop_aterra_borel"
    left = "withdraw-relief_aterra_borel_borel-pop"
    atrocity = "atrocity_aterra_borel_borel-pop"
    assert physics_break("occupied_border", risen, atrocity) is None
    assert physics_break("occupied_border", risen, left, atrocity) == 3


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
