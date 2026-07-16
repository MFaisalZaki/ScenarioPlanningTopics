import argparse
import os

from globals import CAMEO_V7, CAMEO_V8
from gdelt_grounding import GdeltGrounder
from asp_diverse_planner import ASPDiversePlanner
from scenario import Scenario

def main(args):

    # Step one, ground the GDELT data into a PDDL problem file
    grounder = GdeltGrounder(args.gdelt, days=args.days, as_of=args.as_of)
    task = grounder.ground(args.domain)

    # Step two, generate diverse plans
    planner = ASPDiversePlanner(task, horizon=args.horizon)
    plans = planner.plans(k=args.k)

    # Step three, read each plan as a scenario: narrate and score it
    events = grounder.event_frequencies()
    scenarios = sorted((Scenario(task, plan) for plan in plans),
                       key=lambda s: s.probability(events), reverse=True)
    for i, s in enumerate(scenarios, 1):
        print(f'\n== scenario {i} | probability {s.probability(events):.3e} ==')
        print(s.narrate())
    pass


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Diverse scenario generation over the ASP behaviour space.')
    
    p.add_argument('--domain', default=os.path.join(CAMEO_V8, 'domain.pddl'), help='domain PDDL (default: cameo-v8, the live model)')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', help='ground a fresh task from GDELT event data for these countries (ISO-3 codes or full names) and plan from it')
    p.add_argument('--days', type=int, default=7, help='GDELT lookback window in days (default 7)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT window at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='plan horizon in steps (default 5)')
    p.add_argument('--k', type=int, default=None, help='cap the number of plans to generate (default: all)')
    args = p.parse_args()
    main(args)
