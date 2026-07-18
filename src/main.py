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
    # under outcome pricing (--history-weeks > 0) the top cost level —
    # what Scenario.surprise decodes — is the window OUTCOME's
    # probability, not the telling's
    label = ('outcome probability'
             if getattr(generator.task, 'transition_record', None)
             else 'probability')
    print(f'{label} ~ {outcome.probability():.2e}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='The most plausible outcome of the observed world, as one story: '
                                            'the solver elects the focal country, breadth outranks probability, '
                                            'and all four narrative shapes hold (src/encodings/defaults.lp).')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', help='ground the task from GDELT event data of the past week for these countries (ISO-3 codes or full names)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT week at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='story length in beats — each beat is a week (default 5; up to ~13, one quarter, is practical: long horizons pace with priced quiet weeks)')
    p.add_argument('--history-weeks', type=int, default=26, help='weeks of GDELT history behind the realism base rates: per-level event priors, the quiet share, and the ladder/tie transition rates that price the weekly outcome (default 26; 0 disables the walk and prices against the bare weekly record)')
    p.add_argument('--utilities', action='store_true', help='learn per-country utility weights from the window (revealed preference) and price initiator self-harm; the report gains a winners-and-losers ledger')
    p.add_argument('--budget', type=float, default=300.0, help='seconds of optimization; the best story found stands in if the optimum is not proven in time (default 300: under the full standing question the FIRST story alone can take ~4 min on real worlds)')
    main(p.parse_args())
