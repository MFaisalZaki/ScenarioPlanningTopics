"""The three policies `forks()` hands back to its caller.

`ScenarioEngine.forks()` was grown inside a rewind game, where three
of its choices were the game's rules rather than the engine's: a
future told once is told forever, a "fork" is never the seed itself,
and with no spread raised a new exact telling counts as a new story.
None of those follow from what forking IS, so each is a parameter —
and this suite is what says so, by running each one both ways.

The hops diamond is the instrument: eight four-beat walks, the whole
pool knowable by hand, so "the same forks came back" and "different
ones did" are both checkable claims rather than impressions.
"""

import pytest
from polyscene import ScenarioEngine, beats

from conftest import BareHops, HopsTopic


def _seed(topic, horizon=4):
    engine = ScenarioEngine(topic, horizon=horizon)
    return engine, engine.outcome(budget=30, k=1)[0]


def _roads(scenarios):
    return sorted(beats(s) for s in scenarios)


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_persistent_bans_are_the_default_and_never_retell_a_told_road():
    # run-wide novelty: a walk told at one cut stays told at every
    # other, so a second call to the same seed must open new ground
    engine, seed = _seed(BareHops())
    first = _roads(engine.forks(seed, budget=30, k=2))
    second = _roads(engine.forks(seed, budget=30, k=2))

    assert len(first) == len(second) == 2
    assert not set(first) & set(second)


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_bans_scoped_to_one_call_leave_the_pool_as_they_found_it():
    # persist=False hands every ban back on the way out — including the
    # seed ban — so asking the same question twice gets the same answer
    engine, seed = _seed(BareHops())
    first = _roads(engine.forks(seed, budget=30, k=2, persist=False))
    second = _roads(engine.forks(seed, budget=30, k=2, persist=False))

    assert len(first) == 2
    assert first == second


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_the_seed_ban_is_what_stops_a_fork_being_the_seed_told_back():
    # the cut depth is maximised above the whole objective stack, so
    # the telling that agrees LONGEST with the seed is the seed — which
    # is exactly why forks() bans it on entry
    engine, seed = _seed(BareHops())
    kept = engine.forks(seed, budget=30, k=1, ban_seed=False, persist=False)

    assert beats(kept[0]) == beats(seed)
    assert beats(engine.forks(seed, budget=30, k=1)[0]) != beats(seed)


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_without_the_exact_telling_fallback_an_unspread_run_forks_once():
    # no spread raised means no fingerprint to ban: with the fallback
    # off there is nothing to enumerate, and the run stops after one —
    # outcome()'s own policy, applied to a fork
    engine, seed = _seed(BareHops())
    kept = engine.forks(seed, budget=30, k=5, exact_fallback=False)

    assert len(kept) == 1
    # ...and stopping is not the pool running dry, so nothing is proven
    assert not kept.exhausted
    # with the fallback on, the same seed's other seven walks are all
    # reachable and the emptiness at the end IS proven
    assert len(engine.forks(seed, budget=30, k=10)) == 7
    assert engine.forks(seed, budget=30, k=1).exhausted


def test_a_topic_with_no_retell_seam_is_warned_not_silently_degraded():
    # hops on its own declares no seedBeat/2, so the seed cannot reach
    # the solver and the cut is not chosen: still tellings, no longer
    # forks. Nothing downstream can tell, so forks() says so
    engine, seed = _seed(HopsTopic())

    with pytest.warns(UserWarning, match='seedBeat'):
        engine.forks(seed, budget=30, k=1)
