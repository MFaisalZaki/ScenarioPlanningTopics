"""Grow the story tree for one instance of the wine-dark world.

One seed telling, then every fork of it the raised axes admit, then
every fork of those — the walk ends when the pool runs dry, which the
solver proves. What comes out is the run read three ways: the tellings
themselves, the weave (what stretches of world they share, and where
different pasts re-converge), and optionally the whole tree as an ink
script the game can play.

Run me from anywhere:

    venv/bin/python topics/winedark/main.py --horizon 6 --forks 3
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
# goes on the path — polyscene itself is pip-installed and needs no
# help (the same bootstrap topics/cameo/main.py uses)
sys.path.insert(0, os.path.dirname(HERE))
from winedark import WineDarkTopic       # noqa: E402
from winedark.ink import to_ink          # noqa: E402


def _say(text):
    """Progress, on stderr — the tellings own stdout."""
    print(text, file=sys.stderr, flush=True)


def main(args):
    spread = tuple(a for a in args.spread.split(',') if a)
    _say(f'grounding (horizon {args.horizon}, '
         f'spread: {", ".join(spread) or "none"})...')
    t0 = time.monotonic()
    engine = ScenarioEngine(WineDarkTopic(spread=spread), horizon=args.horizon)
    _say(f'grounded in {time.monotonic() - t0:.1f}s')

    # the seed telling, then the tree: every telling is forked where
    # the SOLVER chooses — as deep a cut as the raised axes allow (a
    # new fate, a new arc), up to --forks new tellings per telling.
    # Bans are permanent on the control, so the walk ends when the
    # pool runs dry.
    _say(f'seed: solving (budget {args.budget:g}s)...')
    t0 = time.monotonic()
    seeds = engine.outcome(budget=args.budget, k=1)
    if not seeds:
        print('no telling: the instance admits no story at this horizon')
        return
    seed = seeds[0]
    _say(f'seed: {len(seed.plan.actions)} beats '
         f'in {time.monotonic() - t0:.1f}s')
    scenarios = [seed]
    frontier = [seed]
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

    print('────── the opening board ──────')
    print(seed.opening())
    for i, scenario in enumerate(scenarios):
        print(f'────── scenario {i} ──────')
        print(scenario.telling())

    # the weave: every stretch of world two or more scenarios share.
    # Deepest first, so the reading order is "these agree longest"
    print('\n────── the weave: shared parts ──────')
    shared = shared_prefixes(scenarios)
    if not shared:
        print('no two scenarios share a prefix')
    for prefix, members in sorted(shared.items(),
                                  key=lambda kv: (-len(kv[0]), kv[1])):
        told = ' · '.join(f'{name}({", ".join(params)})'
                          for name, params in prefix)
        print(f'beats 1..{len(prefix)} shared by scenarios '
              f'{", ".join(map(str, members))}:  {told}')

    # re-convergence: where different pasts meet on one board with one
    # future — the graph's joins, which the prefix map cannot see
    print('\n────── the graph: re-joins ──────')
    nodes = graph(scenarios)
    indeg = {}
    for node in nodes:
        for kid in node['kids'].values():
            indeg[kid] = indeg.get(kid, 0) + 1
    joins = [(i, node) for i, node in enumerate(nodes)
             if indeg.get(i, 0) > 1]
    if not joins:
        print('no re-convergence: the fork tree is the whole graph')
    for i, node in joins:
        tail, at = [], i
        while len(nodes[at]['kids']) == 1 and not nodes[at]['told']:
            (b, at), = nodes[at]['kids'].items()
            tail.append(b)
        told = ' · '.join(f'{name}({", ".join(params)})'
                          for name, params in tail)
        print(f'scenarios {", ".join(map(str, node["through"]))} meet; '
              f'{len(tail)} shared beat(s) ahead'
              + (f':  {told}' if tail else ''))

    if args.ink:
        os.makedirs(os.path.dirname(args.ink), exist_ok=True)
        with open(args.ink, 'w') as f:
            f.write(to_ink(engine.topic, scenarios))
        print(f'\nthe tree as ink: {args.ink}')


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument('--horizon', type=int, default=12,
                   help='story length in beats (default 12; the shortest '
                        'homecoming needs 21)')
    p.add_argument('--budget', type=float, default=300.0,
                   help='seconds of solving per scenario (default 300)')
    p.add_argument('--forks', type=int, default=3,
                   help='forks to ask of each telling (default 3); the '
                        'solver picks each cut, deepest first, and every '
                        'fork must differ from the seed on a raised axis')
    p.add_argument('--ink', metavar='FILE', default='',
                   help='also write the fork tree as an ink script to FILE')
    p.add_argument('--spread',
                   default='fate,arc,did_blind_the_cyclops,'
                           'did_shout_your_name,did_slaughter_the_cattle,'
                           'did_kill_the_suitors,did_ajax_falls_on_his_sword,'
                           'did_ambush_the_prince,crew_left',
                   help='comma-separated feature axes tellings must differ '
                        'on (default: the suggested raise-set — forks then '
                        'differ dramatically, not by port label; pass an '
                        'empty string to fall back to exact-telling '
                        'distinctness)')

    # clingo objects must not outlive controlled teardown: a finalizer
    # (AST.__del__, Control) that runs during interpreter shutdown finds
    # clingo's module-level cffi handle already cleared and dies noisily
    # ("'NoneType' object has no attribute 'clingo_ast_release'"). So no
    # exit path may carry live frames into shutdown — exceptions are
    # caught and printed HERE (a propagating traceback pins main's frame,
    # and the engine with it) — and cycle-trapped clingo objects are
    # collected while the library is still loaded. The status is still
    # reported: swallowing the traceback must not turn a failed run into
    # a passing one.
    status = 0
    try:
        main(p.parse_args())
    except Exception:
        traceback.print_exc()
        status = 1
    gc.collect()
    sys.exit(status)