"""
Checks of a topic on an instance.

    judged_scenarios    the reference answer: every scenario the judge passes,
                        by trying every applicable sequence. Exponential in
                        the budget, so for small budgets only.
    unused_actions      the action schemas that no scenario within the budget
                        tells: dead weight in the domain, or an instance that
                        never gives them a reason.
    compiled_outcomes   the outcomes the compiled backend reaches, solved by
                        pyBehaviourPlanningASP: one scenario per outcome.

    python -m nrr_topics.check flooding             # every instance of a topic
    python -m nrr_topics.check flooding dev --brute 3
"""

import argparse
import os
import re
import time
import warnings
from dataclasses import replace
from importlib.util import find_spec, module_from_spec, spec_from_file_location
from pathlib import Path
from typing import Any, Container, FrozenSet, Iterable, List, Sequence, Set, Tuple

from polyscene.criteria import CRITERIA, Criteria, Reading, Violation, violations
from unified_planning.model import Problem
from unified_planning.model.walkers import StateEvaluator
from unified_planning.shortcuts import (
    AnytimePlanner,
    SequentialSimulator,
    get_environment,
)

Telling = Tuple[str, ...]
Outcome = FrozenSet[Tuple[str, str]]
"""The value each driver (a fluent of `conventional`) ends on."""
BROKEN_FOR_GOOD = {"consistent", "connected", "loop_free"}
"""The criteria the judge reads at a position from what comes before it: a
beginning that breaks one is the beginning of no scenario."""
USED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "used.lp")

BRUTE = {
    "paper_walls_act1": 2,
    "cameo/dev": 2,
    "cameo/dev_with_cuba": 2,
    "cameo/cuba_june_2026": 2,
}
"""The budget of the brute force where 3 is too wide, by topic or instance."""


def brute_budget(key: str, name: str) -> int:
    """The budget to try every sequence within, for one instance."""
    return BRUTE.get(f"{key}/{name}", BRUTE.get(key, 3))


class Judge:
    """polyscene's judge of one problem, for many tellings. The judge simulates
    each telling on the grounded problem, and setting that up takes longer the
    more actions the problem has, a second at 400: here it is given a problem
    with only the actions told, which are all it applies."""

    def __init__(self, problem: Problem, criteria: Criteria):
        self.criteria = criteria
        self.reading = Reading(problem, criteria)
        self._physics = self.reading.physics
        self._bare = self._physics.clone()
        self._bare.clear_actions()

    def violations(
        self, names: Iterable[str], only: Iterable[str] = CRITERIA
    ) -> List[Violation]:
        """What the telling of these grounded actions breaks."""
        actions = [self._physics.action(n) for n in names]
        self.reading.physics = self._bare.clone()
        self.reading.physics.add_actions(dict.fromkeys(actions))
        try:
            return violations(self.reading, self.criteria, actions, only)
        finally:
            self.reading.physics = self._physics


def judged_scenarios(
    problem: Problem, criteria: Criteria, only: Iterable[str] = CRITERIA
) -> Set[Telling]:
    """The scenarios of `problem`, as tuples of grounded action names."""
    judge = Judge(problem, criteria)
    physics = judge.reading.physics
    simulator = SequentialSimulator(physics)
    actions = list(physics.actions)
    only = tuple(only)
    found: Set[Telling] = set()
    ending = judge.reading.end_conditions(only)
    holds = StateEvaluator(physics).evaluate

    def walk(state, told: Telling) -> None:
        # a full telling with the wrong ending needs no judging
        if len(told) == criteria.budget:
            if not all(holds(condition, state).is_true() for condition in ending):
                return
        if told:
            broken = {c for c, _ in judge.violations(told, only)}
            if not broken:
                found.add(told)
            if broken & BROKEN_FOR_GOOD:
                return
        if len(told) == criteria.budget:
            return
        for action in actions:
            instance = action()
            if simulator.is_applicable(state, instance):
                walk(simulator.apply(state, instance), (*told, action.name))

    walk(simulator.get_initial_state(), ())
    return found


def told_scenarios(
    problem: Problem, criteria: Criteria, limit: int, timeout: float | None = None
) -> List[Telling]:
    """Up to `limit` scenarios of the asp backend, as grounded action names."""
    reading = Reading(problem, criteria)
    told: List[Telling] = []
    params = {"backend": "asp", "criteria": criteria}
    with AnytimePlanner(name="polyscene", params=params) as planner:
        for result in planner.get_solutions(problem, timeout=timeout):
            if result.plan is None:
                break
            told.append(tuple(reading.grounded(a).name for a in result.plan.actions))
            if len(told) >= limit:
                break
    return told


def unused_actions(
    problem: Problem, criteria: Criteria, among: Container[str] | None = None
) -> List[str]:
    """The action schemas, all or those `among`, that no scenario within the
    budget tells. Exact: the asp backend is asked for one scenario with each
    schema."""
    import clingo
    from polyscene.backends import get_backend
    from polyscene.backends.asp.topic import Topic

    class Used(Topic):
        name, domain, encodings = "used", None, (USED,)

        def ground(self):
            return problem

        def facts(self, task):
            return ""

    engine = get_backend("asp", topic=Used()).engine(problem, criteria, CRITERIA)
    unused = []
    for action in problem.actions:
        if among is not None and action.name not in among:
            continue
        name = clingo.String(action.name.replace("-", "_"))
        wanted = clingo.Function("wanted", [name])
        if engine.ctl.symbolic_atoms[wanted] is None:  # it has no ground action
            unused.append(action.name)
            continue
        engine.ctl.assign_external(wanted, True)
        if not len(engine.outcome(k=1)):
            unused.append(action.name)
        engine.ctl.assign_external(wanted, False)
    return unused


def judged_outcomes(
    problem: Problem, criteria: Criteria, tellings: Iterable[Telling]
) -> Set[Outcome]:
    """The value each driver ends on, for each of the scenarios `tellings`."""
    reading = Reading(problem, criteria)
    simulator = SequentialSimulator(reading.physics)
    found: Set[Outcome] = set()
    for telling in tellings:
        state = simulator.get_initial_state()
        for name in telling:
            state = simulator.apply(state, reading.physics.action(name)())
        found.add(
            frozenset(
                (str(f), str(state.get_value(f))) for f, _ in reading.conventional
            )
        )
    return found


def behaviour_planner() -> Any:
    """polyscene's `examples/outcomes.py`, which solves compiled problems with
    pyBehaviourPlanningASP; None where either is not installed. The examples
    are not in polyscene's package, so this needs polyscene's checkout."""
    import polyscene

    if find_spec("behaviour_planning_asp") is None:
        return None
    root = Path(polyscene.__file__).resolve().parents[2]
    path = root / "examples" / "outcomes.py"
    if not path.is_file():
        return None
    spec = spec_from_file_location("polyscene_outcomes", path)
    assert spec is not None and spec.loader is not None
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compiled_outcomes(
    problem: Problem, criteria: Criteria, planner: Any, timeout: float | None = None
) -> Tuple[Set[Outcome], int, bool]:
    """The outcomes `planner` (see `behaviour_planner`) finds on the compiled
    problem, how many of its scenarios the judge refuses, and whether it found
    them all before the timeout."""
    status, found = planner.outcomes(problem, criteria, timeout=timeout)
    spelled = {
        re.sub(r"\W", "_", str(f)): str(f)
        for f, _ in Reading(problem, criteria).conventional
    }
    refused = sum(bool(violations(problem, criteria, plan)) for _, plan in found)
    outcomes = {
        frozenset((spelled[re.sub(r"\W", "_", d)], v) for d, v in outcome)
        for outcome, _ in found
    }
    return outcomes, refused, status != "timeout"


def report(key: str, name: str, brute: int | None, limit: int) -> Tuple[bool, Set[str]]:
    """Prints the checks of one instance. Returns whether they all pass, and
    the action schemas the instance never tells."""
    from nrr_topics import TOPICS, FileSource

    problem, criteria = TOPICS[key]().problem(FileSource().instance(key, name))
    judge = Judge(problem, criteria)
    print(
        f"{key}/{name}: {len(problem.actions)} schemas, "
        f"{len(judge.reading.problem.actions)} ground actions, budget {criteria.budget}"
    )
    start = time.monotonic()
    told = told_scenarios(problem, criteria, limit, timeout=20)
    more = "+" if len(told) >= limit else ""
    print(f"  asp: {len(told)}{more} scenarios, {time.monotonic() - start:.1f} s")
    refused = sum(bool(judge.violations(telling)) for telling in told)
    print(f"  refused by the judge: {refused}")
    unused = unused_actions(problem, criteria)
    print(f"  never told: {unused}", flush=True)
    brute = brute or brute_budget(key, name)
    small = replace(criteria, budget=min(brute, criteria.budget))
    start = time.monotonic()
    judged = judged_scenarios(problem, small)
    same = judged == set(told_scenarios(problem, small, 10**9))
    print(
        f"  budget {small.budget}: judge finds {len(judged)}, asp "
        f"{'the same' if same else 'DIFFERENT'}, {time.monotonic() - start:.1f} s",
        flush=True,
    )
    passed = bool(told) and not refused and same
    planner = behaviour_planner()
    if planner is None:
        print("  compiled: skipped, pyBehaviourPlanningASP is not installed")
        return passed, set(unused)
    start = time.monotonic()
    outcomes, invalid, finished = compiled_outcomes(problem, small, planner, 40)
    wanted = judged_outcomes(problem, small, judged)
    agree = not invalid and (outcomes == wanted if finished else outcomes <= wanted)
    print(
        f"  budget {small.budget}: compiled finds {len(outcomes)} of {len(wanted)} "
        f"outcomes{'' if finished else ' (timed out)'}, "
        f"{'agrees' if agree else 'DIFFERENT'}, {time.monotonic() - start:.1f} s"
    )
    return passed and agree, set(unused)


def main(args: Sequence[str] | None = None) -> int:
    from nrr_topics import TOPICS, FileSource

    parser = argparse.ArgumentParser(description="Check a topic on its instances.")
    parser.add_argument("topic", choices=sorted(TOPICS))
    parser.add_argument("instances", nargs="*", help="default: all of them")
    parser.add_argument(
        "--brute", type=int, help="brute-force budget (default: 3, or see BRUTE)"
    )
    parser.add_argument("--limit", type=int, default=200, help="scenarios to judge")
    options = parser.parse_args(args)
    get_environment().credits_stream = None
    warnings.filterwarnings("ignore")
    names = options.instances or FileSource().names(options.topic)
    found = [report(options.topic, n, options.brute, options.limit) for n in names]
    dead = set.intersection(*(unused for _, unused in found))
    print(f"actions no instance here tells: {sorted(dead)}")
    return 0 if all(passed for passed, _ in found) and not dead else 1


if __name__ == "__main__":
    raise SystemExit(main())
