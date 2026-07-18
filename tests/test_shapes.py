"""Story-shape tests: each shape carves the admissible stories and the
surprise minimum picks the most plausible telling within it. Static
toy problem, no network."""

import os

from unified_planning.io import PDDLReader

from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
DOMAIN = os.path.join(HERE, 'cameo-v8', 'domain.pddl')
PROBLEM = os.path.join(HERE, 'cameo-v7', 'problem.pddl')


def toy_task(record=None, shapes=None):
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    if record:
        task.event_record = record
    task.shapes = shapes or []
    return task


def events(scenario):
    return [(Scenario._base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in scenario.plan.actions]


def test_escalation_shape_forces_the_ladder_up():
    """The record loves cedra-borvia cooperation (the unconstrained
    optimum, surprise 9), but forging ties moves no ladder — under
    shape('escalation') the cheapest admissible story is a single
    uniform-prior demand."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80}, shapes=['escalation'])
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20)
    assert [e for e, _ in events(outcome)] == ['demand']
    assert outcome.surprise == 130
    assert any(c[0] == 'shift' and c[4] == 'tense' for c in outcome.changes)


def test_escalation_shape_bans_the_walk_back():
    """The record prices the demand -> consult -> negotiate round trip
    cheapest (146; the root-19 noise on the other pairs prices the
    one-beat escape hatches out), but negotiate steps the dyad back
    down — under the shape the story must keep its net rise, and the
    détente beat is replaced by the cheapest escalation-safe material
    (the aid transfer)."""
    record = {('BORVIA', 'ALDEN', '10'): 500,
              ('BORVIA', 'ALDEN', '04'): 400,
              ('BORVIA', 'ALDEN', '05'): 400,
              ('CEDRA', 'BORVIA', '19'): 200,
              ('ALDEN', 'ALDEN', '19'): 200,
              ('BORVIA', 'BORVIA', '19'): 200,
              ('CEDRA', 'CEDRA', '19'): 200}
    task = toy_task(record)
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert [e for e, _ in events(outcome)] == ['demand', 'consult', 'negotiate']
    assert outcome.surprise == 42 + 52 + 52

    task = toy_task(record, shapes=['escalation'])
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    bases = sorted(e for e, _ in events(outcome))
    assert 'negotiate' not in bases
    # two escalation-safe tellings tie at 224: the second demand and
    # the aid transfer both price at the 130 uniform prior
    assert bases[:2] == ['consult', 'demand']
    assert bases[2] in ('demand', 'provide-aid')
    assert outcome.surprise == 42 + 52 + 130
    assert any(c[0] == 'shift' for c in outcome.changes)


def test_crisis_diplomacy_answers_the_escalation():
    """The story must contain an escalation later answered on its own
    dyad: the cheap demand (14) needs the full-price consult (185) to
    open channels on the pair it soured."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 50},
                    shapes=['crisis_diplomacy'])
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert [e for e, _ in events(outcome)] == ['demand', 'consult']
    assert outcome.surprise == 14 + 185
    assert ('gained', 'talks', 'alden', 'borvia') in outcome.changes


def test_plot_shape_prunes_the_unjustified_ending():
    """The record loves the demand -> consult -> negotiate round trip,
    but negotiate walks everything back: its writes are no part of the
    week's net changes and nothing reads them. Under shape('plot') the
    story sheds it and RESTS on the justified consult — no landmark
    needed, the goal defines done — paying one quiet beat instead."""
    record = {('BORVIA', 'ALDEN', '10'): 500,
              ('BORVIA', 'ALDEN', '04'): 400,
              ('BORVIA', 'ALDEN', '05'): 400,
              ('CEDRA', 'BORVIA', '19'): 200,
              ('ALDEN', 'ALDEN', '11'): 200,
              ('BORVIA', 'BORVIA', '11'): 200,
              ('CEDRA', 'CEDRA', '11'): 200}
    task = toy_task(record, shapes=['plot'])
    task.quiet_cost = 90
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert [e for e, _ in events(outcome)] == ['demand', 'consult']
    assert outcome.surprise == 42 + 52 + 90      # ...plus the quiet rest
    assert outcome.changes == [
        ('shift', 'alden', 'borvia', 'neutral', 'tense'),
        ('gained', 'talks', 'alden', 'borvia')]


def test_plot_keeps_the_enabler_through_its_causal_link():
    """A free recover writes only numbers — no net relation change —
    yet under shape('plot') it survives when a later justified beat
    LEANS on it: the aid transfer reads the economy the recovery
    raised, so the recovery is part of the plot."""
    task = toy_task({('CEDRA', 'CEDRA', '06'): 9999}, shapes=['plot'])
    task.quiet_cost = 200
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    bases = [e for e, _ in events(outcome)]
    assert len(bases) == 3
    assert bases[0] == 'recover'                 # justified via the read
    assert 'provide-aid' in bases                # ...by the beat that reads it
    assert outcome.surprise == 0 + 130 + 130


def test_multi_theater_needs_a_world_big_enough():
    """Two beats sharing no participant cannot both hook into a
    three-country cast within two beats — the shape admits no sound
    story on the toy world, and says so."""
    task = toy_task({('BORVIA', 'ALDEN', '10'): 50},
                    shapes=['multi_theater'])
    assert CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20) is None


def test_unknown_shape_admits_no_story():
    """A shape the encoding has no rules for fails loudly (no story)
    rather than silently unconstraining."""
    task = toy_task({('CEDRA', 'BORVIA', '06'): 80}, shapes=['detente'])
    assert CAMEOScenarioGenerator.from_task(task, horizon=1).outcome(budget=20) is None