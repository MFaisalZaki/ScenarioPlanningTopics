"""Rolling backtest: the realism-measuring instrument.

For each anchor date T in a range: ground and solve exactly as the
product does (CAMEOScenarioGenerator with the standing question),
then reground the window ending at T + horizon weeks with the same
grounding.lp verdicts (window_relations — one classification path by
construction) and score the story against what actually happened:

- STATE: the predicted end-of-window ladder level per dyad (opening
  verdict + predicted shifts) against the realized verdict — versus
  the PERSISTENCE baseline (predict nothing changes), the score to
  beat in a persistence-heavy world. Talks/partners tie predictions
  score the same way.
- BEATS: each story beat's (CAMEO root, acting pair) against the
  realized event record of the forecast span — did the news report
  that kind of event on that pair at all?
- SURPRISE: how surprising the realized ladder outcome was under the
  model's own transition record (the smoothed -100*log10 weights
  outcome-pricing.lp derives, mirrored here for reporting) — low
  means the week behaved as history said weeks behave.

Usage:
  venv/bin/python src/backtest.py --gdelt USA CHN RUS UKR POL BLR \
      --start 2026-05-01 --end 2026-06-19 [--stride 7] [--horizon 5]
      [--budget 300] [--history-weeks 26] [--out results.json]

Anchors must sit at least horizon weeks in the past — the realized
window needs data. Reruns are network-free once the day cache is
warm."""

import argparse
import json
import math
import sys
from datetime import date, timedelta

from cameo_scenario_generator import CAMEOScenarioGenerator


def predicted_levels(opening, changes, to_code):
    """The story's predicted end-of-window ladder: the opening
    verdicts plus the predicted shifts (change tuples carry task
    names; verdict dicts are ISO-keyed)."""
    end = dict(opening)
    for c in changes:
        if c[0] == 'shift':
            _, a, b, _, to = c
            end[tuple(sorted((to_code(a), to_code(b))))] = to
    return end


def predicted_ties(opening, changes, to_code, rel):
    """The predicted end-of-window tie set for one symmetric tie."""
    end = set(opening)
    for c in changes:
        if c[0] in ('gained', 'lost') and c[1] == rel:
            pair = tuple(sorted((to_code(c[2]), to_code(c[3]))))
            (end.add if c[0] == 'gained' else end.discard)(pair)
    return end


def score_state(pairs, opening, predicted, realized):
    """Exact-level hits per dyad, the model against persistence."""
    return {
        'dyads': len(pairs),
        'hits': sum(predicted.get(p, 'neutral') == realized.get(p, 'neutral')
                    for p in pairs),
        'persistence_hits': sum(
            opening.get(p, 'neutral') == realized.get(p, 'neutral')
            for p in pairs),
        'changed': sum(opening.get(p, 'neutral') != realized.get(p, 'neutral')
                       for p in pairs),
        'predicted_changed': sum(
            opening.get(p, 'neutral') != predicted.get(p, 'neutral')
            for p in pairs)}


def score_ties(pairs, opening, predicted, realized):
    """Membership hits per dyad for one symmetric tie set."""
    return {'hits': sum((p in predicted) == (p in realized) for p in pairs),
            'persistence_hits': sum((p in opening) == (p in realized)
                                    for p in pairs)}


def score_beats(outcome, realized_freq, to_code):
    """Did the realized record report each beat's event class on its
    acting pair? Mutual/domestic kinds check the orientations they
    score on (the OBSERVABLE table's own semantics)."""
    reported = {(a, b, root) for (a, b, root), n in realized_freq.items() if n}
    hits, keys = 0, []
    for ai in outcome.plan.actions:
        base = CAMEOScenarioGenerator.OBSERVABLE.get(
            outcome._base(ai.action.name))
        if base is None:
            continue
        root, kind, mutual = base
        params = [to_code(str(p).removesuffix('-pop'))
                  for p in ai.actual_parameters]
        if kind in ('front', 'solo') or len(params) < 2:
            pair = [(params[0], params[0])]
        elif kind in ('pop_country', 'pop-country'):
            pair = [(params[1], params[1])]
        elif kind in ('country_pop', 'country-pop'):
            pair = [(params[0], params[0])]
        else:
            pair = [(params[0], params[1])]
            if mutual:
                pair.append((params[1], params[0]))
        keys.append((root, pair[0]))
        hits += any((a, b, root) in reported for a, b in pair)
    return {'beats': len(keys), 'hits': hits, 'keys': keys}


def realized_surprise(transitions, opening, realized, pairs):
    """The realized ladder outcome priced by the model's own
    transition record — the smoothed weights outcome-pricing.lp
    derives, mirrored for reporting (smoothing 4: the row's four
    target levels)."""
    ladder = transitions.get('ladder', {})
    total = 0
    for p in pairs:
        frm = opening.get(p, 'neutral')
        row = ladder.get(frm, {})
        row_total = sum(row.values())
        n = row.get(realized.get(p, 'neutral'), 0)
        total += round(-100 * math.log10((n + 1) / (row_total + 4)))
    return total


def run_anchor(countries, anchor, horizon, budget, history_weeks):
    """One prediction, scored. Returns None when the realized window
    has no data yet (anchor too recent) or no story was found."""
    generator = CAMEOScenarioGenerator(countries, as_of=anchor.isoformat(),
                                       horizon=horizon,
                                       history_weeks=history_weeks)
    grounder = generator.gdelt_grounder
    to_code = grounder.to_code
    span_days = grounder.days * horizon
    realized_anchor = anchor + timedelta(days=span_days)
    realized_agg, _, _ = grounder.window_aggregate(realized_anchor,
                                                   grounder.days)
    if not realized_agg:
        print(f'  {anchor}: realized window has no data yet, skipped',
              file=sys.stderr)
        return None
    outcome = generator.outcome(budget=budget)
    if outcome is None:
        print(f'  {anchor}: no sound story within budget', file=sys.stderr)
        return None

    open_l, open_t, open_p = grounder.window_relations(anchor)
    real_l, real_t, real_p = grounder.window_relations(realized_anchor)
    pairs = [tuple(sorted((to_code(a), to_code(b))))
             for i, a in enumerate(countries)
             for b in countries[i + 1:]]
    open_ties = {'talks': {tuple(p) for p in open_t},
                 'partners': {tuple(p) for p in open_p}}
    real_ties = {'talks': {tuple(p) for p in real_t},
                 'partners': {tuple(p) for p in real_p}}

    result = {
        'anchor': anchor.isoformat(),
        'surprise': outcome.surprise,
        'story': [f'{name}({", ".join(args)})'
                  for name, args in ((outcome._base(ai.action.name),
                                      [str(p) for p in ai.actual_parameters])
                                     for ai in outcome.plan.actions)],
        'state': score_state(pairs, open_l,
                             predicted_levels(open_l, outcome.changes,
                                              to_code),
                             real_l),
        'ties': {rel: score_ties(pairs, open_ties[rel],
                                 predicted_ties(open_ties[rel],
                                                outcome.changes, to_code,
                                                rel),
                                 real_ties[rel])
                 for rel in ('talks', 'partners')},
        'beats': score_beats(outcome,
                             grounder.window_frequencies(realized_anchor,
                                                         span_days),
                             to_code)}
    transitions = getattr(generator.task, 'transition_record', None)
    if transitions:
        result['realized_outcome_surprise'] = realized_surprise(
            transitions, open_l, real_l, pairs)
    return result


def summarize(results):
    """Pooled hit rates across anchors, the model against persistence."""
    tally = lambda path: sum(r[path[0]][path[1]] if len(path) == 2
                             else r[path[0]][path[1]][path[2]]
                             for r in results)
    dyads = tally(('state', 'dyads'))
    beats = tally(('beats', 'beats'))
    return {
        'anchors': len(results),
        'state_hit_rate': tally(('state', 'hits')) / dyads if dyads else None,
        'persistence_hit_rate': (tally(('state', 'persistence_hits')) / dyads
                                 if dyads else None),
        'changed_dyads': tally(('state', 'changed')),
        'predicted_changed_dyads': tally(('state', 'predicted_changed')),
        'tie_hit_rate': {rel: tally(('ties', rel, 'hits')) / dyads
                         for rel in ('talks', 'partners')} if dyads else None,
        'beat_hit_rate': tally(('beats', 'hits')) / beats if beats else None}


def main(args):
    start, end = date.fromisoformat(args.start), date.fromisoformat(args.end)
    results = []
    anchor = start
    while anchor <= end:
        print(f'anchor {anchor}...', file=sys.stderr)
        result = run_anchor(args.gdelt, anchor, args.horizon, args.budget,
                            args.history_weeks)
        if result is not None:
            results.append(result)
        anchor += timedelta(days=args.stride)
    report = {'summary': summarize(results), 'anchors': results}
    print(json.dumps(report['summary'], indent=2))
    if args.out:
        with open(args.out, 'w') as f:
            json.dump(report, f, indent=1)
        print(f'results: {args.out}', file=sys.stderr)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0],
                                epilog='See the module docstring for the scoring.')
    p.add_argument('--gdelt', nargs='+', required=True, metavar='COUNTRY')
    p.add_argument('--start', required=True, metavar='YYYY-MM-DD')
    p.add_argument('--end', required=True, metavar='YYYY-MM-DD')
    p.add_argument('--stride', type=int, default=7, help='days between anchors (default 7)')
    p.add_argument('--horizon', type=int, default=5, help='story length in beats/weeks (default 5)')
    p.add_argument('--budget', type=float, default=300.0, help='solve seconds per anchor (default 300)')
    p.add_argument('--history-weeks', type=int, default=26, help='weeks behind the base rates (default 26; 0 = bare record pricing)')
    p.add_argument('--out', metavar='PATH', help='write the full per-anchor results as JSON')
    main(p.parse_args())
