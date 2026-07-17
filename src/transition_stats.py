"""Estimate week-over-week dyad-state transition frequencies from
GDELT history — the outcome-pricing weights.

Walks N+1 consecutive window boundaries (spaced --days apart, so the
windows tile), classifies every country pair's dyadic state at each
boundary with GdeltGrounder.dyad_relations — the same classifier,
thin-dyad re-read included, that grounds the tasks, so the transition
table and the backtest's instrument agree by construction — and pools
the window-over-window transition counts across all pairs:

  ladder: {from_level: {to_level: count}}     (persistence included)
  ties:   {talks|partners: {kept|lost|gained|none: count}}

The counts go to --out as JSON. main.py --transitions (and
backtest.py --transitions) attach the file to the task as
task.transition_record; the generator compiles it into
transitionCost/3 and tieChangeCost/3 facts, and the facts alone
switch the encoding's outcome pricing on — the pricing logic itself
lives entirely in outcome.lp.

Estimate on windows that END before any window you backtest, or the
weights are fitted to the very weeks being scored.
"""

import argparse
import json
from datetime import date, timedelta

from gdelt_grounding import GdeltGrounder

LEVELS = ('neutral', 'tense', 'hostile', 'in-conflict')
TIES = ('talks', 'partners')


def count_transitions(snapshots):
    """Pool consecutive-snapshot transitions across all dyads.
    snapshots: chronological [(levels {pair: level}, {tie: set(pair)})].
    Every pair carries a ladder level each week (thin pairs read
    neutral), so ladder rows and tie outcomes count every dyad-week."""
    ladder = {f: {t: 0 for t in LEVELS} for f in LEVELS}
    ties = {r: {'kept': 0, 'lost': 0, 'gained': 0, 'none': 0} for r in TIES}
    for (lv0, t0), (lv1, t1) in zip(snapshots, snapshots[1:]):
        for pair, frm in lv0.items():
            if pair not in lv1:
                continue
            ladder[frm][lv1[pair]] += 1
            for r in TIES:
                before, after = pair in t0[r], pair in t1[r]
                ties[r]['kept' if before and after else
                        'lost' if before else
                        'gained' if after else 'none'] += 1
    return {'ladder': ladder, 'ties': ties}


def snapshot(grounder):
    """One boundary's dyadic state, keys canonicalized."""
    ladder, talks, partners = grounder.dyad_relations()
    return ({tuple(sorted(p)): level for p, level in ladder.items()},
            {'talks': {tuple(sorted(p)) for p in talks},
             'partners': {tuple(sorted(p)) for p in partners}})


def main(args):
    pool = ([GdeltGrounder.to_code(c) for c in args.gdelt] if args.gdelt
            else sorted(GdeltGrounder.COUNTRY_NAMES))
    end = date.fromisoformat(args.as_of) if args.as_of else date.today()

    snaps = []
    for k in range(args.weeks, -1, -1):
        day = end - timedelta(days=args.days * k)
        print(f'== {day} ==')
        snaps.append(snapshot(GdeltGrounder(pool, days=args.days, as_of=day)))

    counts = count_transitions(snaps)
    with open(args.out, 'w') as f:
        json.dump({'config': {'countries': pool, 'weeks': args.weeks,
                              'days': args.days, 'as_of': end.isoformat()},
                   **counts}, f, indent=2)

    print('== transition table ==')
    for frm in LEVELS:
        row = counts['ladder'][frm]
        total = sum(row.values())
        if total:
            print(f'{frm:>12} (n={total}): '
                  + ', '.join(f'{to} {row[to] / total:.2f}' for to in LEVELS))
    for rel in TIES:
        row = counts['ties'][rel]
        print(f'{rel:>12}: ' + ', '.join(f'{k} {v}' for k, v in row.items()))
    print(f'written to {args.out}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(
        description='Pool week-over-week dyad-state transition counts from '
                    'GDELT history: the outcome-pricing weights.')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY',
                   help='the estimation pool (ISO-3 codes or full names; '
                        'default: every country the grounder can name — '
                        'pooled rates, so bigger is better)')
    p.add_argument('--weeks', type=int, default=26,
                   help='number of transitions to pool (default 26)')
    p.add_argument('--days', type=int, default=7,
                   help='window length in days; boundaries are spaced by '
                        'this, so windows tile (default 7)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD',
                   help='the LAST boundary (default: today). Keep it before '
                        'any backtest window, or the weights are fitted to '
                        'the weeks being scored')
    p.add_argument('--out', default='transitions.json',
                   help='JSON output path (default: transitions.json)')
    main(p.parse_args())
