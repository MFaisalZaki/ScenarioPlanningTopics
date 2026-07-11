"""Calibration harness: stylized reachability facts.

Each test asserts one fact about the world the model should reproduce —
deterrence orderings, war endurance, patronage, sanction pain, (v6)
two-track relations: the security ladder vs the orthogonal trade-partners
tie, and (v7) dependence asymmetry — who needs whom more, priced into the
tie-severing event — plus sanction capacity: initiating a package needs
the weight to squeeze, retaliation is free — probed with the UP
sequential simulator against a frozen snapshot of
the GDELT-grounded instance (tests/fixtures/problem-real-snapshot.pddl:
USA CHN RUS UKR POL BLR, capability ladder USA 10 / CHN 9 / RUS 7 / POL 6
/ UKR 5 / BLR 2), a synthetic gate fixture (mini-gate.pddl: two equal
peers and a minnow), and the toy problem. The data->ladder mapping and the
status thresholds are unit-tested directly.

The suite is the calibration ledger: facts the constants get wrong are
marked strict xfail, with the miscalibration they document in the reason,
so a retune that fixes a fact turns its xfail into a hard XPASS failure,
prompting the marker's removal. (The 2026-07 retune — milex-blended
ladder, the +1 deterrence margin, -1 sanction packages — cleared all
three original xfails; the suite is currently all-green.)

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

DOMAIN = SRC / "cameo-v7" / "domain.pddl"
TOY = SRC / "cameo-v7" / "problem.pddl"
FIXTURES = Path(__file__).resolve().parent / "fixtures"
REAL = FIXTURES / "problem-real-snapshot.pddl"
MINI = FIXTURES / "mini-gate.pddl"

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

    def holds(self, fluent, *objs):
        exp = self.task.fluent(fluent)(*self._args(objs))
        return self.state.get_value(exp).is_true()


@pytest.fixture
def real():
    return Probe(REAL)


@pytest.fixture
def mini():
    return Probe(MINI)


@pytest.fixture
def toy():
    return Probe(TOY)


# --- the data -> ladder mapping ----------------------------------------------

def test_ladder_pins_current_mapping():
    """Regression pin for the 2:1 milex:GDP log blend as it stands: a
    remap shows up here first, making its effect on every dyad
    reviewable."""
    econ = GdeltGrounder.economy
    assert [econ(c) for c in ("USA", "CHN", "RUS", "POL", "UKR", "BLR",
                              "KOR", "PRK")] == [10, 9, 7, 6, 5, 2, 6, 3]


def test_war_capability_ordering():
    """Size is not capability: the milex-weighted blend orders Russia
    above Poland and South Korea, so the deterrence gate no longer reads
    Poland's GDP as peer deterrence against Russia — extended deterrence
    must come from the alliance strand instead (see
    test_alliance_answers_where_bilateral_deterrence_fails)."""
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
    POL (6)."""
    assert real.can("attack", "russia", "poland", "poland-pop")


def test_arming_a_peer_deters(mini):
    """peera (6, mobilized) can surprise-attack its unarmed equal peer —
    but once peerb mobilizes (6 -> 5), the margin gate blocks:
    6 > 5 + 1 fails. Mobilizing costs a point, yet the defender's margin
    means arming can never make a country MORE attackable than staying
    unarmed. (Pre-margin, arming a peer was exactly what made it
    attackable — the self-defeat the original xfail documented.)"""
    assert mini.can("attack", "peera", "peerb", "peerb-pop")
    mini.do("mobilize", "peerb", "peera")
    assert not mini.can("attack", "peera", "peerb", "peerb-pop")


def test_superiority_gate_blocks_the_weak(mini):
    """minnow (3, mobilized) meets the attack floor but cannot touch a
    mobilized peer-tier defender (5): the margin gate holds."""
    mini.do("mobilize", "peerb", "minnow")
    assert not mini.can("attack", "minnow", "peerb", "peerb-pop")


def test_war_footing_is_fungible(mini):
    """Design decision, pinned: mobilize's adversary parameter is a
    license, not an aiming. peerb arms citing its standoff with peera —
    and that national war footing then carries an attack on minnow (a
    separate hostile dyad). Armies are not earmarked; the narration says
    'citing', not 'against'."""
    mini.do("mobilize", "peerb", "peera")            # licensed by peera
    assert mini.can("attack", "peerb", "minnow", "minnow-pop")


def test_minors_are_priced_out_of_initiating_war(real):
    """BLR (2) can just afford a war footing (2 -> 1) but then sits below
    the attack floor: minors defend and depend, they do not start wars."""
    real.do("mobilize", "belarus", "ukraine")
    assert real.economy("belarus") < ATTACK_FLOOR
    assert not real.can("attack", "belarus", "ukraine", "ukraine-pop")


def test_alliance_answers_where_bilateral_deterrence_fails(real):
    """Mobilized POL (6 -> 5) does not bilaterally deter RUS (7) — the
    milex ladder clears the margin — but the invasion activates the
    alliance: USA back-ally is immediately applicable. Extended
    deterrence lives in the alliance strand, not in Poland's economy."""
    real.do("mobilize", "poland", "russia")
    assert real.can("attack", "russia", "poland", "poland-pop")
    real.do("attack", "russia", "poland", "poland-pop")
    assert real.can("back-ally", "united-states", "russia", "poland")


def test_the_alliance_chain_reaches_war_entry(real):
    """The full escalation chain is generatable: RUS invades POL; USA
    back-allies (tense -> hostile), mobilizes, and join-war carries it
    into the war — no shared border or strike needed, and USA (9) clears
    the margin over war-drained RUS (5). Alliance is the third war-entry
    gate besides a border (attack) and strike range."""
    real.do("mobilize", "poland", "russia")
    real.do("attack", "russia", "poland", "poland-pop")
    real.do("back-ally", "united-states", "russia", "poland")
    real.do("mobilize", "united-states", "russia")
    assert real.can("join-war", "united-states", "russia", "poland", "russia-pop")


def test_minor_allies_fund_wars_they_cannot_join(real):
    """BLR (2) is allied to RUS and hostile with UKR, but a war footing
    (2 -> 1) leaves it below the war floor: direct entry into the
    standing RUS-UKR war is out of reach. It can still pay into the war
    chest — patrons fund, peers fight."""
    real.do("mobilize", "belarus", "ukraine")
    assert not real.can("join-war", "belarus", "ukraine", "russia", "ukraine-pop")
    assert real.can("provide-aid", "belarus", "russia")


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


def test_repeated_packages_do_not_disarm_a_major(real):
    """At -1 per fresh package (standing regimes are already priced into
    the grounded economies), even three rounds leave RUS (7 -> 4)
    mobilizable. Pre-retune this was the worst miscalibration: -2 per
    package disarmed a major in three events."""
    for _ in range(3):
        real.do("impose-sanctions", "poland", "russia", "russia-pop")
    assert real.economy("russia") >= MOBILIZE_FLOOR


def test_sanctions_can_disarm_a_minnow(real):
    """The documented strangle strategy at the right scale: a single
    fresh package pushes BLR (2) below every war floor — minnows
    strangle, majors stand."""
    real.do("impose-sanctions", "ukraine", "belarus", "belarus-pop")
    assert real.economy("belarus") < MOBILIZE_FLOOR


# --- two-track relations (v6) --------------------------------------------------

def test_two_track_expresses_the_us_china_dyad(real):
    """The limitation v6 exists to fix: US-China grounds as tense on the
    security ladder AND standing trade partners — a combination the v5
    single ladder flattened to just 'tense'."""
    assert real.holds("tense", "united-states", "china")
    assert real.holds("partners", "united-states", "china")


def test_partners_do_not_foreclose_politics(real):
    """RUS-CHN grounds as neutral + partners (the data-cooperative verdict
    folds to the tie), so revisionist Russia can still open a dispute with
    its own trade partner. Under v5 the dyad sat at 'cooperative', which
    blocked demand forever — economic friendship foreclosed politics."""
    assert real.holds("partners", "russia", "china")
    assert real.can("demand", "russia", "china")


def test_sanctions_sever_trade_ties(real):
    """Decoupling is an explicit event: Russia escalates against its
    partner China and cuts the tie — the split leaves a lasting mark in
    the end state. RUS-CHN carries a recorded dependence direction
    (Russia leans on China), so the severing goes through the v7
    sanction-supplier variant; the price it pays is pinned in the
    dependence-asymmetry section below."""
    real.do("demand", "russia", "china")
    real.do("threaten", "russia", "china")
    real.do("sanction-supplier", "russia", "china", "china-pop")
    assert not real.holds("partners", "russia", "china")


def test_war_severs_trade_ties(mini):
    """peera and peerb are hostile yet coupled (the US-China shape); open
    war collapses the trade relationship."""
    assert mini.holds("partners", "peera", "peerb")
    mini.do("attack", "peera", "peerb", "peerb-pop")
    assert not mini.holds("partners", "peera", "peerb")


def test_calm_futures_can_forge_ties(real):
    """The economic track has a positive move of its own: security-neutral
    POL-BLR partner up mutually — and the guard makes re-forging
    inadmissible, so ties are not filler."""
    real.do("forge-ties", "poland", "belarus")
    assert real.holds("partners", "poland", "belarus")
    assert not real.can("forge-ties", "poland", "belarus")


# --- sanction capacity (v7 weight gate) ------------------------------------------

def test_minnows_cannot_squeeze_majors_unprovoked(real):
    """Sanctions used to be the one power tool every country wielded
    equally — hostile BLR (2) could shave UKR (5) point-for-point.
    Initiating a package now needs the weight to squeeze (economy within
    2 below the target's): the standing UKR-BLR hostility is one-way
    sanctionable."""
    assert not real.can("impose-sanctions", "belarus", "ukraine", "ukraine-pop")
    assert real.can("impose-sanctions", "ukraine", "belarus", "belarus-pop")


def test_counter_sanctions_are_open_from_below(real):
    """Retaliation is answered behaviour, not initiation (Russia's 2014
    counter-embargo on a far larger EU): the moment UKR imposes on BLR,
    the same below-weight BLR package becomes applicable."""
    real.do("impose-sanctions", "ukraine", "belarus", "belarus-pop")
    assert real.can("impose-sanctions", "belarus", "ukraine", "ukraine-pop")


def test_weight_gate_does_not_block_dependence_leverage(real):
    """The severing variants are exempt from the capacity gate: RUS (7)
    lacks the weight to squeeze CHN (9) — 7 + 2 > 9 fails — yet
    sanction-supplier stays open. The tie is the leverage, not raw size;
    and self-harm needs no licence."""
    real.do("demand", "russia", "china")
    real.do("threaten", "russia", "china")
    assert real.can("sanction-supplier", "russia", "china", "china-pop")


# --- dependence asymmetry (v7) -------------------------------------------------

def test_dependence_table_is_strictly_one_directional():
    """The DEPENDENT table records who needs whom MORE: at most one
    direction per pair, by curation. A both-ways entry would be
    entanglement (the USA-CHN shape), which the table deliberately
    omits so that decoupling entangled peers stays symmetric pain."""
    deps = GdeltGrounder.DEPENDENT
    assert not {(b, a) for a, b in deps} & deps


def test_dominant_partner_strangles_a_dependent_alone(real):
    """Leverage: BLR (2) leans on RUS (7), so the severing is asymmetric —
    a single sanction-dependent package cuts BLR to 0, below every war
    floor, while RUS pays the ordinary imposer's point. Dependence lets
    one dominant partner do alone what strangling otherwise takes a
    coalition or a minnow target."""
    real.do("demand", "russia", "belarus")
    real.do("threaten", "russia", "belarus")
    real.do("sanction-dependent", "russia", "belarus", "belarus-pop")
    assert real.economy("belarus") < MOBILIZE_FLOOR
    assert real.economy("russia") == 6
    assert not real.holds("partners", "russia", "belarus")


def test_dependence_forces_the_cost_profile(real):
    """Mechanics guard: on a dependence-marked partner dyad the symmetric
    plain package is inapplicable — the asymmetric price is forced, not an
    option the solver may skip. (No conditional effects in the encoding,
    so the forcing lives in the split actions' guards.)"""
    real.do("demand", "russia", "belarus")
    real.do("threaten", "russia", "belarus")
    assert not real.can("impose-sanctions", "russia", "belarus", "belarus-pop")
    assert not real.can("sanction-supplier", "russia", "belarus", "belarus-pop")
    assert real.can("sanction-dependent", "russia", "belarus", "belarus-pop")


def test_sanctioning_your_supplier_costs_you_more(real):
    """Self-harm at a premium: RUS leans on CHN, so cutting that tie
    costs Russia 2 and China 1 — the imposer hurts more than the target,
    the mirror image of the leverage case."""
    real.do("demand", "russia", "china")
    real.do("threaten", "russia", "china")
    assert not real.can("sanction-dependent", "russia", "china", "china-pop")
    real.do("sanction-supplier", "russia", "china", "china-pop")
    assert real.economy("russia") == 5
    assert real.economy("china") == 8


def test_dependence_premium_prices_only_the_severing(real):
    """Once the tie is cut the asymmetry is spent: follow-up packages on
    the severed dyad fall back to the plain -1/-1 action, for whoever has
    the weight to impose one — China (8) answers at the plain price,
    while severing-drained Russia (5) is now below the capacity gate and
    cannot squeeze China further unprovoked."""
    real.do("demand", "russia", "china")
    real.do("threaten", "russia", "china")
    real.do("sanction-supplier", "russia", "china", "china-pop")
    assert not real.can("impose-sanctions", "russia", "china", "china-pop")
    real.do("impose-sanctions", "china", "russia", "russia-pop")
    assert real.economy("china") == 7
    assert real.economy("russia") == 4


def test_entangled_peers_pay_symmetrically(real):
    """The curation rule, pinned end to end: USA-CHN is stark dependence
    BOTH ways — entanglement, not asymmetry — so the dyad has no
    dependent entry and decoupling stays the symmetric plain package."""
    real.do("threaten", "united-states", "china")
    assert not real.can("sanction-dependent", "united-states", "china", "china-pop")
    assert not real.can("sanction-supplier", "united-states", "china", "china-pop")
    real.do("impose-sanctions", "united-states", "china", "china-pop")
    assert real.economy("united-states") == 9
    assert real.economy("china") == 8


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


# --- flip-flop damping (generation-level: exercises the solver) ---------------

def test_calm_futures_are_not_padded_with_flip_flops():
    """The flip-flop soft penalty keeps padding cycles (demand ->
    negotiate -> demand on the same dyad) out of class representatives.
    Generate the toy calm stratum and assert no dyad holds the same
    relation level in three separate episodes — one flare-and-settle arc
    is fine, oscillation is filler. (Deterministic: z3 on a fixed
    formula.) The slowest test in the suite: it runs the FBI planner."""
    from fbi_ext import init_fbi, ForbiddenBehaviorSMTPlanner

    init_fbi()
    fluents = ["tense", "hostile", "in-conflict", "partners"]
    task = PDDLReader().parse_problem(str(DOMAIN), str(TOY))
    dims = [["ss", {"fluents": fluents}],
            ["shape", {"require": [], "forbid": ["hostile", "in-conflict"],
                       "full_horizon": True, "no_vacuous_steps": True,
                       "justified": "outcome", "signature_fluents": fluents}]]
    planner = ForbiddenBehaviorSMTPlanner(task, dims, horizon_length=10,
                                          horizon_planning_mode=True)
    plans = planner.plan(2)
    assert plans, "calm stratum yielded no futures"

    levels = ["neutral", "tense", "hostile", "in-conflict", "partners"]
    countries = [o for o in task.all_objects if o.type.name == "country"]
    for plan in plans:
        with SequentialSimulator(task) as sim:
            state = sim.get_initial_state()
            states = [state]
            for ai in plan.actions:
                state = sim.apply(state, ai.action, ai.actual_parameters)
                states.append(state)
        for a, b in ((x, y) for i, x in enumerate(countries)
                     for y in countries[i + 1:]):
            for level in levels:
                exp = task.fluent(level)(a, b)
                truth = [s.get_value(exp).is_true() for s in states]
                episodes = sum(1 for t, held in enumerate(truth)
                               if held and (t == 0 or not truth[t - 1]))
                assert episodes <= 2, (
                    f"{level}({a}, {b}) held in {episodes} episodes — "
                    f"flip-flop padding survived: {[str(x) for x in plan.actions]}")
