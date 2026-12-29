"""
Every topic, on every instance and on changes of them: it builds, it fits its
criteria, and the backends agree with the judge.

    within a small budget, the asp backend tells exactly the scenarios the
    judge passes, found by brute force over every applicable sequence; and
    the compiled backend, solved by pyBehaviourPlanningASP, reaches exactly
    their outcomes;
    within the instance's own budget, the scenarios the asp backend tells
    pass the judge, and every action of the domain is told in some scenario
    of some instance.

Each instance is tried as it ships, and then with a few of its facts and stakes
turned round (`strategies.changes`). One test per topic and check, so they can be
run apart: `pytest -k flooding`.
"""

import json
from dataclasses import asdict, replace
from fractions import Fraction
from functools import lru_cache
from importlib.util import find_spec

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st
from polyscene.criteria import CRITERIA, Reading, violations
from unified_planning.exceptions import UPUsageError
from unified_planning.model.fluent import get_all_fluent_exp
from unified_planning.shortcuts import Always, Not, SequentialSimulator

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
from nrr_topics.sources.news import GdeltSource, GoogleNewsSource
from strategies import AS_SHIPPED, changes, instances

needs_asp = pytest.mark.skipif(not find_spec("clingo"), reason="needs clingo")

INSTANCES = [(key, name) for key in TOPICS for name in FileSource().names(key)]
on_instances = pytest.mark.parametrize("key,name", INSTANCES)
#: those that are quick enough to solve again and again
on_small_instances = pytest.mark.parametrize(
    "key,name", [(key, name) for key, name in INSTANCES if key != "cameo"]
)
any_topic = st.sampled_from(sorted(TOPICS))
any_instance = any_topic.flatmap(instances)


def small(key, name):
    problem, criteria = TOPICS[key]().problem(FileSource().instance(key, name))
    return problem, replace(criteria, budget=brute_budget(key, name))


def changed(key, name, change, budget=None):
    """The problem and criteria of an instance with a change made to it."""
    instance = change.of(FileSource().instance(key, name))
    if budget:
        instance = replace(instance, budget=budget)
    return TOPICS[key]().problem(instance)


@lru_cache(maxsize=None)
def judged(key, name):
    """The judge's scenarios of an instance within the small budget."""
    return judged_scenarios(*small(key, name))


# --- topics and instances ----------------------------------------------------


@pytest.mark.parametrize("key", TOPICS)
def test_every_topic_has_a_development_instance(key):
    assert "dev" in FileSource().names(key)
    assert TOPICS[key].title


def test_a_risk_names_its_number_in_the_register():
    assert all(issubclass(t, RiskTopic) and t.nrr for t in RISKS)


@on_instances
@settings(max_examples=3)
@example(AS_SHIPPED)
@given(changes())
def test_the_criteria_fit_the_problem(key, name, change):
    problem, criteria = changed(key, name, change)
    Reading(problem, criteria)
    assert set(criteria.happenings) <= {a.name for a in problem.actions}


numbers = st.integers(-99, 99) | st.decimals(-99, 99, places=2)


@settings(max_examples=40)
@given(any_instance, changes(), st.data())
def test_a_problem_opens_on_the_facts_of_its_instance_and_no_others(
    instance, change, data
):
    instance = change.of(instance)
    opening = {
        fact.strip("()"): True for fact in instance.init if not fact.startswith("(=")
    }
    problem, _ = TOPICS[instance.topic]().problem(instance)
    counts = [
        f"{f.name} {' '.join(str(a) for a in e.args)}".strip()
        for f in problem.fluents
        if not f.type.is_bool_type() and f.arity
        for e in get_all_fluent_exp(problem, f)
    ]
    init = [f"({fact})" for fact in opening]
    if counts:
        chosen = data.draw(st.dictionaries(st.sampled_from(counts), numbers))
        init += [f"(= ({fluent}) {value})" for fluent, value in chosen.items()]
        opening |= chosen
    problem, _ = TOPICS[instance.topic]().problem(replace(instance, init=init))
    for f in problem.fluents:
        for e in get_all_fluent_exp(problem, f):
            name = " ".join([f.name, *(str(a) for a in e.args)])
            value = problem.initial_value(e).constant_value()
            if instance.topic == "cameo" and not f.arity:
                assert value == DOCTRINE[name]
            else:
                # what the instance leaves out is false, or zero
                wanted = opening.get(name, 0)
                assert value == (wanted if wanted is True else Fraction(str(wanted)))


MISFITS = {
    "a fluent it has not": lambda i: {"init": [*i.init, "(no_such_fluent)"]},
    "a number it has not": lambda i: {"init": [*i.init, "(= (no_such_number) 3)"]},
    "a type it has not": lambda i: {"objects": {**i.objects, "no_such_type": ["x"]}},
    "another topic": lambda i: {"topic": next(k for k in TOPICS if k != i.topic)},
    "no topic": lambda i: {"topic": "no_such_topic"},
}


@settings(max_examples=50)
@given(any_instance, st.sampled_from(sorted(MISFITS)))
def test_an_instance_must_fit_the_domain(instance, misfit):
    wrong = replace(instance, **MISFITS[misfit](instance))
    with pytest.raises(UPUsageError):
        TOPICS[instance.topic]().problem(wrong)


@settings(max_examples=40)
@given(any_instance, st.data())
def test_a_fact_must_be_about_objects_of_the_instance(instance, data):
    fact = data.draw(st.sampled_from(instance.init))
    others = [f for f in instance.init if f != fact]
    name = fact.strip("(= )").split()[0].strip("()")
    wrong = replace(instance, init=[*others, f"({name} nobody_here)"])
    with pytest.raises(UPUsageError):
        TOPICS[instance.topic]().problem(wrong)


@given(any_instance, st.text(min_size=1))
def test_an_instance_has_no_field_unknown_to_it(instance, field):
    raw = asdict(instance)
    assert Instance.from_dict(raw) == instance
    if field not in raw:
        with pytest.raises(UPUsageError):
            Instance.from_dict({**raw, field: []})


@settings(max_examples=15)
@given(any_topic, st.data())
def test_a_source_of_files_gives_back_what_was_written(tmp_path_factory, key, data):
    root = tmp_path_factory.mktemp("instances")
    source = FileSource(str(root))
    assert source.names(key) == []
    names = st.text("abcxyz_019", min_size=1, max_size=8)
    drawn = st.builds(lambda i, change: change.of(i), instances(key), changes())
    written = data.draw(st.dictionaries(names, drawn, min_size=1, max_size=3))
    (root / key).mkdir()
    for name, instance in written.items():
        path = root / key / f"{name}.json"
        path.write_text(json.dumps(asdict(instance)))
    (root / key / "notes.txt").write_text("not an instance")
    assert source.names(key) == sorted(written)
    for name, instance in written.items():
        assert source.instance(key, name) == instance
        _, criteria = load(key, str(root / key / f"{name}.json"))
        assert criteria == TOPICS[key]().problem(instance)[1]


@given(st.sampled_from((GdeltSource, GoogleNewsSource)), any_topic, st.text())
def test_news_sources_are_not_built_yet(source, key, name):
    with pytest.raises(NotImplementedError):
        source().names(key)
    with pytest.raises(NotImplementedError):
        source().instance(key, name)


# --- the judge ---------------------------------------------------------------


@settings(max_examples=25)
@example(AS_SHIPPED, 3)
@given(changes(), st.just(2))
def test_the_brute_force_judges_as_polyscene_does(change, budget):
    """`check` prunes its walk and judges on a cut-down problem: neither may
    change what polyscene's own judge says of every sequence."""
    problem, criteria = changed("water_supply", "tap_water_outbreak", change, budget)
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
    assert judged_scenarios(problem, criteria) == passed
    # one telling for each set of criteria broken
    kinds = {frozenset(c for c, _ in broken): n for n, broken in said.items()}
    if (change, budget) == (AS_SHIPPED, 3):  # some pass, some it prunes by
        assert passed
        assert BROKEN_FOR_GOOD <= frozenset.union(*kinds)
    judge = Judge(problem, criteria)
    for names in kinds.values():
        assert judge.violations(names) == said[names]


# --- the backends ------------------------------------------------------------


@needs_asp
@on_instances
def test_asp_tells_exactly_the_judges_scenarios(key, name):
    problem, criteria = small(key, name)
    told = told_scenarios(problem, criteria, 10**9)
    assert len(told) == len(set(told))
    assert set(told) == judged(key, name)


@needs_asp
@on_small_instances
@settings(max_examples=5)
@given(changes())
def test_asp_tells_exactly_the_judges_scenarios_of_a_change(key, name, change):
    problem, criteria = changed(key, name, change, budget=2)
    told = told_scenarios(problem, criteria, 10**9)
    assert len(told) == len(set(told))
    # asp also refuses an action that changes nothing: the shipped facts leave
    # none that can happen, but others may
    assert set(told) == judged_scenarios(problem, criteria, (*CRITERIA, "effective"))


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
@on_small_instances
@settings(max_examples=3)
@given(changes())
def test_the_judge_passes_what_asp_tells_of_a_change(key, name, change):
    problem, criteria = changed(key, name, change)
    judge = Judge(problem, criteria)
    for telling in told_scenarios(problem, criteria, 20):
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
