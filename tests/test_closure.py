"""Closing the loops (cameo-v13): bystanders answer wars, beaten
sides surrender, wartime talks fail, the state can win an uprising,
repression and aid get explicit relief, and reform buys sanctions
relief — exact optima on purpose-built micro-worlds. No network."""

import os

from unified_planning.io import PDDLReader

from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
with open(os.path.join(HERE, 'cameo-v13', 'domain.pddl')) as f:
    DOMAIN_TEXT = f.read()

PAIR = """(define (problem closure-toy) (:domain cameo-toy)
  (:objects alden borvia - country alden-pop borvia-pop - group)
  (:init (population-of alden-pop alden) (population-of borvia-pop borvia)
    {init}
    (= (economy alden) {alden_econ}) (= (economy borvia) 5))
  (:goal (and )))"""

TRIO = """(define (problem closure-trio) (:domain cameo-toy)
  (:objects alden borvia caldia - country
            alden-pop borvia-pop caldia-pop - group)
  (:init (population-of alden-pop alden) (population-of borvia-pop borvia)
    (population-of caldia-pop caldia)
    {init}
    (= (economy alden) 5) (= (economy borvia) 5) (= (economy caldia) 5))
  (:goal (and )))"""


def make_task(problem, init, record, alden_econ=5):
    text = problem.format(init=init, alden_econ=alden_econ)
    task = PDDLReader().parse_problem_string(DOMAIN_TEXT, text)
    task.event_record = record
    task.report_changes = True
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def test_a_bystander_condemns_the_war():
    """Borvia's war on Caldia draws a response from a country that is
    neither its ally nor its victim: Alden, on neutral terms, turns
    against the aggressor — the opening of the coalition story v12
    reserved for treaty allies."""
    task = make_task(TRIO, """
        (in-conflict borvia caldia) (in-conflict caldia borvia)
        (neutral alden borvia) (neutral borvia alden)
        (neutral alden caldia) (neutral caldia alden)""",
                     {('ALDEN', 'BORVIA', '11'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [
        ('condemn-aggression', ('alden', 'borvia', 'caldia'))]
    assert outcome.surprise == 9        # share (80+1)/(80+20)
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'neutral', 'tense')]


def test_an_empty_war_chest_surrenders():
    """Alden is at war, broke, with no mediator and a quiet public —
    v12's eternal war. Capitulation is unilateral: the war steps down
    and the beaten side's front stands down with it."""
    task = make_task(PAIR, """
        (in-conflict alden borvia) (in-conflict borvia alden)
        (mobilized alden borvia)""",
                     {('ALDEN', 'BORVIA', '08'): 80}, alden_econ=0)
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('surrender', ('alden', 'borvia'))]
    assert outcome.surprise == 9
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'in-conflict', 'hostile'),
        ('lost', 'mobilized', 'alden', 'borvia')]
    assert 'capitulates' in outcome.narrate()


def test_wartime_talks_collapse():
    """Mediated channels during open war could never fail in v12 —
    once open, ceasefire stayed on the table forever. A belligerent
    now walks out."""
    task = make_task(PAIR, """
        (in-conflict alden borvia) (in-conflict borvia alden)
        (talks alden borvia) (talks borvia alden)""",
                     {('ALDEN', 'BORVIA', '12'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('reject-mediation', ('alden', 'borvia'))]
    assert outcome.surprise == 9
    assert outcome.changes == [('lost', 'talks', 'alden', 'borvia')]


def test_the_state_crushes_the_uprising():
    """v12's uprising had exactly one exit: collapse. The state now
    wins one — the rising is put down, the street back under standing
    repression, and the grievance survives."""
    task = make_task(PAIR, """
        (neutral alden borvia) (neutral borvia alden)
        (discontent borvia-pop borvia) (repressed borvia-pop borvia)
        (uprising borvia-pop borvia)""",
                     {('BORVIA', 'BORVIA', '17'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('crush-uprising', ('borvia', 'borvia-pop'))]
    assert outcome.surprise == 9
    assert outcome.changes == [('dom-lost', 'uprising', 'borvia')]
    assert 'crushes the uprising' in outcome.narrate()


def test_amnesty_lifts_the_repression():
    """Standing repression over a quiet street gets its explicit
    relief event — v12's (repressed ...) cleared only when the
    government fell."""
    task = make_task(PAIR, """
        (neutral alden borvia) (neutral borvia alden)
        (repressed borvia-pop borvia)""",
                     {('BORVIA', 'BORVIA', '08'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('ease-repression', ('borvia', 'borvia-pop'))]
    assert outcome.surprise == 9
    assert outcome.changes == [('dom-lost', 'repressed', 'borvia')]


def test_the_patron_cuts_the_tap():
    """The aid tie was permanent in v12. Once the dyad sours, the
    patron can shut it off — the coercion rung below sanctions."""
    task = make_task(PAIR, """
        (tense alden borvia) (tense borvia alden)
        (aid alden borvia)""",
                     {('ALDEN', 'BORVIA', '16'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('cut-aid', ('alden', 'borvia'))]
    assert outcome.surprise == 9
    assert outcome.changes == [('lost', 'aid', 'alden', 'borvia')]


def test_reform_buys_relief():
    """(reformed ?g) gets its first reader: under standing hostility
    plain lift-sanctions is gated out, but a reformed target buys the
    imposer's relief — the sanctions-strangle arc's payoff event."""
    task = make_task(PAIR, """
        (hostile alden borvia) (hostile borvia alden)
        (sanctions alden borvia) (reformed borvia)""",
                     {('ALDEN', 'BORVIA', '08'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('reward-reform', ('alden', 'borvia'))]
    assert outcome.surprise == 9
    assert outcome.changes == [('lost', 'sanctions', 'alden', 'borvia')]


def test_reform_then_amnesty():
    """The two-beat domestic resolution: the government concedes to
    the street, then lifts the standing repression — the full net
    movement shows in the domestic report."""
    task = make_task(PAIR, """
        (neutral alden borvia) (neutral borvia alden)
        (discontent borvia-pop borvia) (protesting borvia-pop borvia)
        (repressed borvia-pop borvia)""",
                     {('BORVIA', 'BORVIA', '08'): 80})
    task.quiet_cost = 200   # else the story rests after the concession
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert events(outcome) == [
        ('concede', ('borvia', 'borvia-pop')),
        ('ease-repression', ('borvia', 'borvia-pop'))]
    assert outcome.surprise == 2 * 9
    assert outcome.changes == [
        ('dom-gained', 'reformed', 'borvia'),
        ('dom-lost', 'discontent', 'borvia'),
        ('dom-lost', 'protesting', 'borvia'),
        ('dom-lost', 'repressed', 'borvia')]
