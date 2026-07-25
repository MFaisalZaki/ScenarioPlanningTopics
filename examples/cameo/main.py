import argparse
import json
import os
import sys
from datetime import date

from polyscene import ScenarioEngine

HERE = os.path.dirname(os.path.abspath(__file__))

# run me from anywhere: `python .../examples/cameo/main.py`. The topic is
# the package this file sits in, so its PARENT is what goes on the path —
# polyscene itself is pip-installed and needs no help.
sys.path.insert(0, os.path.dirname(HERE))
from cameo import CameoTopic  # noqa: E402


def main(args):

    # the world (a topic) and the machine that tells stories about it
    topic = CameoTopic(args.gdelt,
                       as_of=args.as_of,
                       history_weeks=args.history_weeks)
    generator = ScenarioEngine(topic, horizon=args.horizon)

    # before solving, the complete clingo-ready program lands in
    # sandbox/, named for the window it tells and its horizon so
    # distinct runs of one day stop overwriting each other — every
    # solve is reproducible standalone: `clingo sandbox/<name>.lp`
    # (the dump's header carries a no-binary fallback invocation)
    sandbox = os.path.join(HERE, 'sandbox')
    os.makedirs(sandbox, exist_ok=True)
    stamp = f'{args.as_of or date.today().isoformat()}-h{args.horizon}'
    dump = os.path.join(sandbox, f'{stamp}.lp')
    with open(dump, 'w') as f:
        f.write(generator.lp_program)
    print(f'program: {dump}')

    outcome = generator.outcome(budget=args.budget)
    if outcome is None:
        print("no sound story found: the window admits none, or the budget "
              "ran out before the first one (try a higher --budget)")
        return
    if args.ledger:
        lpath = dump[:-3] + '.ledger.json'
        with open(lpath, 'w') as f:
            json.dump(outcome.ledger(), f, indent=1)
        print(f'ledger:  {lpath}')
    print(outcome.narrate())


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='A realistic scenario of the observed world, as one story: '
                                            'six budgeted implausibility families gate what may be told '
                                            '(the polyscene engine + the cameo topic), stakes and breadth pick the story among '
                                            'the admissible; the solver itself elects the protagonist, '
                                            'the opposition and the supporting cast, record-gated. '
                                            'No probability is attached — a scenario is a '
                                            'realistic story, not a forecast.')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', required=True, help='ground the task from GDELT event data of the past week for these countries (ISO-3 codes or full names)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT week at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='story length in beats — each beat is a week (default 5; up to ~13, one quarter, is practical)')
    p.add_argument('--history-weeks', type=int, default=0, help='weeks of GDELT history behind the data-derived rates: per-root rarity and the net ladder drift gate (default 26; 0 disables the walk and prices rarity from the instance week alone)')
    p.add_argument('--ledger', action='store_true', help='write the solve\'s machine-readable account next to the dump (<stamp>.ledger.json): cost vector, roles, premise, per-beat drivers, every implausibility charge — the triage record for reading many runs')
    p.add_argument('--budget', type=float, default=300.0, help='seconds of solving; the best story found stands in if the breadth optimum is not proven in time (default 300)')
    main(p.parse_args())
