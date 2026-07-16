"""Scoring-unit tests for the backtest harness: synthetic states,
plans and records — no network, no solving."""

import os
from types import SimpleNamespace

from unified_planning.io import PDDLReader

import backtest

HERE = os.path.join(os.path.dirname(__file__), '..', 'src')
DOMAIN = os.path.join(HERE, 'cameo-v8', 'domain.pddl')
PROBLEM = os.path.join(HERE, 'cameo-v7', 'problem.pddl')


def test_relations_reads_the_grounded_state():
    """Ladder levels come out canonical (sorted dyad, one entry per
    pair despite the symmetric init) and only the data-derived ties
    are collected."""
    task = PDDLReader().parse_problem(DOMAIN, PROBLEM)
    levels, ties = backtest.relations(task)
    assert levels == {('alden', 'borvia'): 'neutral',
                      ('alden', 'cedra'): 'neutral',
                      ('borvia', 'cedra'): 'neutral'}
    assert ties == {'talks': set(), 'partners': {('alden', 'cedra')}}


def test_actual_changes_diffs_the_two_groundings():
    before = ({('a', 'b'): 'neutral', ('a', 'c'): 'tense'},
              {'talks': {('a', 'c')}, 'partners': set()})
    after = ({('a', 'b'): 'hostile', ('a', 'c'): 'tense'},
             {'talks': set(), 'partners': {('b', 'c')}})
    assert backtest.actual_changes(before, after) == [
        ('shift', 'a', 'b', 'neutral', 'hostile'),
        ('lost', 'talks', 'a', 'c'),
        ('gained', 'partners', 'b', 'c')]


def test_score_state_grades_shifts_direction_and_level():
    predicted = [('shift', 'a', 'b', 'neutral', 'hostile'),  # dyad + direction
                 ('shift', 'a', 'c', 'neutral', 'tense'),    # false alarm
                 ('gained', 'talks', 'a', 'b'),              # tie hit
                 ('gained', 'sanctions', 'a', 'c')]          # curated: unscored
    actual = [('shift', 'a', 'b', 'neutral', 'tense'),
              ('shift', 'b', 'c', 'tense', 'neutral'),       # missed
              ('gained', 'talks', 'a', 'b')]
    s = backtest.score_state(predicted, actual)
    assert s['shift'] == {'predicted': 2, 'actual': 2, 'dyad_hits': 1,
                          'direction_hits': 1, 'exact_hits': 0}
    assert s['tie'] == {'predicted': 1, 'actual': 1, 'hits': 1}
    assert s['unscored'] == [['gained', 'sanctions', 'a', 'c']]


def ai(name, *params):
    return SimpleNamespace(action=SimpleNamespace(name=name),
                           actual_parameters=params)


def test_beat_keys_mirror_the_pricing():
    """Dyadic beats score on their first two parameters, domestic
    beats on the country alone; compiled or-variant names fold back."""
    story = SimpleNamespace(plan=SimpleNamespace(actions=[
        ai('demand', 'borvia', 'alden'),
        ai('mediate_0', 'cedra', 'alden', 'borvia'),
        ai('protest', 'borvia-pop', 'borvia'),
        ai('crackdown', 'borvia', 'borvia-pop'),
        ai('mobilize', 'borvia', 'alden'),
        ai('recover', 'cedra')]))
    assert backtest.beat_keys(story) == [
        ('demand', 'borvia', 'alden', '10', False),
        ('mediate', 'cedra', 'alden', '04', True),
        ('protest', 'borvia', 'borvia', '14', False),
        ('crackdown', 'borvia', 'borvia', '17', False),
        ('mobilize', 'borvia', 'borvia', '15', False),
        ('recover', 'cedra', 'cedra', '06', False)]


def test_score_beats_checks_the_holdout_record():
    keys = [('demand', 'borvia', 'alden', '10', False),
            ('consult', 'alden', 'borvia', '04', True),
            ('protest', 'borvia', 'borvia', '14', False)]
    record = {('ALDEN', 'BORVIA', '10'): 3,   # wrong direction: directed miss
              ('BORVIA', 'ALDEN', '04'): 2,   # mutual: either way counts
              ('BORVIA', 'BORVIA', '14'): 1}
    assert [b['occurred'] for b in backtest.score_beats(keys, record)] \
        == [False, True, True]


def test_spearman_rank_correlation():
    assert backtest.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == 1.0
    assert backtest.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == -1.0
    assert backtest.spearman([1, 2], [2, 1]) is None          # too few
    assert backtest.spearman([1, 1, 1], [1, 2, 3]) is None    # constant
