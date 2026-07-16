"""Unit tests for the tempo layer (src/tempo.py) and the backtest's
indicator-timing verdicts. Pure functions, no solver, no network."""

from datetime import date

import tempo
from backtest import indicator_keys, indicator_timing


def test_timeline_is_cumulative_with_bands():
    tl = tempo.timeline(['demand', 'threaten', 'mobilize'])
    # demand (1,2,5) + threaten (1,3,7) + mobilize (7,14,30)
    assert [e['day'] for e in tl] == [2, 5, 19]
    assert [e['lo'] for e in tl] == [1, 2, 9]
    assert [e['hi'] for e in tl] == [5, 12, 42]
    assert all(e['lo'] <= e['day'] <= e['hi'] for e in tl)
    assert tempo.span(tl) == (9, 19, 42)
    assert tempo.span([]) is None


def test_step_days_normalizes_compiled_spellings():
    # underscore spelling and or-branch suffixes fold to the lifted name
    assert tempo.step_days('provide_aid') == tempo.TYPICAL_DAYS['provide-aid']
    assert tempo.step_days('provide_aid_1') == tempo.TYPICAL_DAYS['provide-aid']
    assert tempo.step_days('attack') == tempo.TYPICAL_DAYS['attack']
    # unknown actions fall back to the default band
    assert tempo.step_days('coup') == tempo.DEFAULT_DAYS


def test_table_bands_are_ordered():
    for name, (lo, typ, hi) in tempo.TYPICAL_DAYS.items():
        assert 0 < lo <= typ <= hi, name


def test_fmt_when_switches_days_to_weeks():
    assert 'day 9' in tempo.fmt_when(5, 9, 18)
    assert 'week' in tempo.fmt_when(21, 42, 84)


def test_indicator_timing_verdicts():
    t0 = date(2026, 7, 1)
    ind = {'expected_lo': 5, 'expected_day': 12, 'expected_hi': 25}
    # fired inside the window
    t = indicator_timing(ind, True, 20260710, t0, delta=14)
    assert (t['realized_day'], t['verdict'], t['error']) == (9, 'in_window', -3)
    # fired before the window opened
    t = indicator_timing(ind, True, 20260703, t0, delta=14)
    assert (t['verdict'], t['error']) == ('early', -10)
    # fired after it closed
    t = indicator_timing(ind, True, 20260730, t0, delta=40)
    assert (t['verdict'], t['error']) == ('late', 17)
    # quiet with the window still open at interval end: unresolved
    t = indicator_timing(ind, False, None, t0, delta=14)
    assert t['verdict'] == 'open' and t['realized_day'] is None
    # quiet with the window closed inside the interval: a timing miss
    t = indicator_timing(ind, False, None, t0, delta=30)
    assert t['verdict'] == 'window_closed_unfired'
    # a standing event class is excluded from timing, fired or not
    t = indicator_timing(ind, True, 20260703, t0, delta=14, standing=True)
    assert t['verdict'] == 'standing_class' and t['error'] is None
    # unscorable indicators and tempo-less records return None
    assert indicator_timing(None, True, 20260710, t0, 14) is None
    assert indicator_timing(ind, None, None, t0, 14) is None
    assert indicator_timing({'step': 3}, True, 20260710, t0, 14) is None


def test_indicator_keys_match_fired_scan_semantics():
    by_code = {'russia': 'RUS', 'poland': 'POL'}
    directed = {'cameo_root': '17', 'actors': ['poland', 'russia'],
                'mutual': False}
    assert indicator_keys(directed, by_code) == [('POL', 'RUS', '17')]
    mutual = {'cameo_root': '04', 'actors': ['poland', 'russia'],
              'mutual': True}
    assert indicator_keys(mutual, by_code) == [('POL', 'RUS', '04'),
                                               ('RUS', 'POL', '04')]
    domestic = {'cameo_root': '14', 'actors': ['russia'], 'mutual': False}
    assert indicator_keys(domestic, by_code) == [('RUS', 'RUS', '14')]
    trio = {'cameo_root': '04', 'actors': ['a', 'b', 'c'], 'mutual': True}
    assert indicator_keys(trio, {}) == [] and indicator_keys(None, {}) == []
