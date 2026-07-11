"""Unit tests for backtest.py's pure metric functions — the scoring layer
of the backtesting harness. No network, no solver: the harness's expensive
end-to-end path is exercised by running src/backtest.py itself."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from backtest import (covered_moves, distance, realized_stratum,  # noqa: E402
                      stats_levels)

AB, AC, BC = ("A", "B"), ("A", "C"), ("B", "C")


def test_realized_stratum_matches_delta_definitions():
    base = {AB: 0, AC: 0, BC: 3}
    # a dyad newly at war dominates any other rise
    assert realized_stratum(base, {AB: 3, AC: 1, BC: 3}) == "new-war"
    # a rise without a new war is escalation, even if a war also resolved
    assert realized_stratum(base, {AB: 1, AC: 0, BC: 1}) == "escalation"
    # no rise + a standing war now below in-conflict
    assert realized_stratum(base, {AB: 0, AC: 0, BC: 2}) == "resolution"
    # nothing rose, standing wars endure
    assert realized_stratum(base, {AB: 0, AC: 0, BC: 3}) == "frozen"
    # an inherited war persisting is NOT a new war
    assert realized_stratum({AB: 3}, {AB: 3}) == "frozen"


def test_distance_is_ordinal_not_hamming():
    assert distance({AB: 0, AC: 3}, {AB: 0, AC: 3}) == 0
    # neutral->in-conflict is worse than neutral->tense
    assert distance({AB: 0}, {AB: 3}) == 3
    assert distance({AB: 0}, {AB: 1}) == 1
    assert distance({AB: 1, AC: 2}, {AB: 0, AC: 3}) == 2


def test_covered_moves_direction_matching():
    lv0 = {AB: 1, AC: 2, BC: 0}
    lvR = {AB: 2, AC: 1, BC: 0}          # AB escalated, AC de-escalated
    futures = [{AB: 3, AC: 2, BC: 0},    # anticipates AB's direction only
               {AB: 1, AC: 2, BC: 1}]    # anticipates neither realized move
    covered, missed = covered_moves(lv0, lvR, futures)
    assert covered == [AB] and missed == [AC]
    # unmoved dyads never count either way
    assert BC not in covered + missed


def test_stats_levels_reads_grounding_output():
    stats = {"A-B": {"status": "in-conflict", "events": 500},
             "A-C": {"status": "cooperative", "events": 90},   # folds to 0
             "B-C": {"status": "neutral", "note": "below MIN_DYAD_EVENTS"}}
    assert stats_levels(stats, ["A", "B", "C"]) == {AB: 3, AC: 0, BC: 0}
