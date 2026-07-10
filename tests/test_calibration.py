"""Economy-strand calibration harness: stylized reachability facts.

Each test asserts one fact about the world that the economy strand should
reproduce — deterrence orderings, war endurance, patronage, sanction pain —
probed with the UP sequential simulator against a frozen snapshot of the
GDELT-grounded instance (tests/fixtures/problem-real-snapshot.pddl: USA CHN
RUS UKR POL BLR, economies USA 10 / CHN 9 / RUS 7 / POL 7 / UKR 5 / BLR 4)
and the toy problem. The data->ladder mapping and the status thresholds are
unit-tested directly.

Facts the current constants get WRONG are marked strict xfail, with the
miscalibration they document in the reason. The suite is therefore the
calibration ledger and stays green: a retune that fixes a fact turns its
xfail into a hard XPASS failure, prompting the marker's removal.

Run: ./venv/bin/python -m pytest tests/ -v
"""

import sys
from pathlib import Path

import pytest
from unified_planning.io import PDDLReader
from unified_planning.shortcuts import SequentialSimulator, get_environment

get_environment().credits_stream = None

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from gdelt_grounding import GdeltGrounder  # noqa: E402

DOMAIN = SRC / "cameo-v5" / "domain.pddl"
TOY = SRC / "cameo-v5" / "problem.pddl"
REAL = Path(__file__).resolve().parent / "fixtures" / "problem-real-snapshot.pddl"

# domain gate constants the facts below reference
MOBILIZE_FLOOR = 2
ATTACK_FLOOR = 3


class Probe:
    """A simulator walk over one problem: apply named events in sequence,
    ask what is applicable, read economies off the current state."""

    def __init__(self, problem_path):
        self.task = PDDLReader().parse_problem(str(DOMAIN), str(problem_path))
        self.sim = SequentialSimulator(self.task)
        self.state = self.sim.get_initial_state()

    def _args(self, objs):
        return tuple(self.task.object(o) for o in objs)

    def can(self, action, *objs):
        return self.sim.is_applicable(self.state, self.task.action(action),
                                      self._args(objs))

    def do(self, action, *objs):
        assert self.can(action, *objs), f"probe step not applicable: {action}{objs}"
        self.state = self.sim.apply(self.state, self.task.action(action),
                                    self._args(objs))

    def economy(self, country):
        exp = self.task.fluent("economy")(self.task.object(country))
        return int(self.state.get_value(exp).constant_value())


@pytest.fixture
def real():
    return Probe(REAL)


@pytest.fixture
def toy():
    return Probe(TOY)


# --- the data -> ladder mapping ---------------------------------------------

def test_ladder_pins_current_mapping():
    """Regression pin for the log2(GDP)/1.5 ladder as it stands: a remap
    shows up here first, making its effect on every dyad reviewable."""
    econ = GdeltGrounder.economy
    assert [econ(c) for c in ("USA", "CHN", "RUS", "POL", "UKR", "BLR",
                              "KOR", "PRK")] == [10, 9, 7, 7, 5, 4, 7, 3]


@pytest.mark.xfail(strict=True, reason=(
    "GDP measures economic size, not war capability: RUS ties POL and KOR "
    "at 7, so the deterrence gate reads Poland's GDP as peer deterrence "
    "against Russia. A military-expenditure blend should order RUS above "
    "both (extended deterrence then has to come from back-ally, which the "
    "domain models)."))
def test_war_capability_ordering():
    econ = GdeltGrounder.economy
    assert econ("RUS") > econ("POL") and econ("RUS") > econ("KOR")


def test_status_thresholds_reproduce_calibration_dyads():
    """The classify() calibration table from the module docstring
    (week of 2026-06-23..07-06): (mean Goldstein, q3 share, q4 share)."""
    classify = GdeltGrounder.classify
    assert classify(-3.75, 0.20, 0.42) == "in-conflict"   # RUS-UKR
    assert classify(-2.14, 0.20, 0.35) == "in-conflict"   # ISR-PSE
    assert classify(-1.34, 0.20, 0.25) == "hostile"       # IND-PAK
    assert classify(+0.14, 0.22, 0.05) == "tense"         # CHN-TWN (q3-driven)
    assert classify(+0.04, 0.10, 0.05) == "tense"         # RUS-USA
    assert classify(+1.87, 0.05, 0.08) == "cooperative"   # CAN-USA
    assert classify(+1.22, 0.10, 0.10) == "neutral"       # CHN-USA


# --- deterrence --------------------------------------------------------------

def test_surprise_attack_bypasses_deterrence(real):
    """An unmobilized target is attackable regardless of size: RUS (7,
    mobilized, hostile, adjacent) can open a ground war on unmobilized
    peer POL (7)."""
    assert real.can("attack", "russia", "poland", "poland-pop")


@pytest.mark.xfail(strict=True, reason=(
    "mobilizing costs the very point that made Poland Russia's economic "
    "peer (7 -> 6), so arming makes it attackable: at-parity deterrence "
    "self-defeats. Desired: a mobilized peer deters."))
def test_mobilized_peer_deters(real):
    real.do("mobilize", "poland", "russia")
    assert not real.can("attack", "russia", "poland", "poland-pop")


def test_deterrence_blocks_the_weak(real):
    """BLR (4 -> 3 after mobilizing) meets the attack floor but cannot
    attack mobilized UKR (5): the superiority gate holds."""
    real.do("mobilize", "belarus", "ukraine")
    assert real.economy("belarus") == ATTACK_FLOOR
    assert not real.can("attack", "belarus", "ukraine", "ukraine-pop")


# --- attrition and burnout ---------------------------------------------------

def test_wars_burn_out_and_the_larger_side_outlasts(real):
    """Alternating offensives on the standing RUS-UKR war: UKR exhausts
    first (below the offensive floor), RUS can still grind."""
    real.do("offensive", "russia", "ukraine", "ukraine-pop")   # RUS 6, UKR 3
    real.do("offensive", "ukraine", "russia", "russia-pop")    # UKR 2, RUS 4
    real.do("offensive", "russia", "ukraine", "ukraine-pop")   # RUS 3, UKR 0
    assert not real.can("offensive", "ukraine", "russia", "russia-pop")
    assert real.can("offensive", "russia", "ukraine", "ukraine-pop")


# --- patronage ----------------------------------------------------------------

def test_patron_sustains_a_clients_war(real):
    """USA aid to UKR is repeatable while UKR is mobilized: sustained
    lend-lease, not a one-shot gift. (The pre-fix mechanic required a
    neutral dyad and flipped it cooperative, so aid flowed exactly once
    per dyad, ever — sustained patronage was ungeneratable.)"""
    real.do("provide-aid", "united-states", "ukraine")   # opens the relationship
    assert real.can("provide-aid", "united-states", "ukraine")
    real.do("provide-aid", "united-states", "ukraine")
    assert real.economy("ukraine") == 7
    assert real.economy("united-states") == 8


def test_peacetime_aid_is_one_shot(real):
    """Mechanics guard (dyad chosen for its statuses, not its politics):
    to an unmobilized receiver the tap shuts after one transfer — no
    peacetime aid-spam padding timelines."""
    real.do("provide-aid", "united-states", "belarus")
    assert not real.can("provide-aid", "united-states", "belarus")


# --- sanctions ----------------------------------------------------------------

def test_two_fresh_packages_leave_a_major_standing(real):
    real.do("impose-sanctions", "poland", "russia", "russia-pop")
    real.do("impose-sanctions", "poland", "russia", "russia-pop")
    assert real.economy("russia") >= MOBILIZE_FLOOR


@pytest.mark.xfail(strict=True, reason=(
    "-2 per package on a log ladder reads as GDP/8 each: three fresh "
    "packages disarm Russia outright (7 -> 1, below the mobilize floor). "
    "Standing regimes are already priced into the GDP snapshot the ladder "
    "is seeded from, so a new package should cost the target ~1."))
def test_repeated_packages_do_not_disarm_a_major(real):
    for _ in range(3):
        real.do("impose-sanctions", "poland", "russia", "russia-pop")
    assert real.economy("russia") >= MOBILIZE_FLOOR


def test_sanctions_can_disarm_a_small_state(real):
    """The documented strangle strategy at the right scale: two packages
    push BLR (4) below every war floor — disarmed without a shot."""
    real.do("impose-sanctions", "ukraine", "belarus", "belarus-pop")
    real.do("impose-sanctions", "ukraine", "belarus", "belarus-pop")
    assert real.economy("belarus") < MOBILIZE_FLOOR


# --- the toy buffer-state story ----------------------------------------------

def test_toy_patron_funds_the_buffer_war(toy):
    """problem.pddl's header claim, end to end: cedra (3) cannot war alone
    — mobilizing drops it below the attack floor — until alden's aid tops
    it up."""
    toy.do("demand", "borvia", "cedra")
    toy.do("threaten", "cedra", "borvia")
    toy.do("mobilize", "cedra", "borvia")                 # cedra 3 -> 2
    assert not toy.can("attack", "cedra", "borvia", "borvia-pop")
    toy.do("provide-aid", "alden", "cedra")               # patron tops up: 3
    assert toy.can("attack", "cedra", "borvia", "borvia-pop")
