"""The v9 incident tier: skirmish, expel-diplomats, arm-ally — each
exercised end to end on the toy problem against the live (v9) domain.
The root-11 noise entries in each record price the uniform-prior
escape hatches (a lone forge-ties or recover at 130) out of the
optimum so the incident chain is what the solver wants. No network."""

import os

from unified_planning.io import PDDLReader

from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
DOMAIN = os.path.join(HERE, 'cameo-v9', 'domain.pddl')
PROBLEM = os.path.join(HERE, 'cameo-v7', 'problem.pddl')

# escape-hatch pricing: solo beats (recover, protest) and the cedra
# pairs read against these totals instead of the 130 uniform prior
NOISE = {('ALDEN', 'ALDEN', '11'): 200, ('BORVIA', 'BORVIA', '11'): 200,
         ('CEDRA', 'CEDRA', '11'): 200, ('CEDRA', 'BORVIA', '11'): 200,
         ('CEDRA', 'ALDEN', '11'): 200}


def toy_task(record):
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    task.event_record = record
    task.report_changes = True
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def test_skirmish_is_war_texture_without_war():
    """A record heavy with borvia-alden demands, threats and root-19
    clashes: the story escalates to hostile and CLASHES — and the
    ladder report shows it stopped short of open war."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 50,
                     ('BORVIA', 'ALDEN', '13'): 50,
                     ('BORVIA', 'ALDEN', '19'): 50, **NOISE})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    evs = events(outcome)
    assert evs[:2] == [('demand', ('borvia', 'alden')),
                       ('threaten', ('borvia', 'alden'))]
    # the clash is mutual: either orientation prices the same
    assert evs[2][0] == 'skirmish' and set(evs[2][1]) == {'borvia', 'alden'}
    # each beat: share (50+1)/(150+20) -> cost 52
    assert outcome.surprise == 3 * 52
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'neutral', 'hostile')]


def test_expulsion_cuts_channels_without_escalating():
    """The expulsion erases the talks the consult opened WITHOUT
    moving the ladder — and because no beat may erase every mark its
    predecessor left, the story must weave another front (the second
    demand) between opening the channels and slamming them: net, the
    week reads as two shifts to tense and no surviving channels."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 60,
                     ('BORVIA', 'ALDEN', '04'): 60,
                     ('BORVIA', 'ALDEN', '16'): 60,
                     ('BORVIA', 'CEDRA', '10'): 60, **NOISE})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=4).outcome(budget=20)
    evs = events(outcome)
    assert evs[0] == ('demand', ('borvia', 'alden'))
    # the consult is mutual: either orientation prices the same
    assert evs[1][0] == 'consult' and set(evs[1][1]) == {'borvia', 'alden'}
    assert evs[2] == ('demand', ('borvia', 'cedra'))
    assert evs[3] == ('expel-diplomats', ('borvia', 'alden'))
    # borvia-alden beats: (60+1)/(180+20) -> 52; the interposed
    # demand on cedra: (60+1)/(60+20) -> 12
    assert outcome.surprise == 52 + 52 + 12 + 52
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'neutral', 'tense'),
        ('shift', 'borvia', 'cedra', 'neutral', 'tense')]


def test_arm_ally_buys_deterrence_from_outside():
    """Borvia turns on cedra; the record shows alden's aid flowing to
    its ally — the patron arms cedra (mobilized, alden pays) instead
    of cedra paying mobilize's own gate."""
    task = toy_task({('BORVIA', 'CEDRA', '10'): 50,
                     ('BORVIA', 'CEDRA', '13'): 50,
                     ('ALDEN', 'CEDRA', '07'): 50,
                     ('BORVIA', 'ALDEN', '11'): 200, **NOISE})
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert events(outcome) == [('demand', ('borvia', 'cedra')),
                               ('threaten', ('borvia', 'cedra')),
                               ('arm-ally', ('alden', 'cedra', 'borvia'))]
    # demand/threaten: (50+1)/(100+20) -> 37; arm-ally: (50+1)/(50+20) -> 14
    assert outcome.surprise == 37 + 37 + 14
    assert outcome.changes == [
        ('shift', 'borvia', 'cedra', 'neutral', 'hostile')]