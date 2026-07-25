"""Run the toy topic: a scenario of competitive product launches.

Needs no network and no cache — the board is written by hand — so this
is the fastest way to see the engine work end to end.

    python examples/toy/main.py
    python examples/toy/main.py --horizon 8 --protagonist hooli
"""

import argparse
import json
import os
import sys
from datetime import date

from polyscene import ScenarioEngine

HERE = os.path.dirname(os.path.abspath(__file__))

# run me from anywhere: the topic is the package this file sits in, so
# its PARENT goes on the path — polyscene itself is pip-installed
sys.path.insert(0, os.path.dirname(HERE))
from toy import ToyTopic  # noqa: E402


def main(args):
    topic = ToyTopic(protagonist=args.protagonist,
                     antagonist=args.antagonist)
    engine = ScenarioEngine(topic, horizon=args.horizon)

    # the complete clingo-ready program, before solving
    sandbox = os.path.join(HERE, 'sandbox')
    os.makedirs(sandbox, exist_ok=True)
    dump = os.path.join(sandbox, f'toy-h{args.horizon}.lp')
    with open(dump, 'w') as f:
        f.write(engine.lp_program)
    print(f'program: {dump}')

    # one call either way: the engine returns the LIST of generated
    # scenarios — one under the story tiers, many under --spread
    scenarios = engine.outcome(budget=args.budget,
                               spread=args.spread, k=args.scenarios)
    if not scenarios:
        print('no sound story found: the board admits none, or the budget '
              'ran out before the first one (try a higher --budget)')
        return
    for i, scenario in enumerate(scenarios, 1):
        if args.ledger:
            lpath = (f'{dump[:-3]}.{i}.ledger.json' if len(scenarios) > 1
                     else dump[:-3] + '.ledger.json')
            with open(lpath, 'w') as f:
                json.dump(scenario.ledger(), f, indent=1)
            print(f'ledger:  {lpath}')
        if len(scenarios) > 1:
            print(f'\n────── scenario {i} of {len(scenarios)} ──────')
        print(scenario.narrate())


if __name__ == '__main__':
    p = argparse.ArgumentParser(
        description='A scenario of competitive product launches — the toy '
                    'topic. Three firms, seven market moves, one intensity '
                    'ladder. Exists to show that the engine judging it is '
                    'the same engine, unchanged, that judges a geopolitical '
                    'crisis: swap the topic, keep polyscene.')
    p.add_argument('--horizon', type=int, default=5,
                   help='story length in beats (default 5; a maximum, not a quota)')
    p.add_argument('--protagonist', default=ToyTopic.PROTAGONIST,
                   help=f'whose quarter it is (default {ToyTopic.PROTAGONIST}; '
                        'pass an empty string to leave the question unasked)')
    p.add_argument('--antagonist', default=ToyTopic.ANTAGONIST,
                   help=f'the opposing firm (default {ToyTopic.ANTAGONIST})')
    p.add_argument('--ledger', action='store_true',
                   help='write the solve\'s machine-readable account beside the dump')
    p.add_argument('--budget', type=float, default=60.0,
                   help='seconds of solving (default 60)')
    p.add_argument('--spread', nargs='+', metavar='AXIS',
                   help='generate MANY scenarios, each distinct on these '
                        'feature axes (featureAxis/1: story_length, '
                        'class_variety, cast_size, dyads_touched, '
                        'relation_kinds, protagonist, antagonist); the '
                        'story tiers stand down, admissibility still gates')
    p.add_argument('--scenarios', type=int, metavar='K',
                   help='with --spread: stop after K distinct-behaviour '
                        'scenarios (default: all of them)')
    main(p.parse_args())
