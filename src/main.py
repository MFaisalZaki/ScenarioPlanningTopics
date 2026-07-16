import argparse
import os
import re

from globals import CAMEO_V7, CAMEO_V8
from gdelt_grounding import GdeltGrounder
from asp_scenario_generator import ASPScenarioGenerator, SurpriseMinimizer


def outcome_phrase(symbol):
    """A stance-change outcome atom as prose: sigShift(a, b, from, to),
    sigNewTie(a, b), sigCutTie(a, b)."""
    text = str(symbol)
    names = [n.replace('_', ' ') for n in re.findall(r'constant\("([^"]+)"\)', text)]
    pair = f'{names[0]} / {names[1]}'
    if text.startswith('sigShift'):
        frm, to = re.findall(r'"(neutral|tense|hostile|in_conflict)"', text)
        arrow = f'{frm.replace("_", " ")} -> {to.replace("_", " ")}'
        return f'{pair}: {arrow}' + (' (war)' if to == 'in_conflict' else '')
    if text.startswith('sigNewTie'):
        return f'{pair}: new trade ties'
    return f'{pair}: ties severed'


def outlook_mode(task, args):
    """The outcome-first product: every possible stance change ranked by
    its most plausible realizing story."""
    events = task.event_record
    minimizer = SurpriseMinimizer(task, horizon=args.horizon)
    outlook = minimizer.outlook(budget=args.budget)
    print(f'{len(outlook)} reachable stance changes, most likely first:')
    for symbol, s in outlook:
        print(f'  {outcome_phrase(symbol):<55} '
              f'surprise {s.surprise:>4}   p {s.probability(events):.2e}')
    for i, (symbol, s) in enumerate(outlook[:args.top], 1):
        print(f'\n== outcome {i}: {outcome_phrase(symbol)} ==')
        print(s.narrate())
        print(f'End state: {s.end_state()}.')


def slate_mode(task, args):
    """The story-slate product: harvest sound stories (sweeping every
    question, or the pinned one), keep the best witness per (question,
    behaviour class), and present the top classes re-told at their most
    plausible."""
    events = task.event_record
    planner = ASPScenarioGenerator(task, horizon=args.horizon)
    if args.focal:
        scenarios = planner.scenarios(k=args.k, validate=False)
    else:
        scenarios = planner.sweep(k=args.k, validate=False)

    classes = {}
    for i, s in enumerate(scenarios):
        rank = s.score(events)
        key = (s.question, s.behaviour) if s.behaviour else i
        if key not in classes or rank > classes[key][0]:
            classes[key] = (rank, s)
    ranked = sorted(classes.values(), key=lambda pair: -pair[0])

    questions = sorted({s.question for _, s in ranked if s.question})
    print(f'{len(scenarios)} stories in {len(classes)} classes, raising '
          f'{len(questions)} questions: '
          + ('; '.join(f'{a}-{b}' for a, b in questions) or '(none)'))

    # the sampled witness of a class is search-order arbitrary — re-tell
    # each presented class at its most plausible
    polisher = SurpriseMinimizer(task, horizon=args.horizon)
    polished = sorted(((s.score(events), s)
                       for s in (polisher.best_witness(s)
                                 for _, s in ranked[:args.top])),
                      key=lambda pair: -pair[0])
    for i, (rank, s) in enumerate(polished, 1):
        ok, reason = planner.planner.validate(s.plan)
        assert ok, f'ASP model failed UP validation: {reason}'
        header = f'== scenario {i} | score {rank:.2f}'
        if s.penalties:
            header += ' | priced: ' + ', '.join(sorted({r for r, _, _ in s.penalties}))
        print(f'\n{header} ==')
        print(s.narrate())
        if s.signature:
            print(f'End state: {s.end_state()}.')


def main(args):

    # Step one, ground the GDELT data into a PDDL problem file
    grounder = GdeltGrounder(args.gdelt, days=args.days, as_of=args.as_of)
    task = grounder.ground(args.domain)

    # Step two, answer. Default: the outcome-first outlook — which
    # stances are likely to change, probability-first. --slate harvests
    # the diverse story slates instead; --focal pins the slate to one
    # question when an analyst insists on asking
    if args.focal:
        task.focal = tuple(args.focal)
        print(f'pinned question: whither {task.focal[0]}-{task.focal[1]}?')
    if args.slate or args.focal:
        slate_mode(task, args)
    else:
        outlook_mode(task, args)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Sound scenario generation over the ASP behaviour space.')

    p.add_argument('--domain', default=os.path.join(CAMEO_V8, 'domain.pddl'), help='domain PDDL (default: cameo-v8, the live model)')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', help='ground a fresh task from GDELT event data for these countries (ISO-3 codes or full names) and plan from it')
    p.add_argument('--days', type=int, default=7, help='GDELT lookback window in days (default 7)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD', help='anchor the GDELT window at this date instead of today (reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=5, help='scenario window in beats (default 5); stories may end earlier, at a landmark')
    p.add_argument('--k', type=int, default=2000, help='cap the number of models to enumerate in slate mode (default 2000)')
    p.add_argument('--top', type=int, default=10, help='outcomes / behaviour classes to print in full (default 10)')
    p.add_argument('--budget', type=float, default=5.0, help='seconds of optimization per outcome in outlook mode (default 5)')
    p.add_argument('--slate', action='store_true', help='harvest diverse story slates (sweeping every question) instead of the outlook')
    p.add_argument('--focal', nargs=2, metavar=('A', 'B'), help='pin the slate to this focal dyad (PDDL object names)')
    args = p.parse_args()
    main(args)
