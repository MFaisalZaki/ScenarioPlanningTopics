"""Domestic depth (cameo-v12): the street ends wars and topples
governments — exact optima on purpose-built micro-worlds, with the
new per-country domestic report. No network."""

import os

from unified_planning.io import PDDLReader

from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
with open(os.path.join(HERE, 'cameo-v12', 'domain.pddl')) as f:
    DOMAIN_TEXT = f.read()

PROBLEM = """(define (problem domestic-toy) (:domain cameo-toy)
  (:objects alden borvia - country alden-pop borvia-pop - group)
  (:init (population-of alden-pop alden) (population-of borvia-pop borvia)
    {init}
    (= (economy alden) 5) (= (economy borvia) 5))
  (:goal (and )))"""


def make_task(init, record):
    task = PDDLReader().parse_problem_string(DOMAIN_TEXT,
                                             PROBLEM.format(init=init))
    task.event_record = record
    task.report_changes = True
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def test_the_street_ends_the_war():
    """Alden is at war and its public is in the streets — with no
    channels open, ceasefire is unavailable, but capitulation to the
    street is unilateral: the government yields, and the war steps
    down without a single diplomatic beat."""
    task = make_task("""
        (in-conflict alden borvia) (in-conflict borvia alden)
        (discontent alden-pop alden) (protesting alden-pop alden)""",
                     {('ALDEN', 'BORVIA', '08'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [
        ('yield-to-pressure', ('alden', 'borvia', 'alden-pop'))]
    assert outcome.surprise == 9        # share (80+1)/(80+20)
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'in-conflict', 'hostile')]


def test_the_uprising_topples_the_government():
    """Protest under standing repression boils over and the government
    falls: two beats, and the domestic report shows the whole net
    movement — reforms enacted, discontent, protests and repression
    all cleared."""
    task = make_task("""
        (neutral alden borvia) (neutral borvia alden)
        (discontent borvia-pop borvia) (protesting borvia-pop borvia)
        (repressed borvia-pop borvia)""",
                     {('BORVIA', 'BORVIA', '14'): 200})
    task.quiet_cost = 200   # else the uprising cliffhanger (1 beat) rests
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert events(outcome) == [
        ('rise-up', ('borvia-pop', 'borvia')),
        ('government-falls', ('borvia', 'borvia-pop'))]
    # each beat against borvia's unrest record: (200+1)/(200+20) -> 4
    assert outcome.surprise == 2 * 4
    assert outcome.changes == [
        ('dom-gained', 'reformed', 'borvia'),
        ('dom-lost', 'discontent', 'borvia'),
        ('dom-lost', 'protesting', 'borvia'),
        ('dom-lost', 'repressed', 'borvia')]
    assert 'the government of Borvia falls' in outcome.narrate().lower() \
        or 'government of borvia falls' in outcome.narrate().lower()