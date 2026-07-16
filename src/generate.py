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

Enumeration defaults to plausibility tiers (likely / possible / tail
risk): classes are drawn from widening cost bands around each stratum's
optimum under the plausibility + realism penalty layer, priced exactly,
and told by their most plausible representative. -k all skips selection
and returns the projection-complete space — every discovered class
within the bands, one validated future per class, told and priced by its
banded witness. --frontier keeps the historical cost-optimal-only
semantics; --no-plausibility drops pricing.

Every run also replays the futures through UP's simulator and renders
analyst briefs (headline, setting, one sentence per event, landing state,
leading-indicator watch lines) to src/briefs.md, with the raw records in
src/scenarios.json — the same documents fbi-approach emits.
"""

import argparse
import json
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
CAMEO_V7 = os.path.join(HERE, 'cameo-v7')   # frozen fbi-approach parity ref;
                                            # also home of the problem files
CAMEO_V8 = os.path.join(HERE, 'cameo-v8')   # the live domain (v7 + the
                                            # de-escalation package)

ABSOLUTE_STRATA = ('war', 'crisis', 'calm')
DELTA_STRATA    = ('new-war', 'escalation', 'resolution', 'frozen')


def gdelt_heat_facts(problem):
    """gdeltGold/3 facts for realism.lp from the grounding's statistics
    sidecar (None when absent): round(10 * mean Goldstein) per measured
    dyad, stated in the compiled task's constant vocabulary."""
    sidecar = os.path.splitext(problem)[0] + '.json'
    if not os.path.exists(sidecar):
        return None
    with open(sidecar) as f:
        stats = json.load(f)
    facts = []
    for dyad, s in stats.items():
        if not isinstance(s, dict) or 'mean_goldstein' not in s:
            continue
        a, b = (GdeltGrounder.pddl_name(c).replace('-', '_')
                for c in dyad.split('-'))
        facts.append(f'gdeltGold(constant("{a}"), constant("{b}"), '
                     f'{round(10 * s["mean_goldstein"])}).')
    return '\n'.join(facts) if facts else None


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


MODE_LABEL = {'tiers': 'plausibility tiers', 'frontier': 'plausible frontier',
              'coverage': 'full class coverage'}


def report(task, stratum, horizon, k, mode, count, extra_facts=None,
           deadlines=None, span_max=None):
    label = stratum or 'none (unconstrained)'
    bits = [f'stratum {label}', f'horizon {horizon}', MODE_LABEL[mode]]
    if deadlines:
        bits.append('deadlines ' + ', '.join(f'{n}≤{d}d'
                                             for n, d in deadlines.items()))
    if span_max:
        bits.append(f'span≤{span_max}d')
    print(f"\n== {' | '.join(bits)} ==")

    t0 = time.perf_counter()
    planner = ASPDiversePlanner(task, horizon=horizon, stratum=stratum,
                                plausibility=(mode != 'coverage'),
                                extra_facts=extra_facts,
                                deadlines=deadlines, span_max=span_max)
    t_setup = time.perf_counter() - t0

    t0 = time.perf_counter()
    if mode == 'tiers':
        futures, stats = planner.priced_plans(k)
        t_solve = time.perf_counter() - t0
        sizes = stats['tier_sizes']
        notes = []
        if stats['truncated']:
            notes.append(f"bands truncated: {', '.join(stats['truncated'])}"
                         ' — counts are lower bounds')
        if not stats.get('cost_min_proven', True):
            notes.append('optimum unproven in budget')
        if stats.get('pricing_timeouts'):
            notes.append(f"{stats['pricing_timeouts']} cost(s) unproven")
        suffix = f" [{'; '.join(notes)}]" if notes else ''
        print(f"{len(futures)} future(s) from {stats['classes']} classes "
              f"within cost {stats['cost_min']}+{ASPDiversePlanner.BANDS[-1][1]} "
              f"(likely {sizes.get('likely', 0)} / possible {sizes.get('possible', 0)}"
              f" / tail risk {sizes.get('tail risk', 0)}){suffix} "
              f"(setup {t_setup:.1f}s, solve {t_solve:.1f}s)")
    else:
        n = planner.class_count() if count else None
        futures = [(plan, sig, cost, None)
                   for plan, sig, cost in planner.plans(k)]
        t_solve = time.perf_counter() - t0
        of = f' of {n} possible' if n is not None else ''
        print(f'{len(futures)} future(s){of} '
              f'(setup {t_setup:.1f}s, solve {t_solve:.1f}s)')
    if k is not None and len(futures) < k:
        print(f'note: stratum exhausted below k={k} — '
              'its behaviour space (or explored bands) holds fewer classes')

    for i, (plan, signature, cost, tier) in enumerate(futures, 1):
        if k is None:   # all-mode: one line per future, briefs carry detail
            label = f'[{tier}] ' if tier else ''
            steps = '; '.join(str(ai) for ai in plan.actions)
            print(f'{i:>4}. {label}cost {cost}: {steps}')
            continue
        bits = [f' | {tier}'] if tier else []
        bits += [f' | cost {cost}'] if cost else []
        print(f"\n-- future {i}{''.join(bits)} --")
        for t, ai in enumerate(plan.actions, 1):
            print(f'  {t:>2}. {ai}')
        sig = ', '.join(sorted(signature)) or '(empty signature)'
        print(textwrap.fill(f'signature: {sig}', width=78,
                            subsequent_indent='    '))
    return futures


def k_futures(value):
    """-k accepts an integer or 'all' (None: every discovered class)."""
    return None if value == 'all' else int(value)


def deadline_arg(value):
    """--deadline EVENT=DAYS ('war' = any of attack/strike/join_war)."""
    name, _, days = value.partition('=')
    if not days:
        raise argparse.ArgumentTypeError(
            f'expected EVENT=DAYS, got {value!r}')
    return name, int(days)


def main():
    p = argparse.ArgumentParser(
        description='Diverse scenario generation over the ASP behaviour space.')
    p.add_argument('--domain', default=os.path.join(CAMEO_V8, 'domain.pddl'),
                   help='domain PDDL (default: cameo-v8, the live model; '
                        'pass cameo-v7/domain.pddl for the frozen parity '
                        'reference — problem files parse against both)')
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
    p.add_argument('-k', '--futures', type=k_futures, default=2, metavar='K',
                   help="futures per stratum (default 2; 'all' returns every "
                        'discovered behaviour class — the projection-complete '
                        'space within the tier bands in tiers mode; complete '
                        'only on toy-scale worlds in frontier/coverage modes)')
    p.add_argument('--strata', nargs='+', default=['war'],
                   choices=ABSOLUTE_STRATA + DELTA_STRATA + ('none',),
                   help='strata to enumerate (default: war)')
    p.add_argument('--portfolio', action='store_true',
                   help='run all four delta strata: ' + ', '.join(DELTA_STRATA))
    p.add_argument('--no-plausibility', dest='plausibility', action='store_false',
                   help='enumerate every class, unpriced (coverage mode)')
    p.add_argument('--frontier', action='store_true',
                   help='historical optN semantics: only cost-optimal classes, '
                        'no tiers')
    p.add_argument('--count', action='store_true',
                   help='also report the exact number of behaviour classes '
                        '(frontier/coverage modes; tiers report counts anyway)')
    p.add_argument('--deadline', action='append', type=deadline_arg,
                   metavar='EVENT=DAYS',
                   help='temporal stratum: the event family must occur '
                        "within DAYS of the horizon opening ('war' covers "
                        'attack/strike/join-war; any lifted action name is '
                        'a one-member family). Repeatable. Switches on '
                        'temporal mode: step durations become solver '
                        'choices and briefs use the chosen calendar')
    p.add_argument('--span-max', type=int, metavar='DAYS',
                   help='temporal mode: the whole story must fit inside '
                        'this many days')
    p.add_argument('--no-timeframe', dest='timeframe', action='store_false',
                   help='keep the futures timeless: no calendar windows in '
                        'briefs, records or watch lines (deadline/span '
                        'constraints still prune — they are solver-side). '
                        'Timeframe reasoning can be run separately later: '
                        'src/timeframe.py annotates or queries a recorded '
                        'scenarios.json')
    args = p.parse_args()

    problem = resolve_problem(args)
    strata = list(DELTA_STRATA) if args.portfolio else args.strata
    mode = ('coverage' if not args.plausibility
            else 'frontier' if args.frontier else 'tiers')
    heat = gdelt_heat_facts(problem) if mode != 'coverage' else None

    task = PDDLReader().parse_problem(args.domain, problem)
    print(f'world: {os.path.basename(problem)} | strata: {", ".join(strata)}'
          + (' | dyad heat: GDELT sidecar' if heat else ''))

    deadlines = dict(args.deadline) if args.deadline else None

    t0 = time.perf_counter()
    narrator, scenarios = Narrator(task), []
    for s in strata:
        stratum = None if s == 'none' else s
        futures = report(task, stratum, args.horizon,
                         args.futures, mode, args.count, extra_facts=heat,
                         deadlines=deadlines, span_max=args.span_max)
        for plan, _, _, tier in futures:
            scenario = Scenario(task, plan, s, narrator,
                                timeframe=args.timeframe)
            scenario.tier = tier
            scenarios.append(scenario)
    print(f'\ntotal: {len(scenarios)} future(s) across {len(strata)} '
          f'stratum/strata in {time.perf_counter() - t0:.1f}s')

    portfolio = Portfolio(task, scenarios, [(s, None) for s in strata],
                          args.horizon)
    portfolio.save(os.path.join(HERE, 'scenarios.json'),
                   os.path.join(HERE, 'briefs.md'))
    print(f'briefs written to src/briefs.md, records to src/scenarios.json')


if __name__ == '__main__':
    main()
