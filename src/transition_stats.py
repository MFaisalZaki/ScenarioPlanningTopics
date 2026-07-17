"""Estimate week-over-week dyad-state transition frequencies from
GDELT history — the outcome-pricing weights.

TransitionEstimator walks N+1 consecutive window boundaries (spaced
--days apart, so the windows tile), classifies every country pair's
dyadic state at each boundary with GdeltGrounder.dyad_relations — the
same classifier, thin-dyad re-read included, that grounds the tasks,
so the transition table and the backtest's instrument agree by
construction — and pools the window-over-window transition counts
across all pairs:

  ladder: {from_level: {to_level: count}}     (persistence included)
  ties:   {talks|partners: {kept|lost|gained|none: count}}

The record goes to --out as JSON. main.py --transitions (and
backtest.py --transitions) attach the file to the task as
task.transition_record; the generator compiles it into
transitionCost/3 and tieChangeCost/3 facts, and the facts alone
switch the encoding's outcome pricing on — the pricing logic itself
lives entirely in outcome-pricing.lp.

Estimate on windows that END before any window you backtest, or the
weights are fitted to the very weeks being scored.
"""

import argparse
import json

from gdelt_grounding import GdeltGrounder


class TransitionEstimator:
    """One estimation request: a pool and a window count in, pooled
    window-over-window transition counts out (call estimate(), then
    record() / report()). The state vocabulary and the instrument are
    class attributes, so a variant analysis — a different grounder
    subclass, an extra tie — is a subclass overriding an attribute,
    not a copy of the module."""

    LEVELS = ('neutral', 'tense', 'hostile', 'in-conflict')
    TIES = ('talks', 'partners')

    # the grounder whose classifier is the instrument (subclass it
    # there, point this attribute at the subclass)
    GROUNDER = GdeltGrounder

    def __init__(self, countries=None, weeks=26, days=7, as_of=None):
        """countries: the estimation pool (ISO-3 codes or full names;
        default: every country the grounder can name — pooled rates,
        so bigger is better). as_of: the LAST boundary (default:
        today)."""
        self.countries = ([self.GROUNDER.to_code(c) for c in countries]
                          if countries else sorted(self.GROUNDER.COUNTRY_NAMES))
        self.weeks = weeks
        self.days = days
        self.as_of = as_of
        # populated by estimate()
        self.counts = None
        self.end = None

    def snapshot(self, grounder):
        """One boundary's dyadic state, keys canonicalized."""
        ladder, talks, partners = grounder.dyad_relations()
        return ({tuple(sorted(p)): level for p, level in ladder.items()},
                {'talks': {tuple(sorted(p)) for p in talks},
                 'partners': {tuple(sorted(p)) for p in partners}})

    def count_transitions(self, snapshots):
        """Pool consecutive-snapshot transitions across all dyads.
        snapshots: chronological [(levels {pair: level},
        {tie: set(pair)})]. Every pair carries a ladder level each
        window (thin pairs read neutral), so ladder rows and tie
        outcomes count every dyad-window."""
        ladder = {f: {t: 0 for t in self.LEVELS} for f in self.LEVELS}
        ties = {r: {'kept': 0, 'lost': 0, 'gained': 0, 'none': 0}
                for r in self.TIES}
        for (lv0, t0), (lv1, t1) in zip(snapshots, snapshots[1:]):
            for pair, frm in lv0.items():
                if pair not in lv1:
                    continue
                ladder[frm][lv1[pair]] += 1
                for r in self.TIES:
                    before, after = pair in t0[r], pair in t1[r]
                    ties[r]['kept' if before and after else
                            'lost' if before else
                            'gained' if after else 'none'] += 1
        return {'ladder': ladder, 'ties': ties}

    def estimate(self):
        """Walk the boundaries (weeks transitions need weeks + 1
        snapshots), classify, pool. Returns self (results in
        record() / report())."""
        snapshots = []
        for day, grounder in self.GROUNDER.windows(
                self.countries, self.weeks + 1, self.days, self.as_of):
            print(f'== {day} ==')
            snapshots.append(self.snapshot(grounder))
            self.end = day
        self.counts = self.count_transitions(snapshots)
        return self

    def record(self):
        """The --transitions-ready JSON payload: config + counts."""
        return {'config': {'countries': self.countries,
                           'weeks': self.weeks, 'days': self.days,
                           'as_of': self.end.isoformat() if self.end else None},
                **self.counts}

    def report(self):
        """The transition table as text: per-level target shares and
        the tie outcome counts."""
        lines = []
        for frm in self.LEVELS:
            row = self.counts['ladder'][frm]
            total = sum(row.values())
            if total:
                lines.append(f'{frm:>12} (n={total}): '
                             + ', '.join(f'{to} {row[to] / total:.2f}'
                                         for to in self.LEVELS))
        for rel in self.TIES:
            row = self.counts['ties'][rel]
            lines.append(f'{rel:>12}: '
                         + ', '.join(f'{k} {v}' for k, v in row.items()))
        return '\n'.join(lines)


def main(args):
    estimator = TransitionEstimator(countries=args.gdelt, weeks=args.weeks,
                                    days=args.days, as_of=args.as_of)
    estimator.estimate()
    with open(args.out, 'w') as f:
        json.dump(estimator.record(), f, indent=2)
    print('== transition table ==')
    print(estimator.report())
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
