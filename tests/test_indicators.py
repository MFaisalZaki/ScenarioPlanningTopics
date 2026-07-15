"""Unit tests for the leading-indicator layer: the observable-signature
mapping and portfolio-relative indicator selection (scenario.py), and the
realized-interval firing check (backtest.py). Pure functions throughout —
no network, no solver; the end-to-end path is exercised by main.py and
src/backtest.py themselves."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from scenario import OBSERVABLE, leading_indicators, observable  # noqa: E402
from backtest import indicator_fired  # noqa: E402


# --- observable signatures ------------------------------------------------------

def test_action_variants_share_an_observable_class():
    """Uniqueness is computed on what the news can distinguish: every war
    entry is a root-19 event and every sanction variant is root 17 — an
    indicator separating two futures only by internal action name would
    not separate them in GDELT."""
    assert (observable("attack", ["a", "b", "b-pop"])
            == observable("strike", ["a", "b", "b-pop"])
            == observable("join-war", ["a", "b", "t", "b-pop"])
            == ("19", ("a", "b")))
    sanction = ["a", "b", "b-pop"]
    assert (observable("impose-sanctions", sanction)
            == observable("sanction-dependent", sanction)
            == observable("sanction-supplier", sanction) == ("17", ("a", "b")))


def test_mutual_events_carry_no_direction():
    """A ceasefire between X and Y is the same observable regardless of
    which side the plan records as initiator; directed events keep it."""
    assert observable("ceasefire", ["b", "a"]) == observable("ceasefire", ["a", "b"])
    assert observable("demand", ["b", "a"]) != observable("demand", ["a", "b"])


def test_mobilize_projects_the_mobilizer_only():
    """The adversary parameter is a licence, not an aiming (the war footing
    is national), so the observable is just 'a mobilizes'."""
    assert observable("mobilize", ["a", "b"]) == observable("mobilize", ["a", "c"])


# --- indicator selection --------------------------------------------------------

D_AB = ("10", ("a", "b"))       # demand a->b
D_AC = ("10", ("a", "c"))
W_AB = ("19", ("a", "b"))       # war a->b
S_AB = ("17", ("a", "b"))       # sanctions a->b


def test_unique_event_wins_at_the_earliest_step():
    seqs = [[D_AB, S_AB, W_AB],   # S_AB and W_AB both unique; S_AB earlier
            [D_AB, D_AC],
            [D_AB]]
    step, sig, ruled_out = leading_indicators(seqs)[0]
    assert (step, sig, ruled_out) == (1, S_AB, 2)


def test_shared_events_rule_nothing_out():
    seqs = [[D_AB, W_AB], [D_AB, D_AC]]
    step, sig, ruled_out = leading_indicators(seqs)[0]
    assert (step, sig, ruled_out) == (1, W_AB, 1)  # D_AB discriminates nothing


def test_prefers_most_discriminating_over_earliest():
    seqs = [[D_AC, S_AB],         # D_AC rules out 1 sibling, S_AB rules out 2
            [D_AC, W_AB],
            [D_AB]]
    step, sig, ruled_out = leading_indicators(seqs)[0]
    assert (step, sig, ruled_out) == (1, S_AB, 2)


def test_identical_observable_sets_fall_back_honestly():
    """Behaviour classes can differ only in the final state: same events,
    different landing. The indicator then rules nothing out, and the
    narrator renders that honestly rather than inventing a tripwire."""
    seqs = [[D_AB, W_AB], [W_AB, D_AB]]
    for step, sig, ruled_out in leading_indicators(seqs):
        assert ruled_out == 0 and step == 0


def test_empty_sequence_yields_none():
    assert leading_indicators([[], [D_AB]])[0] is None


# --- firing against a realized interval -----------------------------------------

CODES = {"alpha": "AAA", "beta": "BBB"}


def _ind(root, actors, mutual=False):
    return {"step": 1, "action": "x", "cameo_root": root,
            "actors": actors, "mutual": mutual, "rules_out": 1, "of": 1}


def test_directed_indicator_needs_the_reported_direction():
    roots = {("AAA", "BBB", "17"): [3, 20260605]}
    assert indicator_fired(_ind("17", ["alpha", "beta"]), roots, CODES) \
        == (True, 20260605)
    assert indicator_fired(_ind("17", ["beta", "alpha"]), roots, CODES) \
        == (False, None)


def test_mutual_indicator_matches_either_direction():
    roots = {("BBB", "AAA", "08"): [1, 20260610]}
    assert indicator_fired(_ind("08", ["alpha", "beta"], mutual=True),
                           roots, CODES) == (True, 20260610)


def test_domestic_indicator_uses_self_target_keying():
    roots = {("AAA", "AAA", "14"): [7, 20260601]}
    assert indicator_fired(_ind("14", ["alpha"]), roots, CODES) == (True, 20260601)
    assert indicator_fired(_ind("14", ["beta"]), roots, CODES) == (False, None)


def test_trios_and_missing_indicators_are_unscorable():
    roots = {("AAA", "BBB", "04"): [2, 20260603]}
    assert indicator_fired(_ind("04", ["alpha", "beta", "gamma"], mutual=True),
                           roots, CODES) == (None, None)
    assert indicator_fired(None, roots, CODES) == (None, None)


# --- the table stays in step with the domain -------------------------------------

def test_observable_covers_every_domain_action():
    """A new domain action without an observable class would silently
    corrupt indicator selection (KeyError at portfolio build, at best) —
    pin the coverage."""
    from unified_planning.io import PDDLReader
    from unified_planning.shortcuts import get_environment
    get_environment().credits_stream = None
    src = Path(__file__).resolve().parent.parent / "src" / "cameo-v7"
    task = PDDLReader().parse_problem(str(src / "domain.pddl"),
                                      str(src / "problem.pddl"))
    missing = {a.name for a in task.actions} - set(OBSERVABLE)
    assert not missing, f"actions without an observable class: {missing}"
