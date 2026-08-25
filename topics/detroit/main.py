"""Tell the November of 2038, as many ways as the city will go.

One seed telling, then every fork the raised axes admit — the same
walk as the other authored topics, and here it earns its keep twice:
the fork tree IS the game's flowchart. With no --hero the solver
elects the protagonist per telling and the default spread retells the
month as Connor's, Markus's and Kara's stories; with --hero pinned
the tree is one character's chapter graph, and --ink renders it
playable.

    venv/bin/python topics/detroit/main.py --horizon 14 --forks 2
    venv/bin/python topics/detroit/main.py --hero kara --ink out/kara.ink
    venv/bin/python topics/detroit/main.py --resolution sweet   # demand the song
"""

import argparse
import gc
import os
import sys
import time
import traceback

from polyscene import ScenarioEngine, graph, shared_prefixes

HERE = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, os.path.dirname(HERE))
from detroit import DetroitTopic       # noqa: E402
from winedark.ink import to_ink        # noqa: E402


def _say(text):
    """Progress, on stderr — the tellings own stdout."""
    print(text, file=sys.stderr, flush=True)


def main(args):
    if args.spread is None:
        # electing freely: spread across the heroes first. Pinned: the
        # election is constant, so spread on the endings instead.
        args.spread = ('ending,resolution,arc' if args.hero
                       else 'protagonist,ending,resolution')
    spread = tuple(a for a in args.spread.split(',') if a)
    solver_args = [f'-c luck_budget={args.luck}'] if args.luck else ()
    _say(f'grounding (horizon {args.horizon}, '
         f'hero: {args.hero or "elected per telling"}, '
         f'spread: {", ".join(spread) or "none"}'
         + (f', asked: {args.resolution}' if args.resolution else '')
         + ')...')
    t0 = time.monotonic()
    engine = ScenarioEngine(
        DetroitTopic(spread=spread, hero=args.hero or None,
                     ask=args.resolution or None),
        horizon=args.horizon, solver_args=solver_args)
    _say(f'grounded in {time.monotonic() - t0:.1f}s')

    _say(f'seed: solving (budget {args.budget:g}s)...')
    t0 = time.monotonic()
    seeds = engine.outcome(budget=args.budget, k=1)
    if not seeds:
        print('no telling: the city admits no story under these asks')
        return
    seed = seeds[0]
    _say(f'seed: {len(seed.plan.actions)} beats '
         f'in {time.monotonic() - t0:.1f}s')

    scenarios = [seed]
    frontier = [seed] if args.forks else []
    while frontier:
        scenario = frontier.pop(0)
        _say(f'forking scenario {scenarios.index(scenario)} '
             f'({len(scenarios)} told, {len(frontier)} still to fork)...')
        cuts = engine.forks(scenario, budget=args.budget, k=args.forks,
                            progress=_say)
        _say(f'  → {len(cuts)} fork(s)'
             + (', pool proven dry' if cuts.exhausted else ''))
        for fork in cuts:
            scenarios.append(fork)
            frontier.append(fork)

    print('────── november 2038 ──────')
    print(seed.opening())
    for i, scenario in enumerate(scenarios):
        print(f'────── telling {i} ──────')
        print(scenario.telling())

    if len(scenarios) > 1:
        print('\n────── the flowchart: shared parts ──────')
        shared = shared_prefixes(scenarios)
        if not shared:
            print('no two tellings share a prefix')
        for prefix, members in sorted(shared.items(),
                                      key=lambda kv: (-len(kv[0]), kv[1])):
            told = ' · '.join(f'{name}({", ".join(params)})'
                              for name, params in prefix)
            print(f'beats 1..{len(prefix)} shared by tellings '
                  f'{", ".join(map(str, members))}:  {told}')

    if args.ink:
        if not args.hero:
            print('\n(no ink written: pin --hero so the renderer knows '
                  'whose hands are on the controller)')
        else:
            os.makedirs(os.path.dirname(args.ink) or '.', exist_ok=True)
            with open(args.ink, 'w') as f:
                f.write(to_ink(engine.topic, scenarios))
            print(f'\nthe flowchart as ink: {args.ink}')


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument('--horizon', type=int, default=14,
                   help='story length in beats (default 14; the song '
                        'needs about 9, the full sweep a couple more)')
    p.add_argument('--budget', type=float, default=120.0,
                   help='seconds of solving per telling (default 120)')
    p.add_argument('--forks', type=int, default=2,
                   help='forks to ask of each telling (default 2; 0 '
                        'tells the seed only)')
    p.add_argument('--hero', default='',
                   choices=['', 'connor', 'markus', 'kara'],
                   help='pin the election to one playable character; '
                        'empty lets the solver elect per telling')
    p.add_argument('--spread', default=None,
                   help='comma-separated feature axes tellings must '
                        'differ on (default: protagonist,ending,'
                        'resolution — or ending,resolution,arc when '
                        '--hero is pinned)')
    p.add_argument('--resolution', default='',
                   choices=['', 'sweet', 'bittersweet', 'hollow', 'tragic'],
                   help='pin the flavour of the close; empty leaves it '
                        'to the spread')
    p.add_argument('--luck', type=int, default=0,
                   help='raise the luck budget from its default 0')
    p.add_argument('--ink', metavar='FILE', default='',
                   help='write the fork tree as an ink script to FILE '
                        '(needs --hero)')

    # clingo objects must not outlive controlled teardown (see the note
    # in topics/winedark/main.py)
    status = 0
    try:
        main(p.parse_args())
    except Exception:
        traceback.print_exc()
        status = 1
    gc.collect()
    sys.exit(status)
