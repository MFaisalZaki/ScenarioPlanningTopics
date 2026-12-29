"""
What a topic must not tell, whatever the backends agree on: sequences that make
no sense in the world the topic describes. Each was possible once.
"""

from dataclasses import replace

import pytest
from unified_planning.engines import UPSequentialSimulator

from nrr_topics import TOPICS
from nrr_topics.sources import FileSource


def play(key, name, steps, add=(), drop=(), objects=None):
    """Plays `steps`, "action arg ...", on an instance with some opening facts
    changed. Returns the step that cannot happen (None if all can), counted
    from 1, and a reader of the state reached: ``holds("shed south_east")``."""
    instance = FileSource().instance(key, name)
    assert set(drop) <= set(instance.init)
    init = [fact for fact in instance.init if fact not in drop] + list(add)
    instance = replace(
        instance, init=init, objects={**instance.objects, **(objects or {})}
    )
    problem, _ = TOPICS[key]().problem(instance)
    # some distances and numbers of a PDDL world are left undefined
    simulator = UPSequentialSimulator(problem, error_on_failed_checks=False)
    state, blocked = simulator.get_initial_state(), None
    for i, step in enumerate(steps, 1):
        action, *args = step.split()
        args = [problem.object(a) for a in args]
        if not simulator.is_applicable(state, problem.action(action), args):
            blocked = i
            break
        state = simulator.apply(state, problem.action(action), args)

    def holds(atom):
        fluent, *args = atom.split()
        expression = problem.fluent(fluent)(*[problem.object(a) for a in args])
        return state.get_value(expression).constant_value()

    return blocked, holds


def test_a_clearance_does_not_outlive_a_new_cut():
    told = [
        "voltage_surge",
        "convene_cobr cabinet_office",
        "order_rota_disconnection cabinet_office ukpn south_east",
        "margin_recovers",
        "clear_reconnection neso ukpn south_east",
        "voltage_surge",
        "automatic_disconnection south_east",
        "margin_recovers",
    ]
    again = "clear_reconnection neso ukpn south_east"
    back = "reconnect_demand ukpn south_east"
    assert play("power_outage", "dev", [*told, back])[0] == len(told) + 1
    assert play("power_outage", "dev", [*told, again, back])[0] is None


def test_nobody_drinks_the_water_of_an_evacuated_zone():
    told = [
        "contamination suburb",
        "declare_major_incident lrf city",
        "evacuate lrf city",
        "rezone water_co suburb city",
    ]
    blocked, holds = play("water_supply", "long_outage", told)
    assert blocked is None
    assert not holds("safe city") and not holds("exposed city")


def test_an_evacuated_zone_is_brought_back_only_to_running_taps():
    home = "bring_residents_back lrf city"
    assert play("water_supply", "going_home", [home])[0] == 1
    told = ["rezone water_co suburb city", home]
    blocked, holds = play("water_supply", "going_home", told)
    assert blocked is None and not holds("evacuated city")


def test_the_tankers_leave_once_the_taps_are_back():
    told = [
        "main_burst town",
        "site_runs_dry hospital town",
        "tanker_to_site water_co hospital town",
    ]
    assert play("water_supply", "dev", told)[1]("tankered hospital")
    told.append("restore_zone water_co town")
    assert not play("water_supply", "dev", told)[1]("tankered hospital")


def test_a_new_flood_peak_gets_a_new_severe_warning():
    warn = "issue_warning environment_agency city_centre"
    severe = "issue_severe_warning environment_agency city_centre"
    told = [severe, "river_falls", "heavy_rain", warn, severe]
    assert play("flooding", "record_peak", told)[0] is None


def test_an_updated_vaccine_needs_a_trial_if_none_was_authorised():
    told = [
        "order_vaccine uk_government",
        "run_trial vaccine_developer england",
        "variant_emerges england",
        "identify_strain ukhsa england",
        "develop_vaccine vaccine_developer",
        "authorise_vaccine mhra",
    ]
    assert play("pandemic", "first_wave", told)[0] == 6
    told.insert(5, "run_trial vaccine_developer england")
    assert play("pandemic", "first_wave", told)[0] is None


def test_broken_restrictions_can_be_tightened():
    impose = "impose_restrictions uk_government england"
    told = [
        "community_transmission england",
        impose,
        "break_restrictions england",
        "community_transmission england",
        impose,
    ]
    blocked, holds = play("pandemic", "first_wave", told)
    assert blocked is None and not holds("mixing england")


def test_no_inquiry_opens_while_hospitals_are_overwhelmed():
    told = [
        "community_transmission england",
        "hospital_surge england",
        "close_schools uk_government england",
        "demand_inquiry england",
        "open_inquiry uk_government england",
    ]
    assert play("pandemic", "first_wave", told)[0] == 5
    told.insert(4, "cancel_electives nhs_england england")
    assert play("pandemic", "first_wave", told)[0] is None


def test_the_threat_level_stays_while_another_cell_is_a_threat():
    told = [
        "radicalisation cell_a",
        "advance_plot cell_a",
        "tip_off cell_a",
        "raise_threat_to_severe jtac cell_a",
        "radicalisation cell_b",
        "advance_plot cell_b",
        "tip_off cell_b",
        "arrest ct_police cell_a",
        "lower_threat_level jtac cell_a",
    ]
    cells = {"cell": ["cell_a", "cell_b"]}
    assert play("terrorism", "dev", told, objects=cells)[0] == 9
    told.insert(8, "arrest ct_police cell_b")
    assert play("terrorism", "dev", told, objects=cells)[0] is None


def test_a_cordon_does_not_end_an_attack_in_progress():
    attack = ["radicalisation cell_a", "advance_plot cell_a", "attack cell_a arena"]
    cordon = "cordon_site ct_police arena"
    officers = "send_armed_officers ct_police arena"
    evacuated = "evacuate arena_operator arena"
    assert play("terrorism", "dev", [*attack, cordon])[0] == 4
    assert play("terrorism", "dev", [*attack, officers, cordon])[0] is None
    assert play("terrorism", "dev", [*attack, evacuated, cordon])[0] is None


def test_a_venue_ends_its_lockdown_once_the_attacker_is_caught():
    told = ["false_alarm station", "lock_down station_operator station"]
    end = "end_lockdown station_operator station"
    caught = ["tip_off cell_a", "arrest ct_police cell_a"]
    assert play("terrorism", "night_of_attack", [*told, end])[0] == 3
    blocked, holds = play("terrorism", "night_of_attack", [*caught, *told, end])
    assert blocked is None and not holds("locked_down station")


def test_a_state_that_pulled_back_attacks_only_once_named():
    told = [
        "detain_ship uk_government hostile_state",
        "warn_privately uk_government hostile_state",
        "pull_back hostile_state uk_government",
    ]
    attack = "sabotage hostile_state power_interconnector"
    name = "attribute uk_government hostile_state"
    assert play("state_threats", "cable_standoff", [*told, attack])[0] == 4
    assert play("state_threats", "cable_standoff", [*told, name, attack])[0] is None


@pytest.mark.parametrize(
    "answer", ["let-pass-family tomas ondra border", "detain-family tomas border"]
)
def test_a_family_leaves_the_gate_once_it_is_answered(answer):
    told = ["distribute jan ilona border", "family-arrives border marta", answer]
    blocked, holds = play("paper_walls_act1", "leaflets", told)
    assert blocked is None and not holds("family-at-gate border")
    again = [*told, "family-arrives border marta"]
    assert play("paper_walls_act1", "leaflets", again)[0] == 4


def test_a_refusal_ends_an_admission():
    facts = ["(admitted ilona)", "(under-observation ilona)"]
    told = ["review-refuses rybar ilona"]
    blocked, holds = play("paper_walls_act1", "review_week", told, add=facts)
    assert blocked is None
    assert holds("review-refused ilona") and not holds("admitted ilona")


def test_who_joins_the_defence_in_cameo_is_no_aggressor():
    told = ["mobilize cyra aterra", "join-war cyra aterra borel aterra-pop"]
    draft = "table-resolution aterra cyra"
    blocked, holds = play("cameo", "allied_war", told)
    assert blocked is None and not holds("initiated cyra aterra")
    assert play("cameo", "allied_war", [*told, draft])[0] == 3


def test_a_donor_in_cameo_has_something_to_give():
    fund = ["fund-reconstruction cyra borel borel-pop"]
    drop = ["(= (economy cyra) 8)", "(= (economy borel) 2)", "(blockades aterra borel)"]
    broke = ["(= (economy cyra) 0)", "(= (economy borel) -1)"]
    assert play("cameo", "uneasy_truce", fund, add=broke, drop=drop)[0] == 1
    assert play("cameo", "uneasy_truce", fund, drop=drop[2:])[0] is None


def test_no_nuclear_accord_is_signed_in_open_war_in_cameo():
    told = [
        "step-up-enrichment iran united-states",
        "admit-inspectors iran",
        "mobilize united-states iran",
        "strike united-states iran iran-pop",
        "mediate-conflict china united-states iran",
        "sign-nuclear-accord united-states iran iran-pop",
    ]
    assert play("cameo", "dev", told)[0] == 6
