import argparse
import os

from globals import CAMEO_V7, CAMEO_V8
from gdelt_grounding import GdeltGrounder
from asp_scenario_generator import ASPScenarioGenerator


def main(args):

    # ground the GDELT data into a PDDL problem file
    grounder = GdeltGrounder(args.gdelt, days=args.days, as_of=args.as_of)
    task = grounder.ground(args.domain)

    # solve for the single most plausible sound story of the window
    outcome = ASPScenarioGenerator(task, horizon=args.horizon, gdelt_grounder=grounder).outcome(
        budget=args.budget)
    if outcome is None:
        print('no sound story exists for this window')
        return
    print(outcome.narrate())
    print(f'probability ~ {outcome.probability():.2e}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='The most plausible outcome of the observed world, as one story.')

    p.add_argument('--domain', default=os.path.join(CAMEO_V8, 'domain.pddl'), help='domain PDDL (default: cameo-v8, the live model)')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', help='ground the task from GDELT event data for these countries (ISO-3 codes or full names)')
    p.add_argument('--days', type=int, default=7, help='GDELT lookback window in days (default 7)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT window at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='story length in beats (default 5)')
    p.add_argument('--budget', type=float, default=30.0, help='seconds of optimization; the best story found stands in if the optimum is not proven in time (default 30)')
    args = p.parse_args()
    main(args)
