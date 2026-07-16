import argparse
import os

from globals import CAMEO_V7, CAMEO_V8
from gdelt_grounding import GdeltGrounder
from asp_scenario_generator import ASPScenarioGenerator, RawEnumeration


def main(args):

    # Step one, ground the GDELT data into a PDDL problem file
    grounder = GdeltGrounder(args.gdelt, days=args.days, as_of=args.as_of)
    task = grounder.ground(args.domain)

    # Step two, enumerate scenarios: sound stories over the horizon
    # window (the grounder already picked the focal question; --focal
    # reframes the run)
    if args.focal:
        task.focal = tuple(args.focal)
    if task.focal:
        print(f'focal question: whither {task.focal[0]}-{task.focal[1]}?')
    generator = RawEnumeration if args.raw else ASPScenarioGenerator
    planner = generator(task, horizon=args.horizon, project=args.project)
    scenarios = planner.scenarios(k=args.k, validate=False)

    # Step three, score each scenario against the observed event record
    # and keep the best witness per behaviour class — two futures that
    # end the same way are one scenario (raw mode carries no signatures,
    # so every story stands alone there)
    events = grounder.event_frequencies()
    classes = {}
    for i, s in enumerate(scenarios):
        rank = s.score(events)
        key = s.signature or i
        if key not in classes or rank > classes[key][0]:
            classes[key] = (rank, s)
    ranked = sorted(classes.values(), key=lambda pair: -pair[0])

    print(f'{len(scenarios)} stories in {len(classes)} behaviour classes')
    for i, (rank, s) in enumerate(ranked[:args.top], 1):
        ok, reason = planner.planner.validate(s.plan)
        assert ok, f'ASP model failed UP validation: {reason}'
        header = f'== scenario {i} | score {rank:.2f}'
        if s.penalties:
            header += ' | priced: ' + ', '.join(sorted({r for r, _, _ in s.penalties}))
        print(f'\n{header} ==')
        print(s.narrate())
        if s.signature:
            print(f'End state: {s.end_state()}.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Sound scenario generation over the ASP behaviour space.')

    p.add_argument('--domain', default=os.path.join(CAMEO_V8, 'domain.pddl'), help='domain PDDL (default: cameo-v8, the live model)')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', help='ground a fresh task from GDELT event data for these countries (ISO-3 codes or full names) and plan from it')
    p.add_argument('--days', type=int, default=7, help='GDELT lookback window in days (default 7)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT window at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='scenario window in beats (default 5); stories may end earlier, at a landmark')
    p.add_argument('--k', type=int, default=2000, help='cap the number of models to enumerate (default 2000)')
    p.add_argument('--top', type=int, default=10, help='behaviour classes to print (default 10)')
    p.add_argument('--focal', nargs=2, metavar=('A', 'B'), help='the focal dyad (PDDL object names); default: the worst dyad of the opening state')
    p.add_argument('--project', action='store_true', help='enumerate one model per behaviour class (clingo --project) instead of sampling')
    p.add_argument('--raw', action='store_true', help='raw plan enumeration: no scenario encodings, fixed-length plans')
    args = p.parse_args()
    main(args)
