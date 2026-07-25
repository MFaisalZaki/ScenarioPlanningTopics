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

    outcome = engine.outcome(budget=args.budget)
    if outcome is None:
        print('no sound story found: the board admits none, or the budget '
              'ran out before the first one (try a higher --budget)')
        return
    if args.ledger:
        lpath = dump[:-3] + '.ledger.json'
        with open(lpath, 'w') as f:
            json.dump(outcome.ledger(), f, indent=1)
        print(f'ledger:  {lpath}')
    print(outcome.narrate())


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
    main(p.parse_args())
