import argparse
import json
import os

from globals import CAMEO_V7, CAMEO_V12
from gdelt_grounding import GdeltGrounder
from asp_scenario_generator import ASPScenarioGenerator
from scenario import Scenario


def main(args):

    # the focal country is one member of the grounded world ('auto'
    # asks the solver to elect it instead)
    countries = list(args.gdelt)
    focal_code = None
    if args.focal and args.focal != 'auto':
        focal_code = GdeltGrounder.to_code(args.focal)
        if focal_code not in [GdeltGrounder.to_code(c) for c in countries]:
            countries.append(focal_code)

    # ground the GDELT data into a PDDL problem file
    grounder = GdeltGrounder(countries, days=args.days, as_of=args.as_of)
    task = grounder.ground(args.domain)
    if focal_code:
        task.focal = grounder.pddl_name(focal_code)
        task.maximize_shifts = args.maximize_shifts
    elif args.focal == 'auto':
        task.elect_focal = True
        task.maximize_shifts = args.maximize_shifts
    if args.quiet_cost is not None:
        task.quiet_cost = args.quiet_cost
    if args.transitions:
        with open(args.transitions) as f:
            task.transition_record = json.load(f)
    if args.utilities:
        with open(args.utilities) as f:
            raw = json.load(f)
        task.utility_record = {
            k if k == 'default'
            else GdeltGrounder.pddl_name(GdeltGrounder.to_code(k)): v
            for k, v in raw.items()}
        task.utility_scale = args.utility_scale
    task.shapes = args.shape or []

    # solve for the single most plausible sound story of the window
    outcome = ASPScenarioGenerator(task, horizon=args.horizon, gdelt_grounder=grounder).outcome(
        budget=args.budget)
    if outcome is None:
        if focal_code:
            print(f"no sound story changes {Scenario.pretty(task.focal)}'s "
                  f"standing with anyone within the window")
        else:
            print('no sound story exists for this window')
        return
    print(outcome.narrate())
    print(f'probability ~ {outcome.probability():.2e}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='The most plausible outcome of the observed world, as one story.')

    p.add_argument('--domain', default=os.path.join(CAMEO_V12, 'domain.pddl'), help='domain PDDL (default: cameo-v12, the live model)')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', help='ground the task from GDELT event data for these countries (ISO-3 codes or full names)')
    p.add_argument('--days', type=int, default=7, help='GDELT lookback window in days (default 7)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT window at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='story length in beats (default 5)')
    p.add_argument('--budget', type=float, default=30.0, help='seconds of optimization; the best story found stands in if the optimum is not proven in time (default 30)')
    p.add_argument('--quiet-cost', type=int, help='surprise price of each quiet beat (-100*log10 of its probability): stopping early is no longer free, so busy windows extend the story (default: quiet is free)')
    p.add_argument('--transitions', metavar='JSON', help='transition-frequency file from transition_stats.py: price every dyad\'s net weekly outcome by its measured probability, above the beat-level surprise — the reported probability becomes the weekly outcome\'s')
    p.add_argument('--shape', action='append', choices=('escalation', 'crisis_diplomacy', 'multi_theater', 'plot'), help='constrain the story to this narrative shape (repeatable, composable): escalation — tension only rises and somewhere it rose; crisis_diplomacy — an escalation is answered on its own dyad; multi_theater — two beats share no participant; plot — every beat writes part of the week\'s net changes or feeds a later justified beat')
    p.add_argument('--utilities', metavar='JSON', help='country utility weights ({"default": {feature: weight}, "COUNTRY": overrides}): beats that leave their own initiator worse off are priced in proportion to the loss, and the report gains a winners-and-losers ledger. With this on, the reported probability is a conviction score (surprise + scaled irrationality), no longer a pure likelihood')
    p.add_argument('--utility-scale', type=int, default=1, help='surprise units per utility point lost by a beat\'s initiator (default 1); only meaningful with --utilities')
    p.add_argument('--focal', metavar='COUNTRY', help='focus on this country (ISO-3 code or full name): find the most plausible story in which its relation to someone has changed by the end, and report every relation that moved. Pass \'auto\' to let the solver ELECT the focal country — the member of the world whose standing most plausibly changes this window')
    p.add_argument('--maximize-shifts', action='store_true', help='with --focal: shift the security ladder between the focal country and as many countries as possible, and only then prefer the plausible — breadth outranks probability')
    args = p.parse_args()
    if args.focal and not args.gdelt:
        p.error('--focal needs --gdelt: the focal country is one member of a grounded world')
    if args.maximize_shifts and not args.focal:
        p.error('--maximize-shifts needs --focal: the breadth objective counts the focal ladder')
    main(args)
