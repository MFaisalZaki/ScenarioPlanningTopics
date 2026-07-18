"""Rational-actor pricing (utility.lp): analyst-provided utilities
price initiator self-harm and report who won the week — exact optima
on the toy problem and a micro-world. No network."""

import os

from unified_planning.io import PDDLReader

from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
DOMAIN = os.path.join(HERE, 'cameo-v12', 'domain.pddl')
PROBLEM = os.path.join(HERE, 'cameo-v7', 'problem.pddl')

# demand borvia->alden is the news-cheapest beat (4); the cedra-borvia
# détente is close behind (7)
RECORD = {('BORVIA', 'ALDEN', '10'): 200,
          ('CEDRA', 'BORVIA', '06'): 100}


def toy_task(utilities=None, scale=1):
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    task.event_record = RECORD
    if utilities:
        task.utility_record = utilities
        task.utility_scale = scale
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def test_irrationality_flips_the_story():
    """The news record loves borvia's demand (4 vs the détente's 7) —
    but a utility that hates tension makes the demand cost its own
    initiator dearly, and the rational détente wins instead."""
    outcome = CAMEOScenarioGenerator.from_task(toy_task(), horizon=1).outcome(budget=20)
    assert events(outcome) == [('demand', ('borvia', 'alden'))]
    assert outcome.surprise == 4

    task = toy_task(utilities={'default': {'tense_dyad': -200}})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    base, params = events(outcome)[0]
    assert base == 'forge-ties' and set(params) == {'cedra', 'borvia'}
    assert outcome.surprise == 7            # no tension created: no penalty
    assert outcome.utilities == []          # ...and nobody's ledger moved


def test_mild_irrationality_prices_but_keeps_the_story():
    """A small tension aversion (2) makes the demand cost 4 + 2 — still
    cheaper than the détente — and the ledger reports both parties of
    the new tense dyad ending the week worse off."""
    task = toy_task(utilities={'default': {'tense_dyad': -2}})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('demand', ('borvia', 'alden'))]
    assert outcome.surprise == 4 + 2
    assert outcome.utilities == [('alden', -2), ('borvia', -2)]
    narrated = outcome.narrate()
    assert 'Winners and losers:' in narrated
    assert 'Borvia: -2' in narrated


MICRO = """(define (problem utility-toy) (:domain cameo-toy)
  (:objects alden borvia - country alden-pop borvia-pop - group)
  (:init (population-of alden-pop alden) (population-of borvia-pop borvia)
    (hostile alden borvia) (hostile borvia alden)
    (= (economy alden) 8) (= (economy borvia) 5))
  (:goal (and )))"""


def micro_task(utilities):
    with open(DOMAIN) as f:
        task = PDDLReader().parse_problem_string(f.read(), MICRO)
    task.event_record = {('ALDEN', 'BORVIA', '17'): 80}
    task.utility_record = utilities
    task.utility_scale = 1
    return task


def test_rival_pain_makes_coercion_rational():
    """Sanctions cost the imposer a point of economy — pure self-harm
    under an economy-only utility (penalty 10). Give alden the realist
    rival_economy term and the same package pays part of its own way:
    the rival's loss counts for the imposer (penalty 5). The ledger
    shows the asymmetry: the target hurts more than the imposer."""
    task = micro_task({'default': {'economy': 10}})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [
        ('impose-sanctions', ('alden', 'borvia', 'borvia-pop'))]
    assert outcome.surprise == 9 + 10       # share (80+1)/(80+20), plus self-harm

    task = micro_task({'default': {'economy': 10},
                       'alden': {'economy': 10, 'rival_economy': -5}})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [
        ('impose-sanctions', ('alden', 'borvia', 'borvia-pop'))]
    assert outcome.surprise == 9 + 5        # the rival's pain offsets half
    assert outcome.utilities == [('alden', -5), ('borvia', -10)]