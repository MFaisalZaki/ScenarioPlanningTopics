"""Pacing at long horizons (pacing.lp / soundness.lp / plausibility.lp).

Without allowLulls a stop is a commitment — the old pacing, exactly.
With it, a mid-story quiet beat is a priced pause, and the repetition
cap scales with the horizon. The toy record makes recover(cedra) the
one cheap event ((15+1)/(15+20) -> 34); everything else floors at 130
(unobserved pair) — protest(borvia) rides borvia's discontent."""

from conftest import CAMEOScenarioGenerator, toy_task, events

RECORD = {('CEDRA', 'CEDRA', '06'): 15}


def test_a_stop_is_still_a_commitment_without_lulls():
    # quiet is priced (quiet_cost) but lulls are NOT allowed: the
    # cheapest telling is one recover then quiet to the edge —
    # 34 + 2*50; resuming after the pause is not on the menu
    task = toy_task(RECORD, quiet_cost=50)
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert events(outcome) == [('recover', ('cedra',))]
    assert outcome.surprise == 34 + 2 * 50


def test_a_lull_is_a_priced_pause():
    # same window under allowLulls: recover, a quiet week, recover
    # again — 34 + 50 + 34 beats both the one-beat telling (134) and
    # filling the middle with a 130 event (198). The narration shows
    # the pause
    task = toy_task(RECORD, quiet_cost=50, allow_lulls=True)
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=3).outcome(budget=20)
    assert events(outcome) == [('recover', ('cedra',)),
                               ('recover', ('cedra',))]
    assert outcome.beats == [1, 3]
    assert outcome.surprise == 34 + 50 + 34
    assert '— a quiet week passes' in outcome.narrate()


def test_unpriced_lulls_admit_no_story():
    # allowLulls without any quiet price is loud UNSAT, not free
    # pauses (the driver never emits this combination; extra_facts
    # forces it)
    task = toy_task(RECORD, extra_facts=['allowLulls.'])
    outcome = CAMEOScenarioGenerator.from_task(task, horizon=2).outcome(budget=20)
    assert outcome is None


def test_the_repetition_cap_scales_with_the_horizon():
    # horizon 5: two tellings of recover(cedra) — the old cap, exactly.
    # horizon 13: 13/4 = 3 tellings fit. Quiet is priced above the
    # 130 floor, so every beat fills; the cap decides how many are
    # the cheap event
    for horizon, cap in ((5, 2), (13, 3)):
        task = toy_task(RECORD, quiet_cost=200, allow_lulls=True)
        outcome = CAMEOScenarioGenerator.from_task(
            task, horizon=horizon).outcome(budget=60)
        told = events(outcome).count(('recover', ('cedra',)))
        assert told == cap, (horizon, events(outcome))
