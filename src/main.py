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
                                       include_utilities=args.utilities)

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
                                            'the solver elects the focal country, breadth is the objective, '
                                            'all four narrative shapes hold, and every beat stays inside the '
                                            'realism envelope of the news record (src/encodings/defaults.lp). '
                                            'No probability is attached — a scenario is a realistic story, '
                                            'not a forecast.')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', help='ground the task from GDELT event data of the past week for these countries (ISO-3 codes or full names)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT week at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='story length in beats — each beat is a week (default 5; up to ~13, one quarter, is practical: long horizons pace with quiet-week pauses)')
    p.add_argument('--history-weeks', type=int, default=26, help='weeks of GDELT history behind the realism base rates: the per-level event priors that condition the admissibility floor (default 26; 0 disables the walk and gates against the bare weekly record)')
    p.add_argument('--utilities', action='store_true', help='learn per-country utility weights from the window (revealed preference) and penalize initiator self-harm; the report gains a winners-and-losers ledger')
    p.add_argument('--budget', type=float, default=300.0, help='seconds of solving; the best story found stands in if the breadth optimum is not proven in time (default 300)')
    main(p.parse_args())
