"""Unit tests for the standalone timeframe reasoner (src/timeframe.py):
post-hoc annotation, stripping, and calendar-feasibility queries over
recorded scenario dicts. Pure functions, no solver."""

import copy

import timeframe


def record():
    # demand (1,2,5) -> threaten (1,1,7 lo/typ/hi: actually (1,3,7)) ->
    # mobilize (7,14,30) -> attack (2,5,14); lo prefix at attack = 11
    return {
        'stratum': 'war', 'tier': 'likely',
        'headline': 'War: X invades Y',
        'actions': ['demand(x, y)', 'threaten(x, y)',
                    'mobilize(x, y)', 'attack(x, y, y-pop)'],
        'indicator': {'step': 2, 'action': 'threaten(x, y)',
                      'cameo_root': '13', 'actors': ['x', 'y'],
                      'mutual': False, 'rules_out': 3, 'of': 3},
        'tempo': None,
    }


def test_annotate_unconstrained_uses_typicals():
    info = timeframe.annotate(record())
    assert [e['day'] for e in info['tempo']] == [2, 5, 19, 24]
    assert info['fits'] is None                     # no constraints given
    assert info['expected'] == {'expected_lo': 2, 'expected_day': 5,
                                'expected_hi': 12}


def test_feasibility_matches_the_lo_bound_test():
    names = timeframe.action_names(record())
    assert names == ['demand', 'threaten', 'mobilize', 'attack']
    # war deadline binds at the attack (step 4): lo prefix is 11
    assert not timeframe.feasible(names, timeframe.prefix_caps(
        names, deadlines={'war': 7}))
    assert timeframe.feasible(names, timeframe.prefix_caps(
        names, deadlines={'war': 11}))
    # a family that never occurs can never make its date
    assert not timeframe.feasible(names, timeframe.prefix_caps(
        names, deadlines={'ceasefire': 300}))


def test_annotate_fits_the_calendar_under_a_met_deadline():
    info = timeframe.annotate(record(), deadlines={'war': 11})
    assert info['fits'] is True
    assert [e['day'] for e in info['tempo']] == [1, 2, 9, 11]   # fitted
    info = timeframe.annotate(record(), deadlines={'war': 7})
    assert info['fits'] is False
    # an infeasible future keeps its natural (typical) calendar
    assert [e['day'] for e in info['tempo']] == [2, 5, 19, 24]


def test_apply_and_strip_round_trip():
    rec = record()
    timeframe.apply_annotation(rec, timeframe.annotate(rec))
    assert rec['tempo'] and rec['indicator']['expected_day'] == 5
    timeframe.strip_timing(rec)
    assert rec['tempo'] is None
    assert not any(k in rec['indicator'] for k in timeframe.TIMING_KEYS)
    # stripping is idempotent and annotation restores the same fields
    reference = copy.deepcopy(rec)
    timeframe.strip_timing(rec)
    assert rec == reference


def test_report_counts_fitting_futures():
    records = [record(), record()]
    records[1]['actions'] = ['attack(x, y, y-pop)']   # war on day 2 possible
    lines = timeframe.report_lines(records, deadlines={'war': 7})
    assert 'cannot fit' in lines[0] and 'FITS' in lines[1]
    assert lines[-1].startswith('1/2 recorded futures can fit war≤7d')
