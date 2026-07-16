"""Anchor tests for the bare-minimal pipeline: one grounded task in,
the single most plausible sound story out. Runs on the static toy
problem (alden/borvia/cedra) — no network, fast."""

import os

import pytest
from unified_planning.io import PDDLReader

from asp_scenario_generator import ASPScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
DOMAIN = os.path.join(HERE, 'cameo-v8', 'domain.pddl')
PROBLEM = os.path.join(HERE, 'cameo-v7', 'problem.pddl')


def toy_task(record=None):
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    if record:
        task.event_record = record
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def test_event_cost_facts_encode_the_record():
    """The compiled weights are -100*log10 of the smoothed observed
    shares — the objective the solver sums per beat."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 30,
                     ('BORVIA', 'ALDEN', '19'): 70})
    facts = ASPScenarioGenerator(task, horizon=1)._event_cost_facts(task)
    # demand borvia->alden: share (30+1)/(100+20) -> -100*log10 = 59
    assert 'eventCost("demand", constant("borvia"), constant("alden"), 59).' in facts
    # attack borvia->alden: share (70+1)/(100+20) -> 23
    assert 'eventCost("attack", constant("borvia"), constant("alden"), 23).' in facts
    # unobserved pair falls back to the uniform prior: 1/20 -> 130
    assert 'eventCost("demand", constant("alden"), constant("cedra"), 130).' in facts
    # solo events are keyed on the actor twice
    assert 'eventCost("recover", constant("cedra"), constant("cedra"), 130).' in facts


# resting points a story may end on early — mirror of outcome.lp
LANDMARKS = {'ceasefire', 'negotiate', 'deescalate', 'concede', 'crackdown',
             'demobilize', 'lift-sanctions', 'recover', 'forge-ties',
             'attack', 'strike', 'join-war',
             'impose-sanctions', 'sanction-dependent', 'sanction-supplier'}


def test_outcome_is_a_sound_story():
    """The outcome is one connected plot within the window; if it ends
    early it ends on a landmark; no identical boolean-only beat
    repeats."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 30})
    outcome = ASPScenarioGenerator(task, horizon=4).outcome(budget=20)
    evs = events(outcome)
    assert 1 <= len(evs) <= 4
    if len(evs) < 4:
        assert evs[-1][0] in LANDMARKS, f'non-landmark early ending: {evs}'
    cast = set(evs[0][1])
    for base, params in evs[1:]:
        assert cast & set(params), f'unconnected event {base} in {evs}'
        cast |= set(params)
    for (b1, p1), (b2, p2) in zip(evs, evs[1:]):
        assert (b1, set(p1)) != (b2, set(p2)) or b1 in (
            'recover', 'offensive', 'provide-aid'), f'repeated beat: {evs}'


def test_outcome_settles_early_when_the_data_favors_it():
    """With the record dominated by cedra-borvia cooperation, the most
    plausible story is a single forge-ties beat and then quiet — a
    shorter story multiplies fewer probabilities."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80})
    outcome = ASPScenarioGenerator(task, horizon=3).outcome(budget=20)
    assert events(outcome) in ([('forge-ties', ('cedra', 'borvia'))],
                               [('forge-ties', ('borvia', 'cedra'))])
    # share (80+1)/(80+20) -> cost 9 -> probability 10^-0.09
    assert outcome.surprise == 9


def test_outcome_follows_the_data():
    """With a record dominated by borvia's demands and threats against
    alden, the optimal two-beat story is exactly that escalation —
    the objective is the probability, end to end."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 30,
                     ('BORVIA', 'ALDEN', '13'): 20})
    outcome = ASPScenarioGenerator(task, horizon=2).outcome(budget=20)
    assert events(outcome) == [('demand', ('borvia', 'alden')),
                               ('threaten', ('borvia', 'alden'))]
    # the solver's cost decodes to the story's likelihood:
    # demand 31/70 (cost 35) * threaten 21/70 (cost 52) -> 10^(-87/100)
    assert outcome.surprise == 87
    assert abs(outcome.probability() - 10 ** -0.87) < 1e-9


def test_focal_forces_the_story_onto_the_focal_country():
    """The globally cheapest story (forge-ties cedra/borvia, surprise 9)
    changes nothing about alden — with alden focal it is off the table
    and the cheapest qualifying story partners alden up instead."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80})
    task.focal = 'alden'
    outcome = ASPScenarioGenerator(task, horizon=3).outcome(budget=20)
    assert events(outcome) in ([('forge-ties', ('alden', 'borvia'))],
                               [('forge-ties', ('borvia', 'alden'))])
    assert outcome.surprise == 130          # uniform prior, one beat
    assert outcome.changes == [('gained', 'partners', 'alden', 'borvia')]


def test_focal_report_names_the_ladder_shift():
    """The focal story's report is where the relations stand at the
    end: demand + threaten walks alden/borvia neutral -> hostile."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 30,
                     ('BORVIA', 'ALDEN', '13'): 20})
    task.focal = 'borvia'
    outcome = ASPScenarioGenerator(task, horizon=2).outcome(budget=20)
    assert events(outcome) == [('demand', ('borvia', 'alden')),
                               ('threaten', ('borvia', 'alden'))]
    assert outcome.changes == [('shift', 'alden', 'borvia', 'neutral', 'hostile')]
    assert 'What changed:' in outcome.narrate()


def test_focal_changes_are_net_of_reversals():
    """demand -> consult -> negotiate walks the ladder up and back home;
    the reported change is the channel that opened, not the round trip."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 50,
                     ('BORVIA', 'ALDEN', '04'): 40,
                     ('BORVIA', 'ALDEN', '05'): 40})
    task.focal = 'alden'
    outcome = ASPScenarioGenerator(task, horizon=5).outcome(budget=20)
    assert outcome.surprise == 159          # 47 + 56 + 56
    assert outcome.changes == [('gained', 'talks', 'alden', 'borvia')]


def test_maximize_shifts_widens_the_story():
    """Breadth outranks probability: plain focal settles for the cheap
    forge-ties (one tie, no ladder movement), but with the objective on
    the story must shift borvia's ladder with BOTH neighbors — two
    demands, however much likelier the détente was."""
    record = {('BORVIA', 'CEDRA', '06'): 80}

    task = toy_task(record)
    task.focal = 'borvia'
    outcome = ASPScenarioGenerator(task, horizon=2).outcome(budget=20)
    assert outcome.changes == [('gained', 'partners', 'borvia', 'cedra')]
    assert outcome.surprise == 9

    task = toy_task(record)
    task.focal = 'borvia'
    task.maximize_shifts = True
    outcome = ASPScenarioGenerator(task, horizon=2).outcome(budget=20)
    assert sorted(events(outcome)) == [('demand', ('borvia', 'alden')),
                                       ('demand', ('borvia', 'cedra'))]
    assert outcome.changes == [('shift', 'alden', 'borvia', 'neutral', 'tense'),
                               ('shift', 'borvia', 'cedra', 'neutral', 'tense')]
    # surprise stays the surprise: the breadth level is dropped from the
    # cost vector. demand b->a 1/20 (130) * demand b->c 1/100 (200)
    assert outcome.surprise == 330


def test_without_focal_the_pipeline_is_unchanged():
    """No focal country, no constraint, no report — the solve is the
    same optimum as before focal-shift.lp existed."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80})
    outcome = ASPScenarioGenerator(task, horizon=3).outcome(budget=20)
    assert outcome.surprise == 9            # same optimum as before
    assert outcome.changes == []
    assert 'What changed:' not in outcome.narrate()
