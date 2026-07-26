"""Run the macro-financial topic: a scenario of a funding squeeze.

Needs no network and no cache — the board is written by hand in this
increment — so it runs in seconds:

    python examples/macrofin/main.py
    python examples/macrofin/main.py --horizon 8 --ledger
    python examples/macrofin/main.py --horizon 8 --scenarios 5 \\
        --spread terminal_funding_state resolution_mode backstop_source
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
from macrofin import MacrofinTopic  # noqa: E402


def main(args):
    topic = MacrofinTopic(countries=args.bis, as_of=args.as_of,
                          spread=args.spread or ())
    engine = ScenarioEngine(topic, horizon=args.horizon)

    # artifacts are stamped with the window when there is one, so a
    # grounded run does not overwrite the offline board's files
    stamp = (f'{args.as_of}-h{args.horizon}' if args.bis
             else f'macrofin-h{args.horizon}')
    sandbox = os.path.join(HERE, 'sandbox')
    os.makedirs(sandbox, exist_ok=True)
    dump = os.path.join(sandbox, f'{stamp}.lp')
    with open(dump, 'w') as f:
        f.write(engine.lp_program)
    print(f'program: {dump}')

    scenarios = engine.outcome(budget=args.budget, k=args.scenarios)
    if not scenarios:
        print('no sound story found: the board admits none, or the budget '
              'ran out before the first one (try a higher --budget)')
        return
    if args.ledger:
        lpath = dump[:-3] + '.ledger.json'
        with open(lpath, 'w') as f:
            json.dump(scenarios.ledger() if len(scenarios) > 1
                      else scenarios[0].ledger(), f, indent=1)
        print(f'ledger:  {lpath}')

    # the board once, then every telling, then how they differ —
    # printed, and kept beside the dump (<stamp>.md). The narration sits
    # fenced so the box tables survive a markdown renderer, and the
    # header carries the day the run actually happened, since the board
    # itself carries no date until a grounder gives it one.
    text = scenarios.narrate()
    story = dump[:-3] + '.md'
    with open(story, 'w') as f:
        board = (f'panel {" ".join(args.bis)} as of {args.as_of}'
                 if args.bis else 'offline board')
        f.write(f'# polyscene [topic: macrofin] — {board}, '
                f'horizon {args.horizon}, '
                f'run {date.today().isoformat()}\n\n```text\n{text}\n```\n')
    print(f'story:   {story}')
    print(text)


if __name__ == '__main__':
    p = argparse.ArgumentParser(
        description='A scenario of a macro-financial crisis — a small open '
                    'economy in a credit boom, the funding market that can '
                    'turn on it, the peers and the program provider that '
                    'can backstop it. The engine judging it is the same '
                    'engine, unchanged, that judges a geopolitical crisis '
                    'and a product launch: swap the topic, keep polyscene.')
    p.add_argument('--bis', nargs='+', metavar='ISO2',
                   help='ground the board in real data for this panel of '
                        'economies (ISO-2 codes, e.g. TR ES US DE): the BIS '
                        'bulk statistics for the credit gap, debt service, '
                        'government credit and the bilateral claims matrix, '
                        'plus World Bank reserves. Omit for the offline '
                        'hand-written board')
    p.add_argument('--as-of', default='2018-Q2', metavar='YYYY-Qn',
                   help='the QUARTER the board is read at (default 2018-Q2). '
                        'Published macro series lag by quarters and the '
                        'crisis catalogue is retrospective, so this topic '
                        'has no "now" — which is what makes it '
                        'backtestable. Ignored without --bis')
    p.add_argument('--horizon', type=int, default=7,
                   help='story length in beats, a beat being a month '
                        '(default 7; a maximum, not a quota)')
    p.add_argument('--ledger', action='store_true',
                   help="write the solve's machine-readable account beside the dump")
    p.add_argument('--budget', type=float, default=60.0,
                   help='seconds of solving per scenario round (default 60)')
    p.add_argument('--spread', nargs='+', metavar='AXIS',
                   help='generate MANY scenarios, each distinct on these '
                        'feature axes. The engine\'s seven (story_length, '
                        'class_variety, cast_size, dyads_touched, '
                        'relation_kinds, protagonist, antagonist) plus this '
                        'topic\'s nine: tightening_beats, loosening_beats, '
                        'net_confidence_drift, opening_condition, '
                        'terminal_condition, terminal_funding_state, '
                        'resolution_mode, backstop_source, contagion_reach')
    p.add_argument('--scenarios', type=int, metavar='K',
                   help='cap on how many scenarios come back, cheapest '
                        'first: with --spread, K distinct-behaviour ones '
                        '(default: all of them). Without --spread there is '
                        'nothing to enumerate: one story, and K is ignored')
    main(p.parse_args())
