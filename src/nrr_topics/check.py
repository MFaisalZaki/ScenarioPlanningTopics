"""
The reference answer for a small instance: every scenario the judge passes,
found by trying every applicable sequence of actions within the budget.
Exponential in the budget, so for development instances and tests only.
"""

from typing import Iterable, List, Set, Tuple

from polyscene.criteria import CRITERIA, Criteria, Reading, violations
from unified_planning.model import Problem
from unified_planning.shortcuts import SequentialSimulator

Telling = Tuple[str, ...]


def judged_scenarios(
    problem: Problem, criteria: Criteria, only: Iterable[str] = CRITERIA
) -> Set[Telling]:
    """The scenarios of `problem`, as tuples of grounded action names."""
    reading = Reading(problem, criteria)
    physics = reading.physics
    simulator = SequentialSimulator(physics)
    actions = list(physics.actions)
    only = tuple(only)
    found: Set[Telling] = set()

    def walk(state, told: List) -> None:
        if told and not violations(reading, criteria, told, only):
            found.add(tuple(a.name for a in told))
        if len(told) == criteria.budget:
            return
        for action in actions:
            instance = action()
            if simulator.is_applicable(state, instance):
                walk(simulator.apply(state, instance), told + [action])

    walk(simulator.get_initial_state(), [])
    return found
