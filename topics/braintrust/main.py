"""Tell the fable, under the craft rules, as many ways as it will go.

One seed telling, then every fork of it the raised axes admit — the
same fork walk as the wine-dark driver, because the craft pack does not
replace the engine's machinery, it rides on it. What comes out is the
run read three ways: the tellings (each printed with its story-spine
phases as section marks), the weave, and optionally the whole tree as
an ink script.

Run me from anywhere:

    venv/bin/python topics/braintrust/main.py --horizon 12 --forks 2

Ask for one flavour of ending (rule 7 as backcasting):

    venv/bin/python topics/braintrust/main.py --resolution bittersweet

Buy back one coincidence and watch the tide get kind:

    venv/bin/python topics/braintrust/main.py --luck 6
"""

import argparse
import gc
import os
import sys
import time
import traceback

from polyscene import ScenarioEngine, graph, shared_prefixes

HERE = os.path.dirname(os.path.abspath(__file__))

# the topic is the package this file sits in, so its PARENT is what
# goes on the path (the same bootstrap the other topic drivers use);
# the ink renderer is winedark's — it is voice-generic, every word
# comes through the narration hooks, and it too is waiting to move
# into the engine
sys.path.insert(0, os.path.dirname(HERE))
from braintrust import FableTopic     # noqa: E402
from winedark.ink import to_ink       # noqa: E402


def _say(text):
    """Progress, on stderr — the tellings own stdout."""
    print(text, file=sys.stderr, flush=True)


def main(args):
    spread = tuple(a for a in args.spread.split(',') if a)
    solver_args = [f'-c luck_budget={args.luck}'] if args.luck else ()
    _say(f'grounding (horizon {args.horizon}, '
         f'spread: {", ".join(spread) or "none"}'
         + (f', asked: {args.resolution}' if args.resolution else '')
         + ')...')
    t0 = time.monotonic()
    engine = ScenarioEngine(
        FableTopic(spread=spread, ask=args.resolution or None),
        horizon=args.horizon, solver_args=solver_args)
    _say(f'grounded in {time.monotonic() - t0:.1f}s')

    _say(f'seed: solving (budget {args.budget:g}s)...')
    t0 = time.monotonic()
    seeds = engine.outcome(budget=args.budget, k=1)
    if not seeds:
        print('no telling: the fable admits no story under these asks')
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

    print('────── an ordinary morning ──────')
    print(seed.opening())
    for i, scenario in enumerate(scenarios):
        print(f'────── telling {i} ──────')
        print(scenario.telling())

    if len(scenarios) > 1:
        print('\n────── the weave: shared parts ──────')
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
        os.makedirs(os.path.dirname(args.ink) or '.', exist_ok=True)
        with open(args.ink, 'w') as f:
            f.write(to_ink(engine.topic, scenarios))
        print(f'\nthe tree as ink: {args.ink}')


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument('--horizon', type=int, default=12,
                   help='story length in beats (default 12; the sweetest '
                        'ending needs about 11)')
    p.add_argument('--budget', type=float, default=90.0,
                   help='seconds of solving per telling (default 90)')
    p.add_argument('--forks', type=int, default=2,
                   help='forks to ask of each telling (default 2; 0 tells '
                        'the seed only)')
    p.add_argument('--spread', default='resolution,arc',
                   help='comma-separated feature axes tellings must differ '
                        'on (default resolution,arc: a different quadrant '
                        'of ending, or the same one peaking differently)')
    p.add_argument('--resolution', default='',
                   choices=['', 'sweet', 'bittersweet', 'hollow', 'tragic'],
                   help='pin the flavour of the close (rule 7 as '
                        'backcasting); empty leaves it to the spread')
    p.add_argument('--luck', type=int, default=0,
                   help='raise the luck budget from its default 0 — buy '
                        'back the coincidences rule 19 bans')
    p.add_argument('--ink', metavar='FILE', default='',
                   help='also write the fork tree as an ink script to FILE')

    # clingo objects must not outlive controlled teardown (see the
    # note in topics/winedark/main.py): exceptions are printed here and
    # cycle-trapped clingo objects collected while the library is live
    status = 0
    try:
        main(p.parse_args())
    except Exception:
        traceback.print_exc()
        status = 1
    gc.collect()
    sys.exit(status)
