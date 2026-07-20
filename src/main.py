import argparse
import os
from datetime import date

from cameo_scenario_generator import CAMEOScenarioGenerator

HERE = os.path.dirname(os.path.abspath(__file__))


def main(args):

    # countries: list, as_of: str, **args
    generator = CAMEOScenarioGenerator(args.gdelt,
                                       as_of=args.as_of,
                                       horizon=args.horizon,
                                       history_weeks=args.history_weeks,
                                       include_utilities=args.utilities,
                                       focal=args.focal,
                                       antagonist=args.antagonist,
                                       assume=args.assume)

    # before solving, the complete clingo-ready program lands in
    # sandbox/, named for the window it tells — every solve is
    # reproducible standalone: `clingo sandbox/<date>.lp` (the dump's
    # header carries a no-binary fallback invocation)
    sandbox = os.path.join(os.path.dirname(HERE), 'sandbox')
    os.makedirs(sandbox, exist_ok=True)
    dump = os.path.join(sandbox, f'{args.as_of or date.today().isoformat()}.lp')
    with open(dump, 'w') as f:
        f.write(generator.lp_program)
    print(f'program: {dump}')

    outcome = generator.outcome(budget=args.budget)
    if outcome is None:
        print("no sound story found: the window admits none, or the budget "
              "ran out before the first one (try a higher --budget)")
        return
    print(outcome.narrate())


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='A realistic scenario of the observed world, as one story: '
                                            'six budgeted implausibility families gate what may be told '
                                            '(src/encodings-v4/), stakes and breadth pick the story among '
                                            'the admissible — and with --focal, the telling is that '
                                            'country\'s window, moved with as many counterparts as the '
                                            'world admits. No probability is attached — a scenario is a '
                                            'realistic story, not a forecast.')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', help='ground the task from GDELT event data of the past week for these countries (ISO-3 codes or full names)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT week at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='story length in beats — each beat is a week (default 5; up to ~13, one quarter, is practical: long horizons pace with quiet-week pauses)')
    p.add_argument('--history-weeks', type=int, default=26, help='weeks of GDELT history behind the realism base rates: the per-level event priors that condition the admissibility floor (default 26; 0 disables the walk and gates against the bare weekly record)')
    p.add_argument('--focal', metavar='COUNTRY', help='the protagonist (ISO-3 code or full name, one of the --gdelt cast): the story maximizes how many counterparts the focal country\'s standing moves with, and the report names whose week it was (omit to ask no focal question)')
    p.add_argument('--antagonist', nargs='+', metavar='COUNTRY', help='the opposing force(s) (needs --focal, each must differ from it): the story must contain at least one serious move by EACH antagonist against the focal, and their dyads carry as much of the telling as the realism families admit')
    p.add_argument('--assume', action='store_true', help='license ONE stated premise the record cannot show — a quiet understanding on a pair, or a government\'s unannounced turn toward calm: the engine solves twice, and the premised story stands only if it strictly beats the premise-free best (the report then opens by stating the assumption; omitted, the record alone gates)')
    p.add_argument('--utilities', action='store_true', help='learn per-country utility weights from the window (revealed preference) and penalize initiator self-harm; the report gains a winners-and-losers ledger')
    p.add_argument('--budget', type=float, default=300.0, help='seconds of solving; the best story found stands in if the breadth optimum is not proven in time (default 300)')
    main(p.parse_args())
