"""Timing benchmark for the numeric-fluents ASP encoding (lifted, gringo-grounded).

Per problem and horizon: UP parse, ASP compile (pipeline + fact building),
gringo ground, clasp time-to-first-model, grounding size, and one
end-to-end ASPPlanner.plan(horizon=N) including plan extraction and UP
validation. Both cameo-v7 instances are horizon-mode problems (empty goal),
so a solve = fill the horizon with a legal event sequence — the same shape
of query the FBI loop's first iterate will pay per future.

Run: ./venv/bin/python benchmarks/bench_numeric.py
"""

import os
import time

import clingo
from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None

from aspplanner.asp_planner import ASPPlanner

HERE     = os.path.dirname(os.path.abspath(__file__))
CAMEO_V7 = os.path.join(HERE, '..', 'src', 'cameo-v7')
DOMAIN   = os.path.join(CAMEO_V7, 'domain.pddl')

PROBLEMS = [
    ('toy (3 countries)',      os.path.join(CAMEO_V7, 'problem.pddl')),
    ('grounded (6 countries)', os.path.join(CAMEO_V7, 'problem-real.pddl')),
]
HORIZONS = [4, 8, 12]


def bench(label, problem_path):
    t0 = time.perf_counter()
    task = PDDLReader().parse_problem(DOMAIN, problem_path)
    t_parse = time.perf_counter() - t0

    t0 = time.perf_counter()
    planner = ASPPlanner(task, 'seq')
    t_compile = time.perf_counter() - t0

    multishot = hasattr(planner, 'lp_program')
    if multishot:
        program = planner.lp_program()
    else:  # legacy aspplanner: flat single-shot encoding + horizon constant
        program = '\n'.join(set.union(
            planner.base_formula,
            set.union(*list(planner.task.asp_encoding_str.values()))))

    print(f"\n== {label} ==")
    print(f"  parse {t_parse:6.2f}s   compile {t_compile:6.2f}s   "
          f"program {len(program.splitlines())} lines")
    print(f"  {'h':>3} {'ground':>8} {'solve':>8} {'atoms':>9} {'rules':>9} {'result':>7}")

    for h in HORIZONS:
        # Multi-shot encoding: ground base + step(1..h) + check(h) and
        # activate the goal test at h via the query(h) external.
        ctl = clingo.Control(['-n', '1', '--stats=2']
                             + ([] if multishot else ['-c', f'horizon={h}']))
        ctl.add('base', [], program)
        t0 = time.perf_counter()
        if multishot:
            parts = [('base', []), ('check', [clingo.Number(h)])]
            parts += [('step', [clingo.Number(t)]) for t in range(1, h + 1)]
            ctl.ground(parts)
            ctl.assign_external(clingo.Function('query', [clingo.Number(h)]), True)
        else:
            ctl.ground([('base', [])])
        t_ground = time.perf_counter() - t0

        t0 = time.perf_counter()
        sat = False
        with ctl.solve(yield_=True) as it:
            for _ in it:
                sat = True
                break
        t_solve = time.perf_counter() - t0

        lp = ctl.statistics['problem']['lp']
        print(f"  {h:>3} {t_ground:7.2f}s {t_solve:7.2f}s "
              f"{int(lp['atoms']):>9} {int(lp['rules']):>9} "
              f"{'SAT' if sat else 'UNSAT':>7}")

    h = HORIZONS[-1]
    t0 = time.perf_counter()
    plan = ASPPlanner(task, 'seq').plan(horizon=h)
    t_e2e = time.perf_counter() - t0
    print(f"  end-to-end plan(horizon={h}) incl. extraction + UP validation: "
          f"{t_e2e:.2f}s ({len(plan.actions)} actions)")


if __name__ == '__main__':
    for label, path in PROBLEMS:
        bench(label, path)
