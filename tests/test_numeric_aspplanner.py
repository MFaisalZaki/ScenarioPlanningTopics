"""Phase 1 acceptance: ASPPlanner solves the numeric cameo-v7 domain.

Probes the economy strand end-to-end through the ASP encoding — numeric
preconditions (mobilize floor, deterrence margin, sanction capacity),
constant-delta effects, and UP-validator agreement (ASPPlanner validates
every returned plan, so a non-empty result is a validator-approved plan).
UNSAT probes run at a fixed horizon so unreachability terminates; horizons
are chosen tight enough that no legitimate longer route exists (e.g. the
deterrence probe stops at 2 because at 3 a patron *can* aid the attacker
over the margin — that is the domain working, not a leak).
"""

import os

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None

from aspplanner.asp_planner import ASPPlanner

HERE     = os.path.dirname(os.path.abspath(__file__))
CAMEO_V7 = os.path.join(HERE, '..', 'src', 'cameo-v7')
FIXTURES = os.path.join(HERE, 'fixtures')
DOMAIN   = os.path.join(CAMEO_V7, 'domain.pddl')


def parse(domain, problem):
    return PDDLReader().parse_problem(domain, problem)


def goal(task, fluent, *objects):
    task.add_goal(task.fluent(fluent)(*[task.object(o) for o in objects]))
    return task


def names(plan):
    return [ai.action.name for ai in plan.actions]


def test_boolean_regression_still_solves():
    task = parse(os.path.join(FIXTURES, 'cameo-boolean', 'domain.pddl'),
                 os.path.join(FIXTURES, 'cameo-boolean', 'problem.pddl'))
    goal(task, 'in-conflict', 'alden', 'borvia')
    plan = ASPPlanner(task, 'seq').plan(max_horizon=6)
    assert plan.actions, 'boolean path regressed: no plan found'


def test_numeric_toy_escalation_validates():
    task = parse(DOMAIN, os.path.join(CAMEO_V7, 'problem.pddl'))
    goal(task, 'in-conflict', 'alden', 'borvia')
    planner = ASPPlanner(task, 'seq')
    plan = planner.plan(max_horizon=6)
    assert plan.actions, f'no validated plan on the numeric toy: {planner.logs}'
    assert any('mobilize' in n for n in names(plan)), \
        'war without mobilization: the numeric gate chain was bypassed'


def test_surprise_attack_is_legal_at_horizon_one():
    task = parse(DOMAIN, os.path.join(FIXTURES, 'mini-gate.pddl'))
    goal(task, 'in-conflict', 'peera', 'peerb')
    plan = ASPPlanner(task, 'seq').plan(horizon=1)
    assert plan.actions, 'surprise branch (unmobilized defender) should admit attack'


def _mobilized_variant(tmp_path, strip_partners):
    """mini-gate with peerb also mobilized (so the surprise branch closes);
    optionally with the peera-peerb trade tie severed. With the tie intact
    the deterrence probe at horizon 2 is legitimately beaten: peerb can
    provide-aid to mobilized peera (partners tap), moving the margin to
    7 > 5+1 — the ASP planner found this and the UP validator confirmed it,
    so the UNSAT probe must close the aid tap first."""
    with open(os.path.join(FIXTURES, 'mini-gate.pddl')) as f:
        src = f.read()
    variant = src.replace('(mobilized peera)',
                          '(mobilized peera)\n    (mobilized peerb)')
    assert variant != src
    if strip_partners:
        variant = variant.replace('(partners peera peerb) (partners peerb peera)', '')
        assert '(partners' not in variant
    pfile = tmp_path / 'mini-gate-mobilized.pddl'
    pfile.write_text(variant)
    return str(pfile)


def test_deterrence_blocks_attacking_mobilized_peer(tmp_path):
    # Horizon 1 only: at 2+ the domain legitimately routes around the margin
    # (partner aid tops up the attacker; a side-war's attrition drags the
    # defender below it — both found by the planner and validator-approved).
    task = parse(DOMAIN, _mobilized_variant(tmp_path, strip_partners=True))
    goal(task, 'in-conflict', 'peera', 'peerb')
    plan = ASPPlanner(task, 'seq').plan(horizon=1)
    assert not plan.actions, \
        f'deterrence margin violated at horizon 1: {names(plan)}'


def test_partner_aid_can_fund_an_attacker_over_the_margin(tmp_path):
    task = parse(DOMAIN, _mobilized_variant(tmp_path, strip_partners=False))
    goal(task, 'in-conflict', 'peera', 'peerb')
    plan = ASPPlanner(task, 'seq').plan(horizon=2)
    # Plans are stated in the ORIGINAL problem's vocabulary (hyphenated PDDL
    # names), not the planner's renamed internal one.
    assert plan.actions and any('provide-aid' in n for n in names(plan)), \
        f'expected the aid-funded attack route, got: {names(plan)}'


def test_sanction_capacity_gates_initiation_but_not_retaliation():
    task = parse(DOMAIN, os.path.join(FIXTURES, 'mini-gate.pddl'))
    goal(task, 'sanctions', 'minnow', 'peerb')
    blocked = ASPPlanner(task, 'seq').plan(horizon=1)
    assert not blocked.actions, \
        'a minnow initiated sanctions on a peer above its weight class'
    answered = ASPPlanner(task, 'seq').plan(horizon=2)
    assert answered.actions, \
        'retaliation exemption failed: answering a standing package should be reachable'
