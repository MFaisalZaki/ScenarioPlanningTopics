import argparse
import os
from datetime import date

from globals import CAMEO_V12
from gdelt_grounding import GdeltGrounder
from asp_scenario_generator import CAMEOScenarioGenerator

HERE = os.path.dirname(os.path.abspath(__file__))


def main(args):

    # one call: the grounded window, its observed record and its
    # utility weights all on the task (estimation and cache live in
    # GdeltGrounder)
    grounder = GdeltGrounder(args.gdelt, as_of=args.as_of)
    task = grounder.ground(args.domain, utilities='off')

    # the standing question — elected focal, breadth, all four
    # narrative shapes — is encoding-level (src/encodings/defaults.lp)
    generator = CAMEOScenarioGenerator(task, horizon=args.horizon,
                                     gdelt_grounder=grounder)

    # before solving, the complete clingo-ready program lands in
    # sandbox/, named for the window it tells — every solve is
    # reproducible standalone: `clingo sandbox/<date>.lp` (the dump's
    # header carries a no-binary fallback invocation)
    sandbox = os.path.join(os.path.dirname(HERE), 'sandbox')
    os.makedirs(sandbox, exist_ok=True)
    dump = os.path.join(sandbox,
                        f'{args.as_of or date.today().isoformat()}.lp')
    generator.dump_lp_program(dump)
    print(f'program: {dump}')

    outcome = generator.outcome(budget=args.budget)
    if outcome is None:
        print("no sound story found: the window admits none, or the budget "
              "ran out before the first one (try a higher --budget)")
        return
    print(outcome.narrate())
    print(f'probability ~ {outcome.probability():.2e}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='The most plausible outcome of the observed world, as one story: '
                                            'the solver elects the focal country, breadth outranks probability, '
                                            'and all four narrative shapes hold (src/encodings/defaults.lp).')

    p.add_argument('--domain', default=os.path.join(CAMEO_V12, 'domain.pddl'), help='domain PDDL (default: cameo-v12, the live model)')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', help='ground the task from GDELT event data of the past week for these countries (ISO-3 codes or full names)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT week at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='story length in beats (default 5)')
    p.add_argument('--budget', type=float, default=300.0, help='seconds of optimization; the best story found stands in if the optimum is not proven in time (default 300: under the full standing question the FIRST story alone can take ~4 min on real worlds)')
    main(p.parse_args())
