"""Run the outbreak-response topic: a scenario of an epidemic and the
response to it.

Needs no network and no cache on the offline board, so it runs in
seconds:

    python examples/outbreak/main.py
    python examples/outbreak/main.py --horizon 10 --ledger
    python examples/outbreak/main.py --horizon 10 --scenarios 5 \\
        --spread terminal_transmission containment_mode support_source

...and grounds in real OxCGRT, case-series and WHO data when asked:

    python examples/outbreak/main.py --panel VN TH SG KR --as-of 2020-03-15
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
from outbreak import OutbreakTopic  # noqa: E402


def main(args):
    topic = OutbreakTopic(countries=args.panel, as_of=args.as_of,
                          spread=args.spread or ())
    if topic.grounder and args.disease:
        topic.grounder.disease = args.disease
    engine = ScenarioEngine(topic, horizon=args.horizon)

    # artifacts are stamped with the window when there is one, so a
    # grounded run does not overwrite the offline board's files
    stamp = (f'{args.as_of}-h{args.horizon}' if args.panel
             else f'outbreak-h{args.horizon}')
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

    # the board once, then every telling, then how they differ — printed,
    # and kept beside the dump (<stamp>.md). The narration sits fenced so
    # the box tables survive a markdown renderer, and the header carries
    # the day the run actually happened, since the offline board itself
    # carries no date until a grounder gives it one.
    text = scenarios.narrate()
    story = dump[:-3] + '.md'
    with open(story, 'w') as f:
        board = (f'panel {" ".join(args.panel)} as of {args.as_of}'
                 if args.panel else 'offline board')
        f.write(f'# polyscene [topic: outbreak] — {board}, '
                f'horizon {args.horizon}, '
                f'run {date.today().isoformat()}\n\n```text\n{text}\n```\n')
    print(f'story:   {story}')
    print(text)


if __name__ == '__main__':
    p = argparse.ArgumentParser(
        description='A scenario of an outbreak and the response to it — a '
                    'pathogen that moves down travel corridors, the '
                    'authorities that answer it with the OxCGRT and WHO PHSM '
                    'instruments, the neighbours that help or shut the door, '
                    'and the coordinator that can declare an emergency of '
                    'international concern. The engine judging it is the same '
                    'engine, unchanged, that judges a funding squeeze and a '
                    'geopolitical crisis: swap the topic, keep polyscene.')
    p.add_argument('--panel', nargs='+', metavar='ISO2',
                   help='ground the board in real data for this panel of '
                        'countries (ISO-2 codes, e.g. VN TH SG KR): the '
                        'OxCGRT national policy panel for the standing '
                        'measures and the border ladder, a JHU-style '
                        'confirmed-case series for the epidemic and capacity '
                        'ladders, and WHO Disease Outbreak News for which '
                        'pathogen and where it started. Omit for the offline '
                        'hand-written board')
    p.add_argument('--as-of', default='2020-03-15', metavar='YYYY-MM-DD',
                   help='the DATE the board is read at (default 2020-03-15). '
                        'The policy panel runs 2020-01-01 to 2022-12-31 and '
                        'both it and the case series are revised in place, so '
                        'this topic has no "now" — which is what makes it '
                        'backtestable. Ignored without --panel')
    p.add_argument('--disease', metavar='NAME',
                   help='name the pathogen instead of taking it from the most '
                        'recent Disease Outbreak News. Ignored without --panel')
    p.add_argument('--horizon', type=int, default=8,
                   help='story length in beats, a beat being a week '
                        '(default 8; a maximum, not a quota)')
    p.add_argument('--ledger', action='store_true',
                   help="write the solve's machine-readable account beside the dump")
    p.add_argument('--budget', type=float, default=60.0,
                   help='seconds of solving per scenario round (default 60)')
    p.add_argument('--spread', nargs='+', metavar='AXIS',
                   help='generate MANY scenarios, each distinct on these '
                        'feature axes. The engine\'s seven (story_length, '
                        'class_variety, cast_size, dyads_touched, '
                        'relation_kinds, protagonist, antagonist) plus this '
                        "topic's nine: closure_beats, easing_beats, "
                        'net_transmission_drift, opening_transmission, '
                        'terminal_transmission, containment_mode, '
                        'support_source, spread_reach, terminal_stringency')
    p.add_argument('--scenarios', type=int, metavar='K',
                   help='cap on how many scenarios come back, cheapest '
                        'first: with --spread, K distinct-behaviour ones '
                        '(default: all of them). Without --spread there is '
                        'nothing to enumerate: one story, and K is ignored')
    main(p.parse_args())
