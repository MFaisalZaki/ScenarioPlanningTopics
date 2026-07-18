"""Outcome-pricing units: the grounder's transition counting, the
generator's fact compilation, and the encoding's outcome-over-telling
optimum — synthetic snapshots and records, no network."""

import os

from unified_planning.io import PDDLReader

from gdelt_grounding import GdeltGrounder
from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
DOMAIN = os.path.join(HERE, 'cameo-v8', 'domain.pddl')
PROBLEM = os.path.join(HERE, 'cameo-v7', 'problem.pddl')


def toy_task(record=None, transitions=None):
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    if record:
        task.event_record = record
    if transitions:
        task.transition_record = transitions
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def test_count_transitions_pools_dyads():
    s0 = ({('a', 'b'): 'neutral', ('a', 'c'): 'tense'},
          {'talks': {('a', 'c')}, 'partners': set()})
    s1 = ({('a', 'b'): 'tense', ('a', 'c'): 'tense'},
          {'talks': set(), 'partners': {('a', 'b')}})
    s2 = ({('a', 'b'): 'tense', ('a', 'c'): 'neutral'},
          {'talks': set(), 'partners': {('a', 'b')}})
    c = GdeltGrounder.count_transitions([s0, s1, s2])
    assert c['ladder']['neutral']['tense'] == 1     # a-b, week 1
    assert c['ladder']['tense']['tense'] == 2       # a-c wk 1, a-b wk 2
    assert c['ladder']['tense']['neutral'] == 1     # a-c, week 2
    assert c['ties']['talks'] == {'kept': 0, 'lost': 1, 'gained': 0, 'none': 3}
    assert c['ties']['partners'] == {'kept': 1, 'lost': 0, 'gained': 1, 'none': 2}


def test_transition_cost_facts_encode_the_record():
    """The compiled weights are -100*log10 of the smoothed transition
    probabilities: ladder rows over four targets, tie states over two."""
    task = toy_task(transitions={
        'ladder': {'neutral': {'neutral': 96, 'tense': 0,
                               'hostile': 0, 'in-conflict': 0}},
        'ties': {'talks': {'kept': 1, 'lost': 1, 'gained': 0, 'none': 8}},
    })
    facts = CAMEOScenarioGenerator.from_task(task, horizon=1)._transition_cost_facts(task)
    assert 'transitionCost("neutral", "neutral", 1).' in facts    # 97/100
    assert 'transitionCost("neutral", "tense", 200).' in facts    # 1/100
    assert 'transitionCost("tense", "tense", 60).' in facts       # unseen row: 1/4
    assert 'tieChangeCost("talks", "kept", 30).' in facts         # 2/4
    assert 'tieChangeCost("talks", "gained", 100).' in facts      # 1/10
    assert 'tieChangeCost("talks", "none", 5).' in facts          # 9/10


def persistence(n=9999):
    """A transition record in which every state overwhelmingly persists."""
    return {'ladder': {l: {l: n} for l in
                       ('neutral', 'tense', 'hostile', 'in-conflict')},
            'ties': {'talks': {'none': n},
                     'partners': {'kept': n, 'none': n}}}


def test_outcome_pricing_prefers_the_probable_persistence():
    """Persistence-heavy transitions: however cheap the record makes
    borvia's demand at the beat level, the demanded shift is a wildly
    improbable weekly OUTCOME — the optimum is a story that nets no
    relation change, and the telling is tiebroken underneath."""
    task = toy_task(record={('BORVIA', 'ALDEN', '10'): 30},
                    transitions=persistence())
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert [e for e, _ in events(outcome)] == ['recover']
    assert outcome.surprise == 0            # the weekly outcome: nothing moves
    assert outcome.telling_surprise == 130  # the telling, one level down
    assert outcome.changes == []


def test_outcome_pricing_follows_the_transition_data():
    """Neutral dyads that overwhelmingly escalate: the optimum shifts
    every REACHABLE dyad to tense (alden-cedra has no path within the
    window and pays the improbable-persistence price), and only then
    minimizes the telling."""
    transitions = persistence()
    transitions['ladder']['neutral'] = {'tense': 9999}
    task = toy_task(record={('BORVIA', 'ALDEN', '10'): 30},
                    transitions=transitions)
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert sorted(e for e, _ in events(outcome)) == ['demand', 'demand']
    assert outcome.changes == [('shift', 'alden', 'borvia', 'neutral', 'tense'),
                               ('shift', 'borvia', 'cedra', 'neutral', 'tense')]
    assert outcome.surprise == 400          # alden-cedra: stuck at neutral
    assert outcome.telling_surprise == 21 + 130   # demand b->a, demand b->c