"""Generate diverse geopolitical futures from the cameo-v7 world model.

One solver call per stratum enumerates one plan per behaviour class
(distinct sigStatus/sigArc valuations, solver-guaranteed by #project);
with plausibility on, enumeration is restricted to the plausible frontier.
Plans are stated in the original PDDL vocabulary and UP-validator-checked
inside the driver.

Run (from the repo root):
    ./venv/bin/python src/generate.py                            # toy world, war stratum
    ./venv/bin/python src/generate.py --real --portfolio -k 2 --horizon 10
    ./venv/bin/python src/generate.py --strata calm crisis --count
    ./venv/bin/python src/generate.py --gdelt USA CHN RUS UKR POL BLR --portfolio

--gdelt re-grounds cameo-v7/problem-real.pddl from live GDELT event data
(downloads into src/gdelt-cache on first use; --as-of replays a cached
window reproducibly) and then plans from the refreshed world.

Every run also replays the futures through UP's simulator and renders
analyst briefs (headline, setting, one sentence per event, landing state,
leading-indicator watch lines) to src/briefs.md, with the raw records in
src/scenarios.json — the same documents fbi-approach emits.
"""

import argparse
import os
import sys
import textwrap
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None

from asp_diverse import ASPDiversePlanner
from gdelt_grounding import GdeltGrounder
from narrate import Narrator
from scenario import Scenario, Portfolio

HERE     = os.path.dirname(os.path.abspath(__file__))
CAMEO_V7 = os.path.join(HERE, 'cameo-v7')

ABSOLUTE_STRATA = ('war', 'crisis', 'calm')
DELTA_STRATA    = ('new-war', 'escalation', 'resolution', 'frozen')


def resolve_problem(args):
    """The problem PDDL path: as given, a bundled world, or freshly
    GDELT-grounded into problem-real.pddl (reporting the non-neutral
    dyads, as fbi-approach's driver does)."""
    if not args.gdelt:
        return args.problem or os.path.join(
            CAMEO_V7, 'problem-real.pddl' if args.real else 'problem.pddl')
    problem = os.path.join(CAMEO_V7, 'problem-real.pddl')
    stats = GdeltGrounder(args.gdelt, days=args.days,
                          as_of=args.as_of).ground(problem)
    dyads = {d: s['status'] for d, s in stats.items()
             if d not in ('protests', 'traits')}
    named = [f'{d} {s}' for d, s in dyads.items() if s != 'neutral']
    print(f'grounded {problem} from GDELT ({args.days}-day window)')
    print('  ' + ('; '.join(named) if named else 'all dyads neutral'))
    return problem


def report(task, stratum, horizon, k, plausibility, count):
    label = stratum or 'none (unconstrained)'
    mode  = 'plausible frontier' if plausibility else 'full class coverage'
    print(f'\n== stratum {label} | horizon {horizon} | {mode} ==')

    t0 = time.perf_counter()
    planner = ASPDiversePlanner(task, horizon=horizon, stratum=stratum,
                                plausibility=plausibility)
    t_setup = time.perf_counter() - t0

    n = planner.class_count() if count else None
    t0 = time.perf_counter()
    futures = planner.plans(k)
    t_solve = time.perf_counter() - t0

    of = f' of {n} possible' if n is not None else ''
    print(f'{len(futures)} future(s){of} '
          f'(setup {t_setup:.1f}s, solve {t_solve:.1f}s)')
    if len(futures) < k:
        print(f'note: stratum exhausted below k={k} — '
              'its behaviour space (or plausible frontier) is smaller')

    for i, (plan, signature, cost) in enumerate(futures, 1):
        priced = f' | cost {cost}' if cost else ''
        print(f'\n-- future {i}{priced} --')
        for t, ai in enumerate(plan.actions, 1):
            print(f'  {t:>2}. {ai}')
        sig = ', '.join(sorted(signature)) or '(empty signature)'
        print(textwrap.fill(f'signature: {sig}', width=78,
                            subsequent_indent='    '))
    return futures


def main():
    p = argparse.ArgumentParser(
        description='Diverse scenario generation over the ASP behaviour space.')
    p.add_argument('--domain', default=os.path.join(CAMEO_V7, 'domain.pddl'))
    p.add_argument('--problem', help='problem PDDL (default: toy 3-country world)')
    p.add_argument('--real', action='store_true',
                   help='use the bundled 6-country GDELT-grounded snapshot')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY',
                   help='re-ground problem-real.pddl from GDELT event data '
                        'for these countries (ISO-3 codes or full names) '
                        'and plan from it')
    p.add_argument('--days', type=int, default=7,
                   help='GDELT lookback window in days (default 7)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD',
                   help='anchor the GDELT window at this date instead of '
                        'today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=8)
    p.add_argument('-k', '--futures', type=int, default=2,
                   help='futures per stratum (default 2)')
    p.add_argument('--strata', nargs='+', default=['war'],
                   choices=ABSOLUTE_STRATA + DELTA_STRATA + ('none',),
                   help='strata to enumerate (default: war)')
    p.add_argument('--portfolio', action='store_true',
                   help='run all four delta strata: ' + ', '.join(DELTA_STRATA))
    p.add_argument('--no-plausibility', dest='plausibility', action='store_false',
                   help='enumerate every class, not just the plausible frontier')
    p.add_argument('--count', action='store_true',
                   help='also report the exact number of behaviour classes')
    args = p.parse_args()

    problem = resolve_problem(args)
    strata = list(DELTA_STRATA) if args.portfolio else args.strata

    task = PDDLReader().parse_problem(args.domain, problem)
    print(f'world: {os.path.basename(problem)} | strata: {", ".join(strata)}')

    t0 = time.perf_counter()
    narrator, scenarios = Narrator(task), []
    for s in strata:
        stratum = None if s == 'none' else s
        futures = report(task, stratum, args.horizon,
                         args.futures, args.plausibility, args.count)
        scenarios += [Scenario(task, plan, s, narrator)
                      for plan, _, _ in futures]
    print(f'\ntotal: {len(scenarios)} future(s) across {len(strata)} '
          f'stratum/strata in {time.perf_counter() - t0:.1f}s')

    portfolio = Portfolio(task, scenarios, [(s, None) for s in strata],
                          args.horizon)
    portfolio.save(os.path.join(HERE, 'scenarios.json'),
                   os.path.join(HERE, 'briefs.md'))
    print(f'briefs written to src/briefs.md, records to src/scenarios.json')


if __name__ == '__main__':
    main()
