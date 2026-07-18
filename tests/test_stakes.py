"""Stakes and consequences (cameo-v14): wars gain something to win
(occupation, withdrawal), reforms gain a way back (backsliding),
relief calms the street, sanctions block new economic ties, and war
severs alliances — exact optima on purpose-built micro-worlds. No
network."""

import os

from unified_planning.io import PDDLReader

from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
with open(os.path.join(HERE, 'cameo-v14', 'domain.pddl')) as f:
    DOMAIN_TEXT = f.read()

PAIR = """(define (problem stakes-toy) (:domain cameo-toy)
  (:objects alden borvia - country alden-pop borvia-pop - group)
  (:init (population-of alden-pop alden) (population-of borvia-pop borvia)
    {init}
    (= (economy alden) {alden_econ}) (= (economy borvia) {borvia_econ}))
  (:goal (and )))"""


def make_task(init, record, alden_econ=5, borvia_econ=5):
    text = PAIR.format(init=init, alden_econ=alden_econ,
                       borvia_econ=borvia_econ)
    task = PDDLReader().parse_problem_string(DOMAIN_TEXT, text)
    task.event_record = record
    task.report_changes = True
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def names(scenario):
    return [e[0] for e in events(scenario)]


def test_sanctions_block_trade_ties():
    """The record loves a forge-ties beat on this pair — and without a
    regime in the way it wins at cost 9. With standing sanctions the
    tie is blocked, and the solver has to settle for a 130 beat: v13's
    "trade ties across a sanctions regime" story is gone."""
    record = {('ALDEN', 'BORVIA', '06'): 80}
    free = make_task("""
        (neutral alden borvia) (neutral borvia alden)""", record)
    outcome = CAMEOScenarioGenerator.from_task(free, horizon=1).outcome(budget=20)
    assert names(outcome) == ['forge-ties'] and outcome.surprise == 9
    assert outcome.changes == [('gained', 'partners', 'alden', 'borvia')]

    sanctioned = make_task("""
        (neutral alden borvia) (neutral borvia alden)
        (sanctions alden borvia)""", record)
    outcome = CAMEOScenarioGenerator.from_task(sanctioned, horizon=1).outcome(budget=20)
    assert 'forge-ties' not in names(outcome)
    assert 'provide-aid' not in names(outcome)
    assert outcome.surprise == 130      # the best legal beat (recover)


def test_sanctions_block_aid():
    """Same guard on the patronage opener: aid flows on the clean
    dyad, not across a standing regime."""
    record = {('ALDEN', 'BORVIA', '07'): 80}
    free = make_task("""
        (neutral alden borvia) (neutral borvia alden)""", record)
    outcome = CAMEOScenarioGenerator.from_task(free, horizon=1).outcome(budget=20)
    assert events(outcome) == [('provide-aid', ('alden', 'borvia'))]
    assert outcome.surprise == 9

    sanctioned = make_task("""
        (neutral alden borvia) (neutral borvia alden)
        (sanctions borvia alden)""", record)   # either direction blocks
    outcome = CAMEOScenarioGenerator.from_task(sanctioned, horizon=1).outcome(budget=20)
    assert 'provide-aid' not in names(outcome)
    assert outcome.surprise == 130


def test_war_severs_the_alliance():
    """Allied but hostile — and the strike that opens the war ends the
    treaty in the same beat: no more "allied and at war"."""
    task = make_task("""
        (hostile alden borvia) (hostile borvia alden)
        (allied alden borvia) (allied borvia alden)
        (major-power alden) (mobilized alden borvia)""",
                     {('ALDEN', 'BORVIA', '19'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('strike', ('alden', 'borvia', 'borvia-pop'))]
    assert outcome.surprise == 9
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'hostile', 'in-conflict'),
        ('dom-gained', 'discontent', 'borvia'),
        ('lost', 'allied', 'alden', 'borvia')]


def test_collapse_invites_occupation():
    """The defender is broke and the attacker's army is already on the
    border: the war produces its stake. (The attacker is too drained
    for another offensive — occupation needs no fresh war chest.)"""
    task = make_task("""
        (in-conflict alden borvia) (in-conflict borvia alden)
        (mobilized alden borvia)
        (adjacent alden borvia) (adjacent borvia alden)""",
                     {('ALDEN', 'BORVIA', '19'): 80},
                     alden_econ=1, borvia_econ=0)
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('occupy', ('alden', 'borvia', 'borvia-pop'))]
    assert outcome.surprise == 9
    assert outcome.changes == [
        ('dom-gained', 'discontent', 'borvia'),
        ('gained', 'occupies', 'alden', 'borvia')]
    assert 'under occupation' in outcome.narrate()


def test_withdrawal_returns_the_land():
    """After the ceasefire the occupier gives the ground back — the
    material concession, and its own landmark in the report."""
    task = make_task("""
        (hostile alden borvia) (hostile borvia alden)
        (occupies alden borvia)
        (adjacent alden borvia) (adjacent borvia alden)""",
                     {('ALDEN', 'BORVIA', '08'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('withdraw', ('alden', 'borvia'))]
    assert outcome.surprise == 9
    assert outcome.changes == [('lost', 'occupies', 'alden', 'borvia')]
    text = outcome.narrate()
    assert 'Alden occupies Borvia' in text          # the opening state
    assert 'withdraws its forces from' in text      # the beat


def test_reforms_can_be_rolled_back():
    """(reformed ?g) stops being eternal: the rollback re-sows the
    grievance, and the report line that was unreachable in v13 —
    "reforms are rolled back" — finally prints."""
    task = make_task("""
        (neutral alden borvia) (neutral borvia alden)
        (reformed borvia)""",
                     {('BORVIA', 'BORVIA', '17'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [('backslide', ('borvia', 'borvia-pop'))]
    assert outcome.surprise == 9
    assert outcome.changes == [
        ('dom-gained', 'discontent', 'borvia'),
        ('dom-lost', 'reformed', 'borvia')]
    assert 'rolled back' in outcome.narrate()


def test_relief_calms_the_street():
    """Lifting the package clears the discontent it sowed — the
    grievance no longer outlives its cause."""
    task = make_task("""
        (tense alden borvia) (tense borvia alden)
        (sanctions alden borvia) (discontent borvia-pop borvia)""",
                     {('ALDEN', 'BORVIA', '08'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert events(outcome) == [
        ('lift-sanctions', ('alden', 'borvia', 'borvia-pop'))]
    assert outcome.surprise == 9
    assert outcome.changes == [
        ('dom-lost', 'discontent', 'borvia'),
        ('lost', 'sanctions', 'alden', 'borvia')]


def test_the_reform_relief_scam():
    """The three-beat arc backsliding makes tellable: concede to the
    street, collect the sanctions relief, renege. The net report shows
    how little the week really changed — the reforms and the public
    mood end where they started; only the protests' end and the
    imposer's lifted sanctions survive as marks."""
    task = make_task("""
        (hostile alden borvia) (hostile borvia alden)
        (sanctions alden borvia)
        (discontent borvia-pop borvia) (protesting borvia-pop borvia)""",
                     {('BORVIA', 'BORVIA', '08'): 80,
                      ('ALDEN', 'BORVIA', '08'): 80,
                      ('BORVIA', 'BORVIA', '17'): 80})
    task.quiet_cost = 200   # else the story rests mid-scam
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=30)
    assert events(outcome) == [
        ('concede', ('borvia', 'borvia-pop')),
        ('reward-reform', ('alden', 'borvia', 'borvia-pop')),
        ('backslide', ('borvia', 'borvia-pop'))]
    # concede and backslide against borvia's split domestic record
    # ((80+1)/(160+20) -> 35 each), the relief against the pair's
    # ((80+1)/(80+20) -> 9)
    assert outcome.surprise == 35 + 9 + 35
    assert outcome.changes == [
        ('dom-lost', 'protesting', 'borvia'),
        ('lost', 'sanctions', 'alden', 'borvia')]
