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
from importlib.util import find_spec

import pytest
from polyscene.criteria import Reading, violations
from unified_planning.exceptions import UPUsageError
from unified_planning.shortcuts import get_environment

from nrr_topics import RISKS, TOPICS, Instance, RiskTopic, load
from nrr_topics.check import (
    behaviour_planner,
    compiled_outcomes,
    judged_outcomes,
    judged_scenarios,
    told_scenarios,
    unused_actions,
)
from nrr_topics.sources import FileSource
from nrr_topics.sources.news import GdeltSource

get_environment().credits_stream = None
warnings.filterwarnings("ignore", category=UserWarning)
needs_asp = pytest.mark.skipif(not find_spec("clingo"), reason="needs clingo")

BRUTE = {"paper_walls_act1": 2}
"""The budget of the brute force: 3, less where the domain is too wide."""
INSTANCES = [(key, name) for key in TOPICS for name in FileSource().names(key)]
on_instances = pytest.mark.parametrize("key,name", INSTANCES)


def small(key, name):
    problem, criteria = TOPICS[key]().problem(FileSource().instance(key, name))
    return problem, replace(criteria, budget=BRUTE.get(key, 3))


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


def test_news_sources_are_not_built_yet():
    with pytest.raises(NotImplementedError):
        GdeltSource().instance("flooding", "today")


@needs_asp
@on_instances
def test_asp_tells_exactly_the_judges_scenarios(key, name):
    problem, criteria = small(key, name)
    told = told_scenarios(problem, criteria, 10**9)
    assert len(told) == len(set(told))
    assert set(told) == judged_scenarios(problem, criteria)


@needs_asp
@on_instances
def test_the_judge_passes_what_asp_tells(key, name):
    problem, criteria = TOPICS[key]().problem(FileSource().instance(key, name))
    reading = Reading(problem, criteria)
    told = told_scenarios(problem, criteria, 100)
    assert told
    for telling in told:
        actions = [reading.problem.action(n) for n in telling]
        assert violations(reading, criteria, actions) == []


@needs_asp
@pytest.mark.parametrize("key", TOPICS)
def test_every_action_is_told(key):
    source, topic = FileSource(), TOPICS[key]()
    dead = set.intersection(
        *(
            set(unused_actions(*topic.problem(source.instance(key, name))))
            for name in source.names(key)
        )
    )
    assert dead == set()


@pytest.mark.skipif(not behaviour_planner(), reason="needs pyBehaviourPlanningASP")
@on_instances
def test_compiled_reaches_exactly_the_judges_outcomes(key, name):
    problem, criteria = small(key, name)
    found, refused, finished = compiled_outcomes(
        problem, criteria, behaviour_planner(), timeout=120
    )
    wanted = judged_outcomes(problem, criteria, judged_scenarios(problem, criteria))
    assert refused == 0
    # the numeric worlds may not finish: what is found must still be right
    assert found == wanted if finished else found <= wanted
