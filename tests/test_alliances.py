"""Dynamic alliances (cameo-v11): balancing, bandwagoning and
renunciation, each pinned to an exact optimum on a purpose-built
micro-world (the stock toy problem starts too pre-aligned to
realign). No network."""

import os

from unified_planning.io import PDDLReader

from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
with open(os.path.join(HERE, 'cameo-v11', 'domain.pddl')) as f:
    DOMAIN_TEXT = f.read()

PROBLEM = """(define (problem alliance-toy) (:domain cameo-toy)
  (:objects alden borvia cedra - country)
  (:init {init}
    (= (economy alden) {ea}) (= (economy borvia) {eb})
    (= (economy cedra) {ec}))
  (:goal (and )))"""


def make_task(init, record, ea=5, eb=5, ec=5):
    task = PDDLReader().parse_problem_string(
        DOMAIN_TEXT, PROBLEM.format(init=init, ea=ea, eb=eb, ec=ec))
    task.event_record = record
    task.report_changes = True
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def test_balancing_forms_an_alliance_against_the_shared_threat():
    """Alden and cedra are both hostile with borvia and on neutral
    terms with each other — the record's agreement signal makes the
    treaty the story, and the report shows the alliance formed."""
    task = make_task("""
        (hostile alden borvia) (hostile borvia alden)
        (hostile cedra borvia) (hostile borvia cedra)
        (neutral alden cedra)  (neutral cedra alden)""",
                     {('ALDEN', 'CEDRA', '05'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    evs = events(outcome)
    assert len(evs) == 1
    base, params = evs[0]
    assert base == 'form-alliance'
    assert set(params[:2]) == {'alden', 'cedra'}   # the treaty is mutual
    assert params[2] == 'borvia'                   # ...the threat is not
    assert outcome.surprise == 9        # share (80+1)/(80+20)
    assert outcome.changes == [('gained', 'allied', 'alden', 'cedra')]


def test_bandwagoning_defects_to_the_stronger_patron():
    """Cedra is allied with a weakened alden but trades with a far
    stronger borvia: the defection swaps the alliance in one beat,
    and the report shows both the break and the new bond."""
    task = make_task("""
        (neutral alden borvia) (neutral borvia alden)
        (neutral alden cedra)  (neutral cedra alden)
        (neutral borvia cedra) (neutral cedra borvia)
        (allied alden cedra)   (allied cedra alden)
        (partners cedra borvia) (partners borvia cedra)""",
                     {('CEDRA', 'ALDEN', '16'): 80},
                     ea=4, eb=9, ec=3)
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert events(outcome) == [('defect-to', ('cedra', 'alden', 'borvia'))]
    assert outcome.surprise == 9        # share (80+1)/(80+20)
    assert outcome.changes == [('gained', 'allied', 'borvia', 'cedra'),
                               ('lost', 'allied', 'alden', 'cedra')]


def test_renunciation_ends_an_alliance_under_strain():
    """An alliance does not survive a live dispute: once alden and
    cedra are tense, the record's reduce-relations signal makes the
    formal renunciation the story."""
    task = make_task("""
        (neutral alden borvia) (neutral borvia alden)
        (tense alden cedra)    (tense cedra alden)
        (neutral borvia cedra) (neutral cedra borvia)
        (allied alden cedra)   (allied cedra alden)""",
                     {('ALDEN', 'CEDRA', '16'): 80})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert events(outcome) == [('renounce-alliance', ('alden', 'cedra'))]
    assert outcome.surprise == 9        # share (80+1)/(80+20)
    assert outcome.changes == [('lost', 'allied', 'alden', 'cedra')]