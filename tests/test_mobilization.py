"""Directed mobilization (cameo-v10): forces are massed per front —
a country can open several, stand each down separately, and the
postures show up in the relation report. Toy problem, no network."""

import os

from unified_planning.io import PDDLReader

from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
DOMAIN = os.path.join(HERE, 'cameo-v10', 'domain.pddl')
PROBLEM = os.path.join(HERE, 'cameo-v7', 'problem.pddl')


def toy_task(record):
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    task.event_record = record
    task.report_changes = True
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def test_a_country_can_mobilize_on_two_fronts():
    """The unary model could never say this: borvia turns on BOTH
    neighbors and masses forces against each — two mobilize beats,
    one per front, each reported as its own directed posture."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 50,
                     ('BORVIA', 'ALDEN', '13'): 50,
                     ('BORVIA', 'CEDRA', '10'): 50,
                     ('BORVIA', 'CEDRA', '13'): 50,
                     ('BORVIA', 'BORVIA', '15'): 100,
                     # solo-beat noise: a lone recover may not undercut
                     ('ALDEN', 'ALDEN', '11'): 200,
                     ('CEDRA', 'CEDRA', '11'): 200})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=6).outcome(budget=30)
    evs = events(outcome)
    assert sorted(e for e, _ in evs) == ['demand', 'demand', 'mobilize',
                                         'mobilize', 'threaten', 'threaten']
    assert ('mobilize', ('borvia', 'alden')) in evs
    assert ('mobilize', ('borvia', 'cedra')) in evs
    # demand/threaten (50+1)/(100+20) -> 37 each; mobilize, scored
    # domestic, (100+1)/(100+20) -> 7 per front
    assert outcome.surprise == 4 * 37 + 2 * 7
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'neutral', 'hostile'),
        ('shift', 'borvia', 'cedra', 'neutral', 'hostile'),
        ('gained', 'mobilized', 'borvia', 'alden'),
        ('gained', 'mobilized', 'borvia', 'cedra')]


def test_a_front_stands_down_separately_and_nets_out():
    """Mobilize, clash, stand down: the front is opened and closed
    inside one story (the no-immediate-reversal rule forces the
    skirmish between them), and the report nets it out — the week
    leaves only the hostility standing."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 50,
                     ('BORVIA', 'ALDEN', '13'): 50,
                     ('BORVIA', 'ALDEN', '19'): 50,
                     # clashes are reported from both sides — which is
                     # what makes the mutual skirmish (39) cheaper than
                     # a directed attack (52) on the same pair
                     ('ALDEN', 'BORVIA', '19'): 30,
                     ('BORVIA', 'BORVIA', '15'): 60,
                     ('BORVIA', 'BORVIA', '08'): 60})
    task.quiet_cost = 200
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=5).outcome(budget=30)
    evs = events(outcome)
    assert [e for e, _ in evs] == ['demand', 'threaten', 'mobilize',
                                   'skirmish', 'demobilize']
    assert evs[2] == ('mobilize', ('borvia', 'alden'))
    assert set(evs[3][1][:2]) == {'borvia', 'alden'}   # the clash is mutual
    assert evs[4] == ('demobilize', ('borvia', 'alden'))
    # demand/threaten (50+1)/(150+20) -> 52; the skirmish, both
    # directions pooled, (80+1)/(180+20) -> 39; mobilize and
    # demobilize, scored domestic, (60+1)/(120+20) -> 36
    assert outcome.surprise == 2 * 52 + 39 + 2 * 36
    # the skirmish's discontent surfaces in the domestic report — but
    # only when the (mutual, either-orientation) clash targets alden:
    # borvia's population starts the toy discontent already, so a
    # borvia-targeted clash nets no domestic change
    expected_dom = ([('dom-gained', 'discontent', 'alden')]
                    if evs[3][1][1] == 'alden' else [])
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'neutral', 'hostile')] + expected_dom
    assert 'stands down the forces' in outcome.narrate()


def test_a_clash_radicalizes_the_public():
    """The skirmish sows discontent in the target's population, so an
    incident is no longer narratively terminal: the record's protest
    signal makes the clash's cheapest continuation the public's own
    answer — clash, then protests across the border."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 50,
                     ('BORVIA', 'ALDEN', '13'): 50,
                     ('BORVIA', 'ALDEN', '19'): 50,
                     ('ALDEN', 'ALDEN', '14'): 60})
    task.quiet_cost = 200
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=4).outcome(budget=30)
    assert events(outcome) == [
        ('demand', ('borvia', 'alden')),
        ('threaten', ('borvia', 'alden')),
        ('skirmish', ('borvia', 'alden', 'alden-pop')),
        ('protest', ('alden-pop', 'alden'))]
    # demand/threaten/skirmish (50+1)/(150+20) -> 52; the protests,
    # against alden's own record, (60+1)/(60+20) -> 12
    assert outcome.surprise == 3 * 52 + 12
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'neutral', 'hostile'),
        ('dom-gained', 'discontent', 'alden'),
        ('dom-gained', 'protesting', 'alden')]