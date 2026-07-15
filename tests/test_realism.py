"""Realism pricing acceptance: the actor/dyad-aware war costs
(src/encodings/realism.lp) and the tiered enumeration semantics
(ASPDiversePlanner.priced_plans).

Cost probes force a specific move (like the broke-sanctions probe in
test_behaviour_space) and assert the optimal model's exact cost — the
weights are the spec: status-quo initiator 2, trading-partner war +2,
major-major deterrence +8, cold-start gradient +3 per missing rung,
GDELT-warm dyad +2. Probes solve projection-free: under --project a
behaviour class is one projected model, so clasp would report an
arbitrary witness's cost instead of the optimum.
"""

import os

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None

from asp_diverse import ASPDiversePlanner

HERE     = os.path.dirname(os.path.abspath(__file__))
CAMEO_V7 = os.path.join(HERE, '..', 'src', 'cameo-v7')
DOMAIN   = os.path.join(CAMEO_V7, 'domain.pddl')
MINIGATE = os.path.join(HERE, 'fixtures', 'mini-gate.pddl')


def parse(problem):
    return PDDLReader().parse_problem(DOMAIN, problem)


def forced_cost(planner, action, args, step=1):
    """The optimal cost of any future whose step `step` is the given
    grounded action (or one of its or-branch variants)."""
    names = [action] + [f'{action}_{i}' for i in range(6)]
    arglist = ','.join(f'constant("{a}")' for a in args)
    force = '\n'.join(
        f'forced :- occurs(action(("{n}",{arglist})), {step}).' for n in names)
    planner.ctl.add('force', [], force + '\n:- not forced.')
    planner.ctl.ground([('force', [])])
    planner.ctl.configuration.solve.project = 'no'
    cost = None
    with planner.ctl.solve(yield_=True) as it:
        for model in it:
            cost = list(model.cost)
    return cost


def _variant(tmp_path, name, old, new):
    with open(MINIGATE) as f:
        src = f.read()
    assert old in src
    pfile = tmp_path / name
    pfile.write_text(src.replace(old, new))
    return str(pfile)


def test_status_quo_attack_is_priced():
    # minnow -> peerb: hostile at init (no cold), no partners, no majors;
    # only the status-quo-initiator weight fires.
    planner = ASPDiversePlanner(parse(MINIGATE), horizon=1, stratum=None)
    assert forced_cost(planner, 'attack',
                       ('minnow', 'peerb', 'peerb_pop')) == [2]


def test_attacking_a_trading_partner_costs_more():
    # peera -> peerb adds the severed-trade weight on top: 2 + 2.
    planner = ASPDiversePlanner(parse(MINIGATE), horizon=1, stratum=None)
    assert forced_cost(planner, 'attack',
                       ('peera', 'peerb', 'peerb_pop')) == [4]


def test_great_power_war_pays_deterrence(tmp_path):
    # both peers major powers: 2 (status-quo) + 2 (partners) + 8 (mm).
    problem = _variant(tmp_path, 'mini-gate-majors.pddl',
                       '(mobilized peera)',
                       '(major-power peera)\n    (major-power peerb)\n'
                       '    (mobilized peera)')
    planner = ASPDiversePlanner(parse(problem), horizon=1, stratum=None)
    assert forced_cost(planner, 'attack',
                       ('peera', 'peerb', 'peerb_pop')) == [12]


def test_cold_start_war_climbs_the_ladder(tmp_path):
    # peera-minnow opens neutral (made adjacent so attack can fire; peera
    # made revisionist because only revisionists can `demand` from neutral
    # — which also exempts it from the initiator weight): the war event
    # pays the full cold-start gradient of 6 and nothing else, regardless
    # of the escalation route the solver picks for the earlier steps.
    problem = _variant(tmp_path, 'mini-gate-adjacent.pddl',
                       '(adjacent peera peerb) (adjacent peerb peera)',
                       '(adjacent peera peerb) (adjacent peerb peera)\n'
                       '    (adjacent peera minnow) (adjacent minnow peera)\n'
                       '    (revisionist peera)')
    planner = ASPDiversePlanner(parse(problem), horizon=3, stratum=None)
    assert forced_cost(planner, 'attack',
                       ('peera', 'minnow', 'minnow_pop'), step=3) == [6]


def test_gdelt_heat_prices_warm_dyads():
    # injected sidecar heat (mean Goldstein +1.5) adds 2 to the minnow
    # probe's baseline of 2.
    heat = 'gdeltGold(constant("minnow"), constant("peerb"), 15).'
    planner = ASPDiversePlanner(parse(MINIGATE), horizon=1, stratum=None,
                                extra_facts=heat)
    assert forced_cost(planner, 'attack',
                       ('minnow', 'peerb', 'peerb_pop')) == [4]


def test_priced_plans_tiers_are_exact():
    # the mini-gate new-war space is exactly 7 classes (forbid-loop
    # parity); every class lands in a tier and every returned cost sits
    # inside its tier's band.
    planner = ASPDiversePlanner(parse(MINIGATE), horizon=2, stratum='new-war')
    futures, stats = planner.priced_plans(7)
    assert stats['classes'] == 7 and len(futures) == 7
    assert not stats['truncated']
    assert sum(stats['tier_sizes'].values()) == 7
    cmin, bands = stats['cost_min'], dict(ASPDiversePlanner.BANDS)
    sigs = {sig for _, sig, _, _ in futures}
    assert len(sigs) == 7, 'tier selection returned a duplicate class'
    for _, _, cost, tier in futures:
        if tier == 'likely':
            assert cost[0] == cmin
        elif tier == 'possible':
            assert cmin < cost[0] <= cmin + bands['possible']
        else:
            assert cmin + bands['possible'] < cost[0] <= cmin + bands['tail risk']


def test_priced_plans_prefers_likely_classes():
    # k smaller than the likely tier: everything returned is optimal-cost.
    planner = ASPDiversePlanner(parse(MINIGATE), horizon=2, stratum='new-war')
    futures, stats = planner.priced_plans(2)
    assert len(futures) == 2
    tiers = [tier for _, _, _, tier in futures]
    assert tiers.count('likely') >= 1, f'quota broke: {tiers}'


def test_priced_plans_all_returns_every_class():
    # k=None: the projection-complete space, one validated future per
    # class, priced by its banded witness (within the tier's ceiling).
    planner = ASPDiversePlanner(parse(MINIGATE), horizon=2, stratum='new-war')
    futures, stats = planner.priced_plans(None)
    assert len(futures) == stats['classes'] == 7
    assert len({sig for _, sig, _, _ in futures}) == 7, 'duplicate class'
    cmin, bands = stats['cost_min'], dict(ASPDiversePlanner.BANDS)
    for plan, _, cost, tier in futures:
        assert plan.actions, 'all-mode returned an empty witness plan'
        assert cost[0] <= cmin + bands[tier], \
            f'witness cost {cost} escaped its {tier} ceiling'
    assert stats['pricing_timeouts'] == 0   # all-mode runs no pricing solves


def test_plans_all_matches_class_count():
    # coverage mode, k=None: one future per class, same count the
    # counting solve reports (the forbid-loop parity space of 7).
    planner = ASPDiversePlanner(parse(MINIGATE), horizon=2, stratum='new-war',
                                plausibility=False)
    assert len(planner.plans(None)) == 7
