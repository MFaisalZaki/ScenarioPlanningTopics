import argparse
import json
import os
from datetime import date

from globals import CAMEO_V7, CAMEO_V12
from gdelt_grounding import GdeltGrounder
from asp_scenario_generator import ASPScenarioGenerator
from scenario import Scenario
from transition_stats import TransitionEstimator
from utility_stats import UtilityEstimator

HERE = os.path.dirname(os.path.abspath(__file__))

# windows pooled by the auto-estimators (one estimation per
# (end, window) key, cached next to the GDELT day files)
AUTO_WEEKS = 13


def _auto_estimated(cache_name, build):
    """Estimator artifacts cached in the GDELT cache directory:
    build() once per key, reuse thereafter."""
    path = GdeltGrounder.CACHE_DIR / cache_name
    if path.exists():
        with open(path) as f:
            return json.load(f)
    GdeltGrounder.CACHE_DIR.mkdir(exist_ok=True)
    data = build()
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)
    return data


def auto_utilities(days, as_of):
    """Fitted utility weights for windows ending at as_of (default:
    today): revealed-preference estimation over the full country pool,
    shrunk toward the example profile — estimated once per key,
    cached."""
    end = as_of or date.today().isoformat()

    def build():
        print(f'fitting utilities from {AUTO_WEEKS} windows ending {end} '
              f'(one-time; cached for reuse)...')
        with open(os.path.join(HERE, 'utilities-example.json')) as f:
            prior = json.load(f).get('default', {})
        return UtilityEstimator(weeks=AUTO_WEEKS, days=days, as_of=end,
                                prior=prior).estimate().weights()

    return _auto_estimated(f'utilities-{end}-{days}d{AUTO_WEEKS}w.json',
                           build)


def auto_transitions(days, as_of):
    """Pooled dyad-state transition counts for windows ending at as_of
    — estimated once per key, cached."""
    end = as_of or date.today().isoformat()

    def build():
        print(f'pooling transitions from {AUTO_WEEKS} windows ending {end} '
              f'(one-time; cached for reuse)...')
        return TransitionEstimator(weeks=AUTO_WEEKS, days=days,
                                   as_of=end).estimate().record()

    return _auto_estimated(f'transitions-{end}-{days}d{AUTO_WEEKS}w.json',
                           build)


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
    if args.transitions == 'auto':
        task.transition_record = auto_transitions(args.days, args.as_of)
    elif args.transitions:
        with open(args.transitions) as f:
            task.transition_record = json.load(f)
    if args.utilities == 'auto':
        raw = auto_utilities(args.days, args.as_of)
    elif args.utilities and args.utilities != 'off':
        with open(args.utilities) as f:
            raw = json.load(f)
    else:
        raw = None
    if raw:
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
    p.add_argument('--transitions', metavar='JSON|auto', help='price every dyad\'s net weekly outcome by its measured transition probability, above the beat-level surprise — the reported probability becomes the weekly outcome\'s (persistence-heavy: the forecast mode). \'auto\' estimates from recent windows and caches; a path uses a transition_stats.py file; default: off')
    p.add_argument('--shape', action='append', choices=('escalation', 'crisis_diplomacy', 'multi_theater', 'plot'), help='constrain the story to this narrative shape (repeatable, composable): escalation — tension only rises and somewhere it rose; crisis_diplomacy — an escalation is answered on its own dyad; multi_theater — two beats share no participant; plot — every beat writes part of the week\'s net changes or feeds a later justified beat')
    p.add_argument('--utilities', metavar='JSON|auto|off', default='auto', help='country utility weights: beats that leave their own initiator worse off are priced in proportion to the loss, and the report gains a winners-and-losers ledger. \'auto\' (the default) fits the weights from recent GDELT behavior (revealed preference, cached after the first run); \'off\' disables rational-actor pricing; a path uses a weights JSON ({"default": {feature: weight}, "COUNTRY": overrides}). When on, the reported probability is a conviction score (surprise + scaled irrationality), no longer a pure likelihood')
    p.add_argument('--utility-scale', type=int, default=1, help='surprise units per utility point lost by a beat\'s initiator (default 1); only meaningful with --utilities')
    p.add_argument('--focal', metavar='COUNTRY', help='focus on this country (ISO-3 code or full name): find the most plausible story in which its relation to someone has changed by the end, and report every relation that moved. Pass \'auto\' to let the solver ELECT the focal country — the member of the world whose standing most plausibly changes this window')
    p.add_argument('--maximize-shifts', action='store_true', help='with --focal: shift the security ladder between the focal country and as many countries as possible, and only then prefer the plausible — breadth outranks probability')
    args = p.parse_args()
    if args.focal and not args.gdelt:
        p.error('--focal needs --gdelt: the focal country is one member of a grounded world')
    if args.maximize_shifts and not args.focal:
        p.error('--maximize-shifts needs --focal: the breadth objective counts the focal ladder')
    main(args)
