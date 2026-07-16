"""Level-2 temporal mode acceptance (src/encodings/tempo.lp + the
driver's temporal plumbing): step durations as solver choices, deadline
/ span-cap hard constraints pruning the class space, the strategic cost
vector untouched by design, and the fitted most-plausible calendar
riding back on returned plans (tempo.fit — feasibility is the solver's,
smoothing is Python's).

The attack prior is the spec here: (2, 5, 14) days — a deadline of 2
forces the lo bound, a deadline of 1 is unsatisfiable."""

import os

import pytest
from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None

import tempo
from asp_diverse import ASPDiversePlanner

HERE     = os.path.dirname(os.path.abspath(__file__))
DOMAIN   = os.path.join(HERE, '..', 'src', 'cameo-v7', 'domain.pddl')
MINIGATE = os.path.join(HERE, 'fixtures', 'mini-gate.pddl')


def parse():
    return PDDLReader().parse_problem(DOMAIN, MINIGATE)


def forced_attack_cost(planner):
    """Optimal cost vector with minnow's attack pinned at step 1 (the
    same probe as test_realism's, minus the variants)."""
    names = ['attack'] + [f'attack_{i}' for i in range(6)]
    arglist = ','.join(f'constant("{a}")'
                       for a in ('minnow', 'peerb', 'peerb_pop'))
    rules = '\n'.join(f'forced :- occurs(action(("{n}",{arglist})), 1).'
                      for n in names) + '\n:- not forced.'
    planner.ctl.add('force', [], rules)
    planner.ctl.ground([('force', [])])
    planner.ctl.configuration.solve.project = 'no'
    cost = None
    with planner.ctl.solve(yield_=True) as it:
        for model in it:
            cost = list(model.cost)
    return cost


def test_temporal_mode_never_touches_the_strategic_cost():
    # temporal mode on (no cap) and off must price identically — the
    # calendar is witness detail, not a cost dimension.
    untimed = ASPDiversePlanner(parse(), horizon=1, stratum=None)
    timed = ASPDiversePlanner(parse(), horizon=1, stratum=None,
                              temporal=True)
    assert forced_attack_cost(untimed) == forced_attack_cost(timed) == [2]


def test_deadline_compresses_the_calendar():
    # war within 2 days, one step: only war events can make the date,
    # and the attack's span is fitted to its lo bound (2, typical 5).
    planner = ASPDiversePlanner(parse(), horizon=1, stratum=None,
                                deadlines={'war': 2})
    futures = planner.plans(None)
    assert futures, 'deadline-feasible war class should exist'
    for plan, _sig, cost in futures:
        assert plan.actions[0].action.name == 'attack'
        assert plan.tempo_spans == [2]


def test_impossible_deadline_is_unsat():
    # war within 1 day: below the attack prior's lo bound — no calendar
    # can save any telling.
    planner = ASPDiversePlanner(parse(), horizon=1, stratum=None,
                                deadlines={'war': 1})
    assert forced_attack_cost(planner) is None


def test_span_cap_prunes_classes_no_calendar_can_save():
    # mini-gate new-war h=2 has 7 classes untimed. Every telling needs a
    # war event (lo 2) plus one more beat (lo >= 1), so a 2-day cap
    # empties the space and a 3-day cap keeps at least one class.
    base = ASPDiversePlanner(parse(), horizon=2, stratum='new-war',
                             plausibility=False)
    assert len(base.plans(None)) == 7
    capped2 = ASPDiversePlanner(parse(), horizon=2, stratum='new-war',
                                plausibility=False, span_max=2)
    assert capped2.plans(None) == []
    capped3 = ASPDiversePlanner(parse(), horizon=2, stratum='new-war',
                                plausibility=False, span_max=3)
    n3 = len(capped3.plans(None))
    assert 0 < n3 <= 7


def test_plans_carry_the_fitted_calendar():
    # every returned plan carries tempo_spans: one duration per step,
    # inside that step's prior band, and consistent with the cap.
    planner = ASPDiversePlanner(parse(), horizon=2, stratum='new-war',
                                plausibility=False, span_max=3)
    for plan, _sig, _cost in planner.plans(None):
        spans = plan.tempo_spans
        assert len(spans) == len(plan.actions)
        assert sum(spans) <= 3
        for ai, d in zip(plan.actions, spans):
            lo, _typ, hi = tempo.step_days(ai.action.name)
            assert lo <= d <= hi


def test_fit_is_typical_until_a_cap_bites():
    # unconstrained: the typicals. Capped: latest slack shrinks first,
    # and an infeasible cap (below the lo sums) raises.
    names = ['demand', 'threaten', 'attack']   # typ 2, 3, 5; lo 1, 1, 2
    assert tempo.fit(names, []) == [2, 3, 5]
    assert tempo.fit(names, [(3, 7)]) == [2, 3, 2]
    assert tempo.fit(names, [(3, 5)]) == [2, 1, 2]   # cut attack, then threaten
    assert tempo.fit(names, [(2, 3), (3, 20)]) == [2, 1, 5]
    with pytest.raises(ValueError):
        tempo.fit(names, [(3, 3)])   # lo sums to 4


def test_scenario_timeline_follows_the_fitted_calendar():
    # Scenario.tempo uses the fitted days when present: 'day' is the
    # cumulative chosen calendar, the bands stay the priors'.
    tl = tempo.timeline(['demand', 'attack'], spans=[1, 2])
    assert [e['day'] for e in tl] == [1, 3]
    assert [e['lo'] for e in tl] == [1, 3]      # priors: demand 1, attack 2
    assert [e['hi'] for e in tl] == [5, 19]
