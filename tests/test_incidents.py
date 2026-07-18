"""Anchor tests for the cameo-v15 actions — the extension contract:
every new action gets a hand-built toy state that makes it tellable,
a force_beat pin, and assertions on its voice and its report lines.

The five v15 additions: summit (channels at neutral), concede-demand
(coercion's payoff below war), deescalate-relief (the yielder's
relief clears the grievance with the package), liberate (the
contested end of an occupation) and exploit-occupation (holding
ground pays — and may not end the story)."""

from conftest import (CAMEOScenarioGenerator, toy_task, set_pair,
                      force_beat, events)


def v15(**attrs):
    return toy_task(domain='cameo-v15', **attrs)


def solve(task, horizon=1, budget=20):
    return CAMEOScenarioGenerator.from_task(task, horizon=horizon).outcome(budget=budget)


def occupied_alden():
    """Borvia holds alden mid-war, its war chest empty: liberate's
    gate, read from the occupied side."""
    task = v15(report_changes=True)
    set_pair(task, 'neutral', 'alden', 'borvia', False)
    set_pair(task, 'in-conflict', 'alden', 'borvia')
    set_pair(task, 'occupies', 'borvia', 'alden', sym=False)
    set_pair(task, 'mobilized', 'alden', 'borvia', sym=False)
    task.set_initial_value(task.fluent('economy')(task.object('borvia')), 0)
    return task


def test_summit_opens_channels_at_neutral():
    task = v15(report_changes=True,
               extra_facts=force_beat(1, 'summit', 'alden', 'borvia'))
    outcome = solve(task)
    assert events(outcome) == [('summit', ('alden', 'borvia'))]
    assert 'Alden and Borvia meet at a summit' in outcome.narrate()
    assert ('gained', 'talks', 'alden', 'borvia') in outcome.changes


def test_summit_needs_closed_channels():
    # re-summiting a dyad whose channels stand changes nothing and
    # is not tellable
    task = v15(extra_facts=force_beat(1, 'summit', 'alden', 'borvia'))
    set_pair(task, 'talks', 'alden', 'borvia')
    assert solve(task) is None


def test_concede_demand_buys_peace_below_war():
    task = v15(report_changes=True,
               extra_facts=force_beat(1, 'concede_demand', 'alden', 'borvia'))
    set_pair(task, 'neutral', 'alden', 'borvia', False)
    set_pair(task, 'tense', 'alden', 'borvia')
    outcome = solve(task)
    assert events(outcome) == [('concede-demand', ('alden', 'borvia'))]
    assert "Alden concedes to Borvia's demands" in outcome.narrate()
    assert ('shift', 'alden', 'borvia', 'tense', 'neutral') in outcome.changes


def test_deescalate_relief_clears_the_grievance_with_the_package():
    task = v15(report_changes=True,
               extra_facts=force_beat(1, 'deescalate_relief',
                                      'alden', 'borvia'))
    set_pair(task, 'neutral', 'alden', 'borvia', False)
    set_pair(task, 'hostile', 'alden', 'borvia')
    set_pair(task, 'talks', 'alden', 'borvia')
    set_pair(task, 'sanctions', 'alden', 'borvia', sym=False)
    outcome = solve(task)
    assert events(outcome)[0][0] == 'deescalate-relief'
    assert 'lifts its sanctions' in outcome.narrate()
    assert ('shift', 'alden', 'borvia', 'hostile', 'tense') in outcome.changes
    assert ('lost', 'sanctions', 'alden', 'borvia') in outcome.changes
    assert ('dom-lost', 'discontent', 'borvia') in outcome.changes


def test_liberate_is_the_contested_end_of_an_occupation():
    task = occupied_alden()
    task.extra_facts = force_beat(1, 'liberate', 'alden', 'borvia')
    outcome = solve(task)
    assert events(outcome) == [('liberate', ('alden', 'borvia'))]
    assert "Alden's forces drive Borvia out" in outcome.narrate()
    assert ('lost', 'occupies', 'borvia', 'alden') in outcome.changes


def test_exploit_occupation_makes_holding_ground_pay():
    task = v15(extra_facts=force_beat(1, 'exploit_occupation',
                                      'alden', 'borvia'))
    set_pair(task, 'occupies', 'alden', 'borvia', sym=False)
    outcome = solve(task)
    assert events(outcome)[0][0] == 'exploit-occupation'
    assert 'tightens its grip on occupied Borvia' in outcome.narrate()


def test_threats_between_allies_need_the_break_first():
    # alden and cedra are allies: while the alliance stands, an open
    # threat between them is not tellable however tense they get...
    task = v15(extra_facts=force_beat(1, 'threaten', 'alden', 'cedra'))
    set_pair(task, 'neutral', 'alden', 'cedra', False)
    set_pair(task, 'tense', 'alden', 'cedra')
    assert solve(task) is None
    # ...the alliance must break first: renounce, then threaten
    task = v15(report_changes=True,
               extra_facts=force_beat(1, 'renounce_alliance',
                                      'alden', 'cedra')
               + force_beat(2, 'threaten', 'alden', 'cedra'))
    set_pair(task, 'neutral', 'alden', 'cedra', False)
    set_pair(task, 'tense', 'alden', 'cedra')
    outcome = solve(task, horizon=2)
    assert [e[0] for e in events(outcome)] == ['renounce-alliance',
                                               'threaten']
    assert ('lost', 'allied', 'alden', 'cedra') in outcome.changes
    assert ('shift', 'alden', 'cedra', 'tense', 'hostile') in outcome.changes


def test_standing_wars_carry_their_aggressor_of_record():
    # a war already running at the window's open: the dyad record's
    # verdict derives in-conflict, and the curated aggressor pair
    # seeds the (initiated ...) mark — so a bystander can condemn
    # the aggressor but never the invaded side
    war = (500, -187500, 30, 210, 5)     # the calibration week's
    record = {'min_events': 30,          # RUS-UKR-grade numbers
              'stats': {('ALDEN', 'BORVIA'): war},
              'aggressors': [('BORVIA', 'ALDEN')]}
    def grounded(condemned):
        task = v15(dyad_record=dict(record),
                   extra_facts=force_beat(1, 'condemn_aggression',
                                          'cedra', condemned))
        set_pair(task, 'neutral', 'alden', 'borvia', False)
        return task
    assert solve(grounded('alden')) is None          # the invaded side
    outcome = solve(grounded('borvia'))              # the aggressor
    assert events(outcome)[0][0] == 'condemn-aggression'
    # ...and the aggressor's own ally may not condemn it either
    # (alliance friction): ally cedra to borvia and the condemnation
    # is out
    allied_task = grounded('borvia')
    set_pair(allied_task, 'allied', 'cedra', 'borvia')
    assert solve(allied_task) is None


def test_no_pacts_mid_dispute():
    # borvia and cedra, trade partners both menaced by alden, may
    # seal an alliance...
    def menaced(tense=False):
        task = v15()
        for c in ('borvia', 'cedra'):
            set_pair(task, 'neutral', c, 'alden', False)
            set_pair(task, 'hostile', c, 'alden')
        set_pair(task, 'partners', 'borvia', 'cedra')
        if tense:
            set_pair(task, 'neutral', 'borvia', 'cedra', False)
            set_pair(task, 'tense', 'borvia', 'cedra')
        task.extra_facts = force_beat(1, 'form_alliance',
                                      'borvia', 'cedra')
        return task
    outcome = solve(menaced())
    assert events(outcome)[0][0] == 'form-alliance'
    # ...but not while their own dyad is in an active dispute — the
    # partners disjunct no longer smuggles a tense pair through
    assert solve(menaced(tense=True)) is None


def test_alliances_have_dwell():
    # an alliance formed this window cannot be walked out of this
    # window: form -> demand (the dyad sours) -> renounce is out...
    task = v15()
    for c in ('borvia', 'cedra'):
        set_pair(task, 'neutral', c, 'alden', False)
        set_pair(task, 'hostile', c, 'alden')
    task.extra_facts = (force_beat(1, 'form_alliance', 'borvia', 'cedra')
                        + force_beat(2, 'demand', 'borvia', 'cedra')
                        + force_beat(3, 'renounce_alliance',
                                     'borvia', 'cedra'))
    assert solve(task, horizon=3) is None
    # ...a STANDING alliance still renounces freely once the dyad
    # sours: the renunciation arc of pre-window pacts is untouched
    task = v15()
    set_pair(task, 'allied', 'borvia', 'cedra')
    task.extra_facts = (force_beat(1, 'demand', 'borvia', 'cedra')
                        + force_beat(2, 'renounce_alliance',
                                     'borvia', 'cedra'))
    outcome = solve(task, horizon=2)
    assert [e[0] for e in events(outcome)] == ['demand',
                                               'renounce-alliance']


def test_arming_runs_down_the_economy_gradient():
    # alden (8) and cedra (3) are allies, both hostile with borvia:
    # the patron may arm the client...
    def hostile_world():
        task = v15()
        for c in ('alden', 'cedra'):
            set_pair(task, 'neutral', c, 'borvia', False)
            set_pair(task, 'hostile', c, 'borvia')
        return task
    task = hostile_world()
    task.extra_facts = force_beat(1, 'arm_ally', 'alden', 'cedra')
    outcome = solve(task)
    assert events(outcome) == [('arm-ally', ('alden', 'cedra', 'borvia'))]
    assert 'Alden arms Cedra against Borvia' in outcome.narrate()
    # ...the client may not arm the patron
    task = hostile_world()
    task.extra_facts = force_beat(1, 'arm_ally', 'cedra', 'alden')
    assert solve(task) is None


def test_landmarks_decide_what_may_rest_early():
    # a one-beat liberation may leave the rest of the window quiet —
    # liberate is a resting point...
    task = occupied_alden()
    task.extra_facts = (force_beat(1, 'liberate', 'alden', 'borvia')
                        + [':- acted(2).'])
    assert solve(task, horizon=2) is not None
    # ...the occupier's squeeze is not: a story may not stop on it
    task = v15(extra_facts=force_beat(1, 'exploit_occupation',
                                      'alden', 'borvia')
               + [':- acted(2).'])
    set_pair(task, 'occupies', 'alden', 'borvia', sym=False)
    assert solve(task, horizon=2) is None
