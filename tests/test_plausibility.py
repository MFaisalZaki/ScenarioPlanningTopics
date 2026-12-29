"""
What a topic must not tell, whatever the backends agree on: sequences that make
no sense in the world the topic describes. Each was possible once.

The risks and the games are walked from their instances; cameo is judged one
action at a time, in any state of three countries (see `strategies.py`). A rule
says what may never happen, and beside it, where the world would be poorer for
it, what must stay possible.
"""

from dataclasses import replace
from itertools import combinations, permutations

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st

from nrr_topics import FileSource
from nrr_topics.geopolitics.cameo import DOCTRINE
from strategies import (
    BOTH_WAYS,
    COUNTRIES,
    RUNGS,
    cast,
    instances,
    moves,
    tellings,
    told,
    world_of,
)

walked = settings(max_examples=300)

# --- power_outage ------------------------------------------------------------

# too long a way to wait for: a region on a rota is cleared, and then cut off
# altogether by the one or the other
CLEARED_ON_A_ROTA = (
    "voltage_surge",
    "convene_cobr cabinet_office",
    "order_rota_disconnection cabinet_office ukpn south_east",
    "margin_recovers",
    "clear_reconnection neso ukpn south_east",
    "voltage_surge",
)
CUTS = (
    "automatic_disconnection south_east",
    "order_demand_control neso ukpn south_east",
)


@walked
@given(
    tellings(
        "power_outage",
        toward=(
            "voltage_surge",
            "automatic_disconnection",
            "order_demand_control",
            "order_rota_disconnection",
            "convene_cobr",
            "margin_recovers",
            "clear_reconnection",
            "reconnect_demand",
        ),
    )
)
@example(told("power_outage", "dev", *CLEARED_ON_A_ROTA, CUTS[0]))
@example(told("power_outage", "dev", *CLEARED_ON_A_ROTA, CUTS[1]))
def test_a_clearance_does_not_outlive_a_new_cut(telling):
    given_since = set()  # the regions cleared since they were last cut off
    for move in telling.moves:
        if move.name in ("automatic_disconnection", "order_demand_control"):
            given_since.discard(move.args[-1])
        elif move.name == "grid_collapses":
            given_since.clear()
        elif move.name == "clear_reconnection":
            given_since.add(move.args[-1])
        elif move.name == "reconnect_demand":
            assert move.args[-1] in given_since
        for region in telling.world.names("region"):
            assert region in given_since or not move.after("cleared", region)


# --- water_supply ------------------------------------------------------------

water = tellings(
    "water_supply",
    toward=(
        "contamination",
        "declare_major_incident",
        "evacuate",
        "rezone",
        "restore_zone",
        "bring_residents_back",
        "site_runs_dry",
        "tanker_to_site",
    ),
)


@walked
@given(water)
def test_nobody_drinks_the_water_of_an_evacuated_zone(telling):
    for move in telling.moves:
        for zone in telling.world.names("zone"):
            assert not (move.after("evacuated", zone) and move.after("exposed", zone))


@walked
@given(
    tellings(
        "water_supply",
        among=instances("water_supply", "going_home", "long_outage"),
        toward=(
            "contamination",
            "sample_water",
            "issue_boil_notice",
            "rezone",
            "bring_residents_back",
        ),
    )
)
def test_an_evacuated_zone_is_brought_back_only_to_running_taps(telling):
    for move in telling.moves:
        for zone in telling.world.names("zone"):
            if move.before("evacuated", zone) and not move.after("evacuated", zone):
                assert move.after("supply_ok", zone)
                assert not move.after("boil_notice", zone)
                assert not move.after("do_not_use", zone)


@walked
@given(water)
def test_the_tankers_leave_once_the_taps_are_back(telling):
    for move in telling.moves:
        if move.name in ("restore_zone", "rezone"):
            zone = move.args[-1]
            for site in telling.world.names("site"):
                if move.after("in_zone", site, zone):
                    dry = move.after("do_not_use", zone)
                    assert dry or not move.after("tankered", site)


# --- flooding ----------------------------------------------------------------


@walked
@given(
    tellings(
        "flooding",
        toward=("heavy_rain", "river_falls", "issue_warning", "issue_severe_warning"),
    )
)
def test_a_new_flood_peak_gets_new_warnings(telling):
    for move in telling.moves:
        for area in telling.world.names("area"):
            if move.name == "river_falls":
                assert not move.after("warned", area)
                assert not move.after("severe_warned", area)
        if move.name == "issue_warning" and move.after("river_record"):
            assert move.after.can("issue_severe_warning", *move.args)


# --- pandemic ----------------------------------------------------------------


@walked
@given(
    tellings(
        "pandemic",
        toward=(
            "importation",
            "identify_strain",
            "develop_vaccine",
            "order_vaccine",
            "run_trial",
            "variant_emerges",
            "authorise_vaccine",
        ),
    )
)
def test_an_updated_vaccine_needs_a_trial_if_none_was_authorised(telling):
    names = [move.name for move in telling.moves]
    if "authorise_vaccine" in names:
        before = names[: names.index("authorise_vaccine")]
        if "variant_emerges" in before:
            latest = before[::-1].index("variant_emerges")
            assert "run_trial" in before[len(before) - latest :]


@walked
@given(
    tellings(
        "pandemic",
        toward=(
            "identify_strain",
            "community_transmission",
            "impose_restrictions",
            "break_restrictions",
        ),
    )
)
def test_broken_restrictions_can_be_tightened(telling):
    for move in telling.moves:
        if move.name == "impose_restrictions":
            nation = move.args[-1]
            assert move.after("restrictions", nation)
            assert not move.after("mixing", nation)
        if move.name == "community_transmission" and move.after("strain_identified"):
            governments = telling.world.names("government")
            served = [g for g in governments if move.after("serves", g, *move.args)]
            for government in served:
                assert move.after.can("impose_restrictions", government, *move.args)


@walked
@given(
    tellings(
        "pandemic",
        toward=(
            "community_transmission",
            "hospital_surge",
            "close_schools",
            "cancel_electives",
            "demand_inquiry",
            "open_inquiry",
        ),
    )
)
def test_no_inquiry_opens_while_the_emergency_lasts(telling):
    for move in telling.moves:
        if move.name == "open_inquiry":
            nation = move.args[-1]
            assert not move.before("hospitals_overwhelmed", nation)
            assert not move.before("transmission_high", nation)
            assert not move.before("restrictions", nation)


# --- terrorism ---------------------------------------------------------------


@st.composite
def cells(draw):
    """An instance of terrorism, with up to two cells more."""
    instance = draw(instances("terrorism"))
    more = ["cell_x", "cell_y"][: draw(st.integers(0, 2))]
    objects = {**instance.objects, "cell": [*instance.objects["cell"], *more]}
    return replace(instance, objects=objects)


@walked
@given(
    tellings(
        "terrorism",
        among=cells(),
        toward=(
            "radicalisation",
            "advance_plot",
            "tip_off",
            "raise_threat_to_severe",
            "arrest",
            "lower_threat_level",
        ),
    )
)
def test_the_threat_level_stays_while_any_cell_is_a_threat(telling):
    for move in telling.moves:
        if move.name == "lower_threat_level":
            for cell in telling.world.names("cell"):
                assert not move.before("at_large", cell)
                known = move.before("detected", cell)
                assert not (known and move.before("plotting", cell))


@walked
@given(
    tellings(
        "terrorism",
        toward=(
            "radicalisation",
            "advance_plot",
            "attack",
            "evacuate",
            "lock_down",
            "send_armed_officers",
            "cordon_site",
        ),
    )
)
def test_a_cordon_does_not_end_an_attack_in_progress(telling):
    under_attack = set()
    for move in telling.moves:
        if move.name == "attack":
            under_attack.add(move.args[-1])
            assert not any(
                move.after.can("cordon_site", responder, move.args[-1])
                for responder in telling.world.names("responder")
            )
        elif move.name in ("evacuate", "lock_down", "send_armed_officers"):
            venue = move.args[-1]
            if venue in under_attack:
                assert any(
                    move.after.can("cordon_site", responder, venue)
                    for responder in telling.world.names("responder")
                )
            under_attack.discard(venue)
        elif move.name == "cordon_site":
            assert move.args[-1] not in under_attack


@walked
@given(
    tellings(
        "terrorism",
        toward=(
            "false_alarm",
            "serve_compliance_notice",
            "adopt_protection_plan",
            "lock_down",
            "tip_off",
            "arrest",
            "end_lockdown",
        ),
    )
)
def test_a_venue_ends_its_lockdown_once_the_attacker_is_caught(telling):
    for move in telling.moves:
        loose = [c for c in telling.world.names("cell") if move.after("at_large", c)]
        for operator in telling.world.names("operator"):
            for venue in telling.world.names("venue"):
                can_end = move.after.can("end_lockdown", operator, venue)
                if loose:
                    assert not can_end
                elif move.after("locked_down", venue):
                    runs = move.after("runs", operator, venue)
                    assert can_end == (runs and not move.after("casualties", venue))
        if move.name == "end_lockdown":
            assert not move.after("locked_down", move.args[-1])


# --- state_threats -----------------------------------------------------------

HOSTILE = (
    "recruit_proxies",
    "pre_position",
    "sabotage",
    "sabotage_by_proxy",
    "disrupt",
    "spread_disinformation",
)


@settings(max_examples=1000)
@given(
    tellings(
        "state_threats",
        toward=(
            "detain_ship",
            "arrest_proxies",
            "warn_privately",
            "pull_back",
            "attribute",
            *HOSTILE,
        ),
    )
)
def test_a_state_that_pulled_back_attacks_only_once_named(telling):
    bound = set()
    for move, following in zip(telling.moves, telling.following):
        if move.name == "pull_back":
            bound.add(move.args[0])
        elif move.name == "attribute":
            state = move.args[-1]
            if state in bound:  # it is free to hire again, as it always was
                assert move.after.can("recruit_proxies", state)
            bound.discard(state)
        attackers = {args[0] for name, *args in following if name in HOSTILE}
        assert not attackers & bound


# --- paper_walls_act1 --------------------------------------------------------

AT_THE_GATE = ("distribute jan ilona border", "family-arrives border marta")
ANSWERS = ("let-pass-family tomas ondra border", "detain-family tomas border")


@settings(max_examples=40)
@given(
    tellings(
        "paper_walls_act1",
        toward=("distribute", "family-arrives", "let-pass-family", "detain-family"),
        length=6,
    )
)
@example(told("paper_walls_act1", "leaflets", *AT_THE_GATE, ANSWERS[0]))
@example(told("paper_walls_act1", "leaflets", *AT_THE_GATE, ANSWERS[1]))
def test_a_family_leaves_the_gate_once_it_is_answered(telling):
    answered = set()
    for move in telling.moves:
        if move.name in ("let-pass-family", "detain-family"):
            answered.add(move.args[-1])
        for gate in answered:
            assert not move.after("family-at-gate", gate)


@st.composite
def reviews(draw):
    """An instance where the review may have admitted the daughter before."""
    instance = draw(instances("paper_walls_act1"))
    (daughter,) = instance.objects["daughter"]
    facts = [f"(admitted {daughter})", f"(under-observation {daughter})"]
    more = draw(st.lists(st.sampled_from(facts), unique=True))
    return replace(instance, init=list(dict.fromkeys([*instance.init, *more])))


@settings(max_examples=40)
@given(
    tellings(
        "paper_walls_act1",
        among=reviews(),
        toward=("review-convened", "review-admits", "review-defers", "review-refuses"),
        length=5,
    )
)
def test_a_refusal_or_a_deferral_ends_an_admission(telling):
    for move in telling.moves:
        if move.name in ("review-refuses", "review-defers"):
            assert not move.after("admitted", move.args[1])


# --- cameo -------------------------------------------------------------------


def stands_well(state, countries):
    """One rung for each pair, and the ties that hold both ways written so."""
    for a, b in permutations(countries, 2):
        assert sum(state(rung, a, b) for rung in RUNGS) == 1, (a, b)
    for a, b in combinations(countries, 2):
        for tie in (*RUNGS, *BOTH_WAYS):
            assert state(tie, a, b) == state(tie, b, a), (tie, a, b)


@pytest.mark.parametrize("name", FileSource().names("cameo"))
def test_a_pair_of_cameo_opens_on_one_rung(name):
    world = world_of(FileSource().instance("cameo", name))
    stands_well(world.opening, world.names("country"))


@settings(max_examples=1500)
@given(moves())
def test_every_action_of_cameo_leaves_each_pair_on_one_rung(move):
    stands_well(move.after, COUNTRIES)
    for constant, value in DOCTRINE.items():
        assert move.after(constant) == value


def shift(move, a, b):
    """The rungs of a pair around a move, as numbers."""
    return tuple(
        next(i for i, rung in enumerate(RUNGS) if state(rung, a, b))
        for state in (move.before, move.after)
    )


HOSTILITIES = (
    "demand",
    "press-demands",
    "divert",
    "threaten",
    "impose-sanctions",
    "counter-sanctions",
    "sanction-dependent",
    "sanction-supplier",
    "targeted-sanctions",
    "back-ally",
    "join-war",
    "attack",
    "strike",
)
OUTRAGES = (
    "attribute-attack",
    "break-truce",
    "expel-peacekeepers",
    "escort-shipping",
    "atrocity",
    "step-up-enrichment",
)
"""What ends a detente (cameo.pddl, "settling")."""


@settings(max_examples=1500)
@given(
    moves(*HOSTILITIES, facts_between=("detente",)) | moves(facts_between=("detente",))
)
def test_who_has_settled_in_cameo_neither_demands_nor_threatens_nor_attacks(move):
    for a, b in permutations(COUNTRIES, 2):
        if not move.before("detente", a, b):
            continue
        if move.name not in OUTRAGES:
            assert move.after("detente", a, b)
            was, now = shift(move, a, b)
            # relations may sour, but not to open hostility
            assert now <= max(was, RUNGS.index("tense"))
            assert move.before("demanded", a, b) or not move.after("demanded", a, b)
            # reforms rolled back bring sanctions back, detente or not
            if not move.before("rolled-back", b):
                assert move.before("sanctions", a, b) or not move.after(
                    "sanctions", a, b
                )


@settings(max_examples=1000)
@given(moves("break-truce", "join-war", "attack", "strike", "mobilize"))
def test_a_truce_of_cameo_is_reopened_only_by_an_army_massed_again(move):
    for a, b in combinations(COUNTRIES, 2):
        was, now = shift(move, a, b)
        war = RUNGS.index("in-conflict")
        if move.before("truce", a, b) and was < now == war:
            assert move.name == "break-truce"
            assert move.before("mobilized", *move.args[:2])
            assert not move.before("peacekeepers", a, b)
            assert not move.before("peacekeepers", b, a)


SETTLING = (
    "negotiate",
    "concede-demand",
    "sign-peace-treaty",
    "deescalate",
    "deescalate-relief",
)
COERCION = ("proxies", "energy-cut", "detained")


@settings(max_examples=1000)
@given(moves(*SETTLING))
def test_no_pair_of_cameo_settles_while_one_coerces_the_other(move):
    pair = move.args[:2]
    was, now = shift(move, *pair)
    assert now < was
    holds = COERCION if RUNGS[now] == "tense" else (*COERCION, "blockades", "occupies")
    for hold in holds:
        assert not move.after(hold, *pair), hold
        assert not move.after(hold, *pair[::-1]), hold


@settings(max_examples=400)
@given(moves(*SETTLING, facts_between=("truce",)))
def test_a_truce_of_cameo_ends_in_a_treaty(move):
    if RUNGS[shift(move, *move.args[:2])[1]] == "neutral":
        assert not move.after("truce", *move.args[:2])
        if move.before("truce", *move.args[:2]):
            assert move.name == "sign-peace-treaty"


@settings(max_examples=200)
@given(moves("atrocity"))
def test_an_atrocity_of_cameo_is_an_invaders_or_an_occupiers(move):
    who, where, people = move.args
    invader = move.before("in-conflict", who, where) and move.before(
        "initiated", who, where
    )
    occupier = move.before("occupies", who, where)
    assert occupier and move.before("insurgency", people, who) or invader


@settings(max_examples=200)
@given(
    moves(
        "withdraw",
        "withdraw-relief",
        facts_between=("in-conflict", "initiated", "mobilized", "adjacent"),
    )
)
def test_an_army_of_cameo_that_has_left_commits_no_atrocity(move):
    assert not move.after.can("atrocity", *move.args)


@settings(max_examples=100)
@given(moves("recover"))
def test_a_country_of_cameo_rebuilds_once_and_in_peace(move):
    (country,) = move.args
    others = [c for c in COUNTRIES if c != country]
    assert not any(move.before("in-conflict", country, c) for c in others)
    assert not move.after.can("recover", country)


@settings(max_examples=400)
@given(moves())
def test_what_a_country_of_cameo_has_rebuilt_stays_on_record(move):
    for country in COUNTRIES:
        assert move.after("recovering", country) or not move.before(
            "recovering", country
        )


@settings(max_examples=300)
@given(moves("join-war"))
def test_who_joins_the_defence_in_cameo_is_no_aggressor(move):
    joiner, enemy, ally, _ = move.args
    if move.before("initiated", enemy, ally):
        assert move.after("initiated", joiner, enemy) == move.before(
            "initiated", joiner, enemy
        )
    else:
        assert move.after("initiated", joiner, enemy)


@settings(max_examples=300)
@given(moves("step-up-enrichment"))
def test_a_broken_accord_of_cameo_brings_sanctions_back(move):
    country = move.args[0]
    for other in COUNTRIES:
        if other != country:
            assert not move.after("detente", country, other)
            if move.after("tense", other, country):
                assert move.after("sanctions", other, country) or move.after.can(
                    "targeted-sanctions", other, country, f"{country}-pop"
                )


@settings(max_examples=100)
@given(moves("swap-prisoners"))
def test_a_swap_of_prisoners_in_cameo_settles_nothing_else(move):
    before, after = move.before.values(), move.after.values()
    changed = {f.split("(")[0] for f in after if after[f] != before[f]}
    assert changed == {"detained", "economy"}


@settings(max_examples=200)
@given(moves("table-resolution"))
def test_cameo_drafts_no_resolution_without_a_council(move):
    world, _ = cast()
    assert any(move.before("council", body) for body in world.names("body"))


@settings(max_examples=200)
@given(moves("crackdown", "ease-repression", "impose-martial-law"))
def test_cameo_eases_no_repression_under_martial_law(move):
    country, people = move.args
    if move.name == "ease-repression":
        assert not move.before("martial-law", country)
    if move.after("martial-law", country):
        assert not move.after.can("ease-repression", country, people)
    elif move.name == "crackdown" and people == f"{country}-pop":
        rising = move.after("uprising", people, country)
        assert move.after.can("ease-repression", country, people) == (not rising)


def blockaded(state, country):
    return any(state("blockades", x, country) for x in COUNTRIES if x != country)


@settings(max_examples=1000)
@given(moves("deliver-relief", "fund-reconstruction"))
def test_nothing_reaches_a_blockaded_country_of_cameo_but_by_a_corridor(move):
    if move.name == "deliver-relief":
        country = move.args[-1]
        assert not blockaded(move.before, country) or move.before(
            "relief-access", country
        )
    else:
        assert not blockaded(move.before, move.args[1])


@settings(max_examples=200)
@given(moves("allow-relief"))
def test_a_corridor_in_cameo_lets_the_convoys_through(move):
    world, _ = cast()
    _, country, people = move.args
    for body in world.names("body"):
        can = move.after.can("deliver-relief", body, people, country)
        assert can == move.after("relief-agency", body)


@settings(max_examples=300)
@given(moves("fund-reconstruction"))
def test_a_donor_in_cameo_has_something_to_give(move):
    donor, country, _ = move.args
    assert move.after("economy", donor) >= 0
    assert move.before("economy", donor) > move.before("economy", country)


@settings(max_examples=300)
@given(moves("sign-nuclear-accord"))
def test_no_nuclear_accord_is_signed_in_open_war_in_cameo(move):
    assert not move.before("in-conflict", *move.args[:2])
