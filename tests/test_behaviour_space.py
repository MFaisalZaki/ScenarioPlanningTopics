"""Phase 2/3 acceptance: the behaviour space in ASP, enumerated via #project.

One solver call per stratum enumerates one model per behaviour class
(pairwise-distinct sigStatus/sigArc valuations — solver-guaranteed by the
projection); full horizon by construction; strata as hard constraints on
the final state. With plausibility on, enumeration is restricted to the
plausible frontier (globally optimal models modulo projection). Every plan
is UP-validator-checked inside the driver and stated in the original
problem's vocabulary.
"""

import os

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None

from asp_diverse import ASPDiversePlanner

HERE     = os.path.dirname(os.path.abspath(__file__))
CAMEO_V7 = os.path.join(HERE, '..', 'src', 'cameo-v7')
DOMAIN   = os.path.join(CAMEO_V7, 'domain.pddl')


def parse(problem):
    return PDDLReader().parse_problem(DOMAIN, problem)


def toy():
    return parse(os.path.join(CAMEO_V7, 'problem.pddl'))


def mini_gate():
    return parse(os.path.join(HERE, 'fixtures', 'mini-gate.pddl'))


def test_war_stratum_yields_distinct_full_horizon_futures():
    futures = ASPDiversePlanner(toy(), horizon=8, stratum='war').plans(3)
    assert len(futures) >= 2, 'war stratum should hold multiple behaviour classes'
    sigs = [sig for _, sig, _ in futures]
    assert len(set(sigs)) == len(sigs), 'projection returned a duplicate class'
    for plan, sig, _ in futures:
        assert len(plan.actions) == 8, 'full horizon is built into the encoding'
        assert any('in_conflict' in atom for atom in sig), \
            'war stratum future with no conflict in the final state'


def test_plans_use_original_vocabulary():
    futures = ASPDiversePlanner(toy(), horizon=8, stratum='war').plans(1)
    names = {ai.action.name for ai in futures[0][0].actions}
    task_names = {a.name for a in toy().actions}
    assert names <= task_names, \
        f'plan uses non-original action names: {sorted(names - task_names)}'


def test_calm_stratum_stays_calm():
    futures = ASPDiversePlanner(toy(), horizon=6, stratum='calm').plans(2)
    assert futures, 'calm stratum should be satisfiable on the toy problem'
    for _, sig, _ in futures:
        assert not any('in_conflict' in a or '"hostile"' in a
                       for a in sig if a.startswith('sigStatus')), \
            f'calm future ended above tense: {sorted(sig)}'


def test_delta_new_war_stratum_on_grounded_world():
    futures = ASPDiversePlanner(mini_gate(), horizon=4, stratum='new-war').plans(1)
    assert futures, 'new-war should be reachable from the hostile mini-gate world'
    _, sig, _ = futures[0]
    assert any(a.startswith('sigStatus("in_conflict"') for a in sig), \
        'new-war future without a newly conflicted dyad'


def test_plausibility_enumerates_the_optimal_frontier():
    futures = ASPDiversePlanner(toy(), horizon=8, stratum='war',
                                plausibility=True).plans(3)
    assert futures, 'the optimal frontier cannot be empty on a SAT stratum'
    costs = {tuple(cost) for _, _, cost in futures}
    assert len(costs) == 1, \
        f'optN modulo projection must return equally-optimal classes only: {costs}'


def test_class_count_matches_forbid_loop_exhaustion():
    # The forbid-loop driver (replaced by projection) exhausted this exact
    # space at 7 classes; the projection count must agree.
    planner = ASPDiversePlanner(mini_gate(), horizon=2, stratum='new-war',
                                plausibility=False)
    assert planner.class_count() == 7


def test_broke_sanctions_penalty_prices_the_forced_move(tmp_path):
    # A penalized class never reaches the frontier on its own (it loses to
    # cheaper classes), so we prove the weak-constraint plumbing by forcing
    # the move: peerb at economy 2 imposes sanctions, which must cost
    # exactly the broke-sanctions weight of 2.
    with open(os.path.join(HERE, 'fixtures', 'mini-gate.pddl')) as f:
        src = f.read()
    pfile = tmp_path / 'mini-gate-broke.pddl'
    pfile.write_text(src.replace('(= (economy peerb) 6)', '(= (economy peerb) 2)'))
    planner = ASPDiversePlanner(parse(str(pfile)), horizon=1, stratum=None)
    names = ['impose_sanctions'] + [f'impose_sanctions_{i}' for i in range(6)]
    force = '\n'.join(
        f'forced :- occurs(action(("{n}",constant("peerb"),constant("minnow"),'
        f'constant("minnow_pop"))), 1).' for n in names)
    planner.ctl.add('force', [], force + '\n:- not forced.')
    planner.ctl.ground([('force', [])])
    cost = None
    with planner.ctl.solve(yield_=True) as it:
        for model in it:
            cost = list(model.cost)
    assert cost == [2], f'broke-sanctions weak constraint did not price the move: {cost}'
