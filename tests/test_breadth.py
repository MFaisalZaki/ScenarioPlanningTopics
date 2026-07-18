"""Breadth is the objective (focal.lp's maximizeLadderShifts) — and
realism can veto it.

The walkthrough record: demand borvia->alden sits on a heavy pair
(surprise 14), demand borvia->cedra on a thin one (102). The record
no longer PRICES the choice between them — with the breadth fact the
widest admissible week wins outright — but the floor still GATES it:
tighten surpriseMax below a beat's surprise and that beat is out,
whatever breadth wants."""

from conftest import CAMEOScenarioGenerator, toy_task, events

RECORD = {('BORVIA', 'ALDEN', '10'): 50, ('BORVIA', 'CEDRA', '10'): 1}


def solve(horizon=2, **attrs):
    task = toy_task(RECORD, extra_facts=['electFocal.'], **attrs)
    task.extra_facts += attrs.pop('facts', [])
    return CAMEOScenarioGenerator.from_task(task, horizon=horizon).outcome(budget=20)


def test_breadth_takes_the_wide_week():
    # both demands are admissible (no floor fact here), so the widest
    # week wins: two shifts, at any surprise
    outcome = solve(facts=['maximizeLadderShifts.'])
    assert sum(c[0] == 'shift' for c in outcome.changes) == 2
    assert len(events(outcome)) == 2


def test_the_floor_vetoes_the_widening():
    # surpriseMax(100): the thin-pair demand (102) is out, the heavy-
    # pair demand (14) survives — breadth maxes at one shift. Realism
    # is a gate, not a preference: no bonus buys the pruned beat back
    outcome = solve(facts=['maximizeLadderShifts.', 'surpriseMax(100).'])
    assert events(outcome) == [('demand', ('borvia', 'alden'))]
    assert sum(c[0] == 'shift' for c in outcome.changes) == 1


def test_tightest_telling_drops_the_padding():
    # breadth wants two shifts; two beats deliver them. With beats
    # unpriced a third self-justifying beat is admissible padding —
    # the beat minimum at priority 1 (below breadth) trims to
    # exactly the two that carry the week
    outcome = solve(horizon=3,
                    facts=['maximizeLadderShifts.', 'tightestTelling.'])
    assert sum(c[0] == 'shift' for c in outcome.changes) == 2
    assert len(events(outcome)) == 2


def test_without_an_objective_any_sound_story_stands():
    # electFocal alone: no optimization is grounded, so the first
    # sound story is the answer — the focal question still binds
    # (the elected country's standing must change)
    outcome = solve()
    assert outcome is not None
    assert outcome.focal is not None
    assert outcome.changes
