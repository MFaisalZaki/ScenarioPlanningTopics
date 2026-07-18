"""Grounding-unit tests for the thin-dyad carry-forward: synthetic
aggregates monkeypatched in — no network."""

import os

from gdelt_grounding import GdeltGrounder
from backtest import relations

DOMAIN = os.path.join(os.path.dirname(__file__), '..', 'src',
                      'cameo-v8', 'domain.pddl')


def grounder_with(monkeypatch, short, long):
    """A two-country grounder whose 7-day window sees `short` and whose
    28-day re-read sees `long` (dyad stats: [n, gold_sum, q3, q4, c04])."""
    g = GdeltGrounder(['ALD', 'BOR'], days=7)

    def aggregate(days=None):
        if days is not None:
            assert days == 28, 'the re-read window is THIN_LOOKBACK_FACTOR * days'
            return long, {}, {}
        return short, {}, {}

    monkeypatch.setattr(g, '_aggregate', aggregate)
    monkeypatch.setattr(g, 'event_frequencies', lambda: {})
    return g


def test_thin_dyads_reread_the_longer_window(monkeypatch):
    """5 events this week is too thin to classify — but the 28-day
    window shows a hostile record (mean Goldstein -0.75, q4 .25), so
    the dyad keeps its standing instead of flapping to neutral."""
    g = grounder_with(monkeypatch,
                      short={('ALD', 'BOR'): [5, -10.0, 0, 2, 0]},
                      long={('ALD', 'BOR'): [40, -30.0, 0, 10, 0]})
    levels, _ = relations(g.ground(DOMAIN))
    assert levels == {('ald', 'bor'): 'hostile'}


def test_still_thin_dyads_default_to_neutral(monkeypatch):
    """A dyad thin over the long window too really is quiet: neutral."""
    g = grounder_with(monkeypatch,
                      short={('ALD', 'BOR'): [5, -10.0, 0, 2, 0]},
                      long={('ALD', 'BOR'): [12, -8.0, 0, 3, 0]})
    levels, _ = relations(g.ground(DOMAIN))
    assert levels == {('ald', 'bor'): 'neutral'}


def test_windows_tile_back_from_the_anchor():
    """The shared multi-window walk: `weeks` windows spaced `days`
    apart ending at as_of, oldest first, one grounder each — nothing
    downloads at construction."""
    ws = list(GdeltGrounder.windows(['ALD', 'BOR'], weeks=3, days=7,
                                    as_of='2026-07-09'))
    assert [d.isoformat() for d, _ in ws] == \
        ['2026-06-25', '2026-07-02', '2026-07-09']
    assert all(g.days == 7 and g.as_of == d for d, g in ws)


def test_ground_attaches_solver_ready_utility_weights(monkeypatch):
    """ground(utilities='auto') estimates for the window's as_of and
    attaches task.utility_record keyed by task object name — the
    solver-ready form; main.py adds nothing."""
    g = grounder_with(monkeypatch,
                      short={('ALD', 'BOR'): [40, -30.0, 0, 10, 0]},
                      long=None)
    monkeypatch.setattr(GdeltGrounder, 'utilities',
                        lambda *args, **kw: {'default': {'economy': 8},
                                             'USA': {'economy': 9}})
    task = g.ground(DOMAIN, utilities='auto')
    assert task.utility_record == {'default': {'economy': 8},
                                   'united-states': {'economy': 9}}


def test_rich_dyads_never_trigger_the_reread(monkeypatch):
    """A dyad the current window can classify is classified from it —
    the longer window is not even read."""
    g = grounder_with(monkeypatch,
                      short={('ALD', 'BOR'): [40, -30.0, 0, 10, 0]},
                      long=None)   # aggregate(days=28) would TypeError
    levels, _ = relations(g.ground(DOMAIN))
    assert levels == {('ald', 'bor'): 'hostile'}
