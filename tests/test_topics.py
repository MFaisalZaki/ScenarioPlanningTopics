"""
Every topic, on its development instance: it builds, it fits its criteria,
and the backends agree with the judge.

    the asp backend tells exactly the scenarios the judge passes, found
    by brute force over every applicable sequence within the budget;
    the compiled backend gives one scenario the validator accepts.
"""

import unittest
import warnings
from importlib.util import find_spec

from polyscene.criteria import Reading
from unified_planning.engines import PlanGenerationResultStatus as Status
from unified_planning.engines import ValidationResultStatus
from unified_planning.exceptions import UPUsageError
from unified_planning.shortcuts import (
    AnytimePlanner,
    OneshotPlanner,
    PlanValidator,
    get_environment,
)

from nrr_topics import TOPICS, Instance, load
from nrr_topics.check import judged_scenarios
from nrr_topics.sources import FileSource
from nrr_topics.sources.news import GdeltSource

get_environment().credits_stream = None
warnings.filterwarnings("ignore", category=UserWarning)
needs_asp = unittest.skipUnless(find_spec("clingo"), "needs clingo")
needs_fd = unittest.skipUnless(find_spec("up_fast_downward"), "needs up-fast-downward")
SOLVED = (Status.SOLVED_SATISFICING, Status.SOLVED_OPTIMALLY)


def names(reading, plan):
    return tuple(reading.grounded(a).name for a in plan.actions)


class TestTopics(unittest.TestCase):
    def test_every_topic_has_a_development_instance(self):
        source = FileSource()
        for key, topic in TOPICS.items():
            with self.subTest(key):
                self.assertIn("dev", source.names(key))
                self.assertTrue(topic.nrr and topic.title)
                problem, criteria = load(key)
                Reading(problem, criteria)  # the criteria fit the problem
                self.assertTrue(
                    set(criteria.happenings) <= {a.name for a in problem.actions}
                )

    def test_an_instance_must_fit_the_domain(self):
        dev = FileSource().instance("power_outage", "dev")
        wrong = Instance.from_dict({**dev.__dict__, "init": ["(grid_up nowhere)"]})
        with self.assertRaises(UPUsageError):
            TOPICS["power_outage"]().problem(wrong)
        with self.assertRaises(UPUsageError):
            TOPICS["flooding"]().problem(dev)

    def test_news_sources_are_not_built_yet(self):
        with self.assertRaises(NotImplementedError):
            GdeltSource().instance("flooding", "today")


@needs_asp
class TestAspBackend(unittest.TestCase):
    def test_tells_exactly_the_judges_scenarios(self):
        for key in TOPICS:
            with self.subTest(key):
                problem, criteria = load(key)
                reading = Reading(problem, criteria)
                params = {"backend": "asp", "criteria": criteria}
                with AnytimePlanner(name="polyscene", params=params) as planner:
                    told = [
                        names(reading, r.plan) for r in planner.get_solutions(problem)
                    ]
                self.assertEqual(len(told), len(set(told)))
                self.assertEqual(set(told), judged_scenarios(problem, criteria))


@needs_fd
class TestCompiledBackend(unittest.TestCase):
    def test_gives_a_valid_scenario(self):
        for key in TOPICS:
            with self.subTest(key):
                problem, criteria = load(key)
                params = {"backend": "compiled", "criteria": criteria}
                with OneshotPlanner(name="polyscene", params=params) as planner:
                    result = planner.solve(problem)
                self.assertIn(result.status, SOLVED)
                with PlanValidator(
                    name="polyscene-validator", params={"criteria": criteria}
                ) as validator:
                    status = validator.validate(problem, result.plan).status
                self.assertEqual(status, ValidationResultStatus.VALID)


if __name__ == "__main__":
    unittest.main()
