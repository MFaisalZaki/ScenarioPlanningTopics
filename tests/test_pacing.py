"""Pacing at long horizons (pacing.lp / soundness.lp).

Quiet carries no price anymore — the mechanics alone pace the story:
without allowLulls a stop is a commitment (the world stays quiet to
the window's edge), with it a mid-story quiet beat is a legal pause,
and the repetition cap scales with the horizon. Stories are pinned
with force_beat; the verdict is admissibility."""

from conftest import CAMEOScenarioGenerator, toy_task, force_beat, events

GAP = force_beat(1) + [':- acted(2).'] + force_beat(3)


def solve(task, horizon):
    return CAMEOScenarioGenerator.from_task(task, horizon=horizon).outcome(budget=20)


def test_a_stop_is_still_a_commitment_without_lulls():
    # act, stop, act again: "after a pause, things pick back up" is
    # not a story this engine tells on short windows
    assert solve(toy_task(extra_facts=list(GAP)), horizon=3) is None


def test_a_lull_is_a_legal_pause():
    # the same week under allowLulls: the gap is a quiet week, the
    # narration shows it, and the beat numbers keep the calendar
    outcome = solve(toy_task(extra_facts=list(GAP), allow_lulls=True),
                    horizon=3)
    assert outcome is not None
    assert outcome.beats == [1, 3]
    assert '— a quiet week passes' in outcome.narrate()


def test_the_repetition_cap_scales_with_the_horizon():
    # three tellings of recover(cedra), spaced out: padding on a
    # 5-beat window (cap 2), plot on a 13-beat one (cap 13/4 = 3)
    def three_recovers():
        return (force_beat(1, 'recover', 'cedra')
                + force_beat(3, 'recover', 'cedra')
                + force_beat(5, 'recover', 'cedra')
                + [':- acted(2).', ':- acted(4).', ':- acted(T), T > 5.'])
    assert solve(toy_task(extra_facts=three_recovers(), allow_lulls=True),
                 horizon=5) is None
    outcome = solve(toy_task(extra_facts=three_recovers()), horizon=13)
    assert events(outcome) == [('recover', ('cedra',))] * 3
