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
                       history_weeks=args.history_weeks,
                       focal=args.focal,
                       antagonist=args.antagonist,
                       ally=args.ally)
    generator = ScenarioEngine(topic, horizon=args.horizon)

    # before solving, the complete clingo-ready program lands in
    # sandbox/, named for the window it tells AND the question asked
    # (horizon, named focal) so distinct runs of one day stop
    # overwriting each other — every solve is reproducible
    # standalone: `clingo sandbox/<name>.lp` (the dump's header
    # carries a no-binary fallback invocation)
    sandbox = os.path.join(HERE, 'sandbox')
    os.makedirs(sandbox, exist_ok=True)
    stamp = (f'{args.as_of or date.today().isoformat()}-h{args.horizon}'
             + (f'-{args.focal}' if args.focal else ''))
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
                                            'the admissible — and with --focal, the telling is that '
                                            'country\'s window, moved with as many counterparts as the '
                                            'world admits. No probability is attached — a scenario is a '
                                            'realistic story, not a forecast.')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', required=True, help='ground the task from GDELT event data of the past week for these countries (ISO-3 codes or full names)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT week at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='story length in beats — each beat is a week (default 5; up to ~13, one quarter, is practical)')
    p.add_argument('--history-weeks', type=int, default=26, help='weeks of GDELT history behind the data-derived rates: per-root rarity and the net ladder drift gate (default 26; 0 disables the walk and prices rarity from the instance week alone)')
    p.add_argument('--focal', metavar='COUNTRY', help='the protagonist (ISO-3 code or full name, one of the --gdelt cast): the story maximizes how many counterparts the focal country\'s standing moves with, and the report names whose week it was (omit and the solver elects one, record-gated: only countries carrying at least half the heaviest country\'s reporting weight may stand)')
    p.add_argument('--antagonist', nargs='+', metavar='COUNTRY', help='the opposing force(s) (needs a focal, each must differ from it): the story must contain at least one serious move by EACH antagonist against the focal, and their dyads carry as much of the telling as the realism families admit (omit and the solver casts one or more from the countries whose dyad with the protagonist reads contested in the week\'s reporting)')
    p.add_argument('--ally', nargs='+', metavar='COUNTRY', help='the supporting cast (needs a focal, each must differ from it): each named ally must help the focal at least once — patronage, an alliance, brokering its dispute, or pressuring its antagonist (omit and the solver casts supporters from the countries whose dyad with the protagonist carries cooperative momentum in the week\'s reporting — only ones whose help lands on the contest)')
    p.add_argument('--ledger', action='store_true', help='write the solve\'s machine-readable account next to the dump (<stamp>.ledger.json): cost vector, roles, premise, per-beat drivers, every implausibility charge — the triage record for reading many runs')
    p.add_argument('--budget', type=float, default=300.0, help='seconds of solving; the best story found stands in if the breadth optimum is not proven in time (default 300)')
    main(p.parse_args())
