"""cameo-v8 acceptance: the de-escalation package (demobilize, recover,
lift-sanctions) — reachability through the ASP planner, the
plausibility charges for the against-type cases, and the mobilization
flip-flop damping. Cost probes in the test_realism style: force the
moves, assert the optimal model's exact cost. All other suites keep
running on the frozen v7 domain."""

import os

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None

from asp_diverse import ASPDiversePlanner

HERE     = os.path.dirname(os.path.abspath(__file__))
DOMAIN   = os.path.join(HERE, '..', 'src', 'cameo-v8', 'domain.pddl')
MINIGATE = os.path.join(HERE, 'fixtures', 'mini-gate.pddl')


def parse(problem=MINIGATE):
    return PDDLReader().parse_problem(DOMAIN, problem)


def forced_seq_cost(planner, moves):
    rules = []
    for j, (action, args, step) in enumerate(moves):
        names = [action] + [f'{action}_{i}' for i in range(6)]
        arglist = ','.join(f'constant("{a}")' for a in args)
        rules += [f'forced{j} :- occurs(action(("{n}",{arglist})), {step}).'
                  for n in names]
        rules.append(f':- not forced{j}.')
    planner.ctl.add('force', [], '\n'.join(rules))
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


def test_peacetime_stand_down_is_free():
    # minnow is mobilized and hostile but not AT WAR: standing down is a
    # legal, unpriced move — v7 had no way off the war footing at all.
    planner = ASPDiversePlanner(parse(), horizon=1, stratum=None)
    assert forced_seq_cost(planner, [
        ('demobilize', ('minnow',), 1)]) == [0]


def test_stand_down_under_fire_is_priced():
    # minnow attacks (status-quo 2), then drops its war footing with the
    # war still live: +3.
    planner = ASPDiversePlanner(parse(), horizon=2, stratum=None)
    assert forced_seq_cost(planner, [
        ('attack', ('minnow', 'peerb', 'peerb_pop'), 1),
        ('demobilize', ('minnow',), 2)]) == [5]


def test_peacetime_recovery_is_free():
    # peerb is unmobilized and at peace: rebuilding costs nothing.
    planner = ASPDiversePlanner(parse(), horizon=1, stratum=None)
    assert forced_seq_cost(planner, [('recover', ('peerb',), 1)]) == [0]


def test_rebuilding_under_fire_is_priced():
    # peerb is attacked (unmobilized, so at war without a war footing)
    # and rebuilds under bombardment: attack's 2 + rebuild-under-fire 2.
    planner = ASPDiversePlanner(parse(), horizon=2, stratum=None)
    assert forced_seq_cost(planner, [
        ('attack', ('minnow', 'peerb', 'peerb_pop'), 1),
        ('recover', ('peerb',), 2)]) == [4]


def test_lift_sanctions_needs_a_cooled_dyad(tmp_path):
    # a standing package on the neutral minnow-peera dyad lifts freely;
    # v7 had no imposer-side relief at all.
    problem = _variant(tmp_path, 'mini-gate-sanctions.pddl',
                       '(mobilized peera)',
                       '(sanctions minnow peera)\n    (mobilized peera)')
    planner = ASPDiversePlanner(parse(problem), horizon=1, stratum=None)
    assert forced_seq_cost(planner, [
        ('lift_sanctions', ('minnow', 'peera'), 1)]) == [0]
    # on the hostile minnow-peerb dyad the action does not even ground
    planner = ASPDiversePlanner(parse(problem), horizon=1, stratum=None)
    assert forced_seq_cost(planner, [
        ('lift_sanctions', ('minnow', 'peerb'), 1)]) is None


def test_remobilization_is_a_flip_flop_lap():
    # stand down, rebuild (which reads the stand-down), re-arm: the
    # re-entry to the mobilized posture pays the flip-flop 1.
    planner = ASPDiversePlanner(parse(), horizon=3, stratum=None)
    assert forced_seq_cost(planner, [
        ('demobilize', ('minnow',), 1),
        ('recover', ('minnow',), 2),
        ('mobilize', ('minnow', 'peerb'), 3)]) == [1]


def test_v7_problems_parse_against_v8():
    # the fork only ADDS actions: the toy and grounded problem files (and
    # the GDELT grounder's output) stay valid v8 inputs.
    v7 = os.path.join(HERE, '..', 'src', 'cameo-v7')
    for problem in ('problem.pddl', 'problem-real.pddl'):
        task = parse(os.path.join(v7, problem))
        assert any(a.name == 'demobilize' for a in task.actions)