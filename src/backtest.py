"""Rolling backtest: predict at T, roll the world forward, score.

For each anchor date T in a strided range, generate the most plausible
story of the T-grounded world (exactly as main.py does, with the
net-change report switched on), then ground the world again at T+days
with the SAME classifier — so prediction and reality are judged by one
instrument — and score the story against what actually happened:

  STATE CHANGES — the story's predicted net ladder shifts and
  talks/partners tie changes, versus the dyad classifications at
  T+days. Ladder shifts are graded per dyad (hit), by direction
  (escalated vs de-escalated) and by exact level; tie changes match
  exactly. Sanctions and aid stay OUT of state scoring: the grounder
  reads them from curated tables, so the data cannot move them —
  predicted changes there are recorded as 'unscored'.

  BEATS — for each story event, did an event of its CAMEO root occur
  on its scored pair during the holdout week (the T+days grounding's
  own event record)? The scored pair mirrors how the beat was priced
  (CAMEOScenarioGenerator.OBSERVABLE).

  RANK CHECK — across anchors, Spearman rank correlation between each
  story's probability and its beat precision: do likelier stories
  materialize more?

Every metric is read against the PERSISTENCE baseline — predict that
nothing changes — which is what most weeks look like: the summary
counts how many actual changes the model caught versus invented.

--quiet-cost sweeps the quiet-beat price: each anchor is grounded once
and solved once per lambda (0 = quiet is free, the shortest-story-bias
baseline), and the summary is reported per lambda — one run, one
scorecard per candidate price.

Results are written to --out as JSON (config, one record per anchor
and lambda, summary per lambda), so pricing experiments can be diffed
against a saved baseline run. Downloads go through the shared GDELT
cache; reruns are network-free.
"""

import argparse
import json
import os
from datetime import date, timedelta

from globals import CAMEO_V13
from gdelt_grounding import GdeltGrounder
from asp_scenario_generator import CAMEOScenarioGenerator
from scenario import Scenario

LADDER = ('neutral', 'tense', 'hostile', 'in-conflict')
SCORED_TIES = ('talks', 'partners')   # data-derived; sanctions/aid are curated


# --- reading states and deltas ------------------------------------------

def relations(task):
    """The grounded dyadic state: {sorted dyad: ladder level} and
    {tie: set of sorted dyads} for the data-derived ties."""
    levels, ties = {}, {r: set() for r in SCORED_TIES}
    for expr, val in task.explicit_initial_values.items():
        if not val.is_true():
            continue
        name = expr.fluent().name
        args = tuple(sorted(str(a) for a in expr.args))
        if name in LADDER:
            levels[args] = name
        elif name in ties:
            ties[name].add(args)
    return levels, ties


def actual_changes(before, after):
    """The world's own T -> T+days delta, in the predicted-change
    vocabulary: ('shift', a, b, from, to) / ('gained'|'lost', rel, a, b)."""
    (levels0, ties0), (levels1, ties1) = before, after
    changes = [('shift', a, b, levels0[(a, b)], l1)
               for (a, b), l1 in sorted(levels1.items())
               if (a, b) in levels0 and levels0[(a, b)] != l1]
    for rel in SCORED_TIES:
        changes += [('gained', rel, a, b)
                    for a, b in sorted(ties1[rel] - ties0[rel])]
        changes += [('lost', rel, a, b)
                    for a, b in sorted(ties0[rel] - ties1[rel])]
    return changes


# --- scoring --------------------------------------------------------------

def score_state(predicted, actual):
    """Predicted vs actual net changes. Ladder shifts match by dyad,
    graded by direction and exact end level; scored ties match exactly;
    predicted sanctions/aid changes are unscorable (curated relations)
    and only recorded."""
    pred_shifts = {(c[1], c[2]): c for c in predicted if c[0] == 'shift'}
    act_shifts = {(c[1], c[2]): c for c in actual if c[0] == 'shift'}
    pred_ties = {c for c in predicted
                 if c[0] in ('gained', 'lost') and c[1] in SCORED_TIES}
    act_ties = {c for c in actual if c[0] in ('gained', 'lost')}
    unscored = [c for c in predicted
                if c[0] in ('gained', 'lost') and c[1] not in SCORED_TIES]

    def escalated(shift):
        _, _, _, frm, to = shift
        return LADDER.index(to) > LADDER.index(frm)

    dyad_hits = set(pred_shifts) & set(act_shifts)
    return {
        'shift': {
            'predicted': len(pred_shifts), 'actual': len(act_shifts),
            'dyad_hits': len(dyad_hits),
            'direction_hits': sum(escalated(pred_shifts[d]) == escalated(act_shifts[d])
                                  for d in dyad_hits),
            'exact_hits': sum(pred_shifts[d][4] == act_shifts[d][4]
                              for d in dyad_hits),
        },
        'tie': {
            'predicted': len(pred_ties), 'actual': len(act_ties),
            'hits': len(pred_ties & act_ties),
        },
        'unscored': [list(c) for c in unscored],
    }


def beat_keys(scenario):
    """Each story beat as (base, a, b, root, mutual) — the pair and
    CAMEO root its pricing used (mirrors CAMEOScenarioGenerator.OBSERVABLE:
    dyadic beats score on their first two parameters, domestic beats on
    the country alone)."""
    keys = []
    for ai in scenario.plan.actions:
        base = Scenario._base(ai.action.name)
        params = [str(p) for p in ai.actual_parameters]
        root, idxs, mutual = CAMEOScenarioGenerator.OBSERVABLE[base]
        if idxs[:2] == [0, 1]:
            a, b = params[0], params[1]
        elif base in ('protest', 'rise-up'):       # (group, country)
            a = b = params[1]
        else:            # mobilize, crackdown, concede, demobilize, recover
            a = b = params[0]
        keys.append((base, a, b, root, mutual))
    return keys


def score_beats(keys, record, to_code=GdeltGrounder.to_code):
    """Did the holdout week record an event of each beat's root on its
    scored pair? record: {(ISO, ISO, root): count}, mutual beats count
    both orientations."""
    scored = []
    for base, a, b, root, mutual in keys:
        ca, cb = to_code(a), to_code(b)
        n = record.get((ca, cb, root), 0)
        if mutual and ca != cb:
            n += record.get((cb, ca, root), 0)
        scored.append({'beat': base, 'pair': [a, b], 'root': root,
                       'occurred': n > 0})
    return scored


def spearman(xs, ys):
    """Spearman rank correlation (average ranks on ties); None when
    degenerate — fewer than 3 points, or a constant series."""
    if len(xs) < 3:
        return None

    def ranks(vs):
        order = sorted(range(len(vs)), key=lambda i: vs[i])
        r = [0.0] * len(vs)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and vs[order[j + 1]] == vs[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return r

    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    if vx == 0 or vy == 0:
        return None
    return cov / (vx * vy) ** 0.5


# --- the rolling loop -----------------------------------------------------

def run_anchor(t, countries, args, transitions=None):
    """One anchor: predict at t (once per quiet cost), reground at
    t+days, score. Returns one record per quiet cost — the grounding
    work is shared across the sweep."""
    anchor = t.isoformat()
    print(f'== {anchor} ==')
    grounder = GdeltGrounder(countries, days=args.days, as_of=t)
    task = grounder.ground(args.domain)
    if not task.event_record:
        return [{'anchor': anchor, 'status': 'no anchor data'}]
    task.report_changes = True
    if transitions:
        task.transition_record = transitions

    after = GdeltGrounder(countries, days=args.days,
                          as_of=t + timedelta(days=args.days))
    actual_task = after.ground(args.domain)
    if not actual_task.event_record:
        return [{'anchor': anchor, 'status': 'no holdout data'}]

    actual = actual_changes(relations(task), relations(actual_task))
    records = []
    for lam in (args.quiet_cost or [None]):
        tag = '' if lam is None else f' [quiet={lam}]'
        task.quiet_cost = lam
        outcome = CAMEOScenarioGenerator(task, horizon=args.horizon,
                                       gdelt_grounder=grounder).outcome(budget=args.budget)
        if outcome is None:
            records.append({'anchor': anchor, 'quiet_cost': lam,
                            'status': 'no sound story'})
            continue

        state = score_state(outcome.changes, actual)
        beats = score_beats(beat_keys(outcome), actual_task.event_record)
        precision = sum(b['occurred'] for b in beats) / len(beats)

        caught = state['shift']['dyad_hits'] + state['tie']['hits']
        print(f"  {tag} story: {len(beats)} beats, surprise {outcome.surprise}, "
              f"p ~ {outcome.probability():.1e}")
        print(f"  {tag} state: predicted {state['shift']['predicted']} shifts "
              f"+ {state['tie']['predicted']} ties, "
              f"actual {state['shift']['actual']} + {state['tie']['actual']}, "
              f"caught {caught}")
        print(f"  {tag} beats occurred: "
              f"{sum(b['occurred'] for b in beats)}/{len(beats)}")

        records.append({
            'anchor': anchor, 'status': 'ok', 'quiet_cost': lam,
            'events': [[Scenario._base(ai.action.name)]
                       + [str(p) for p in ai.actual_parameters]
                       for ai in outcome.plan.actions],
            'narrative': outcome.narrate(),
            'surprise': outcome.surprise,
            'probability': outcome.probability(),
            'predicted': [list(c) for c in outcome.changes],
            'actual': [list(c) for c in actual],
            'state': state,
            'beats': beats,
            'beat_precision': precision,
        })
    return records


def summarize(scored, skipped=0):
    """Roll up 'ok' records (one quiet-cost slice of the run)."""
    shift = {'predicted': 0, 'actual': 0, 'dyad_hits': 0,
             'direction_hits': 0, 'exact_hits': 0}
    tie = {'predicted': 0, 'actual': 0, 'hits': 0}
    beats_total = beats_hit = 0
    for a in scored:
        for k in shift:
            shift[k] += a['state']['shift'][k]
        for k in tie:
            tie[k] += a['state']['tie'][k]
        beats_total += len(a['beats'])
        beats_hit += sum(b['occurred'] for b in a['beats'])
    return {
        'anchors_scored': len(scored),
        'anchors_skipped': skipped,
        'shift': shift,
        'tie': tie,
        'beats': {'predicted': beats_total, 'occurred': beats_hit,
                  'precision': beats_hit / beats_total if beats_total else None},
        'probability_rank_correlation': spearman(
            [a['probability'] for a in scored],
            [a['beat_precision'] for a in scored]),
        # the baseline every number above must beat: predict no change
        'persistence_baseline': {'hits': 0,
                                 'misses': shift['actual'] + tie['actual']},
    }


def print_summary(s):
    print(f"anchors scored {s['anchors_scored']} "
          f"(skipped {s['anchors_skipped']})")
    sh, ti, be = s['shift'], s['tie'], s['beats']
    print(f"ladder shifts: predicted {sh['predicted']}, actual {sh['actual']}, "
          f"dyad hits {sh['dyad_hits']} "
          f"(direction {sh['direction_hits']}, exact {sh['exact_hits']})")
    print(f"tie changes:   predicted {ti['predicted']}, actual {ti['actual']}, "
          f"hits {ti['hits']}")
    if be['precision'] is not None:
        print(f"beats: {be['occurred']}/{be['predicted']} occurred "
              f"(precision {be['precision']:.2f})")
    rho = s['probability_rank_correlation']
    print('probability vs beat precision: '
          + (f'Spearman rho = {rho:.2f}' if rho is not None
             else 'Spearman rho undefined (too few / constant points)'))
    caught = sh['dyad_hits'] + ti['hits']
    print(f"persistence baseline: 0 of {s['persistence_baseline']['misses']} "
          f"actual changes caught — the model caught {caught}")


def main(args):
    countries = list(args.gdelt)
    transitions = None
    if args.transitions:
        with open(args.transitions) as f:
            transitions = json.load(f)
    records, t = [], date.fromisoformat(args.start)
    end = date.fromisoformat(args.end)
    while t <= end:
        records += run_anchor(t, countries, args, transitions)
        t += timedelta(days=args.stride)

    # one scorecard per swept quiet cost (data-skipped anchors have no
    # quiet_cost slice and count against every scorecard)
    skipped = sum('quiet_cost' not in r for r in records)
    summaries = {}
    for lam in (args.quiet_cost or [None]):
        scored = [r for r in records
                  if r['status'] == 'ok' and r.get('quiet_cost') == lam]
        summaries[str(lam)] = summarize(scored, skipped)
        print(f"== summary: quiet cost {'off' if lam is None else lam} ==")
        print_summary(summaries[str(lam)])

    with open(args.out, 'w') as f:
        json.dump({'config': vars(args), 'anchors': records,
                   'summary': summaries}, f, indent=2)
    print(f'written to {args.out}')


if __name__ == '__main__':
    p = argparse.ArgumentParser(
        description='Rolling backtest: the most plausible story as of each '
                    'anchor date, scored against the world days later.')
    p.add_argument('--domain', default=os.path.join(CAMEO_V13, 'domain.pddl'),
                   help='domain PDDL (default: cameo-v13, the live model)')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', required=True,
                   help='the grounded world (ISO-3 codes or full names)')
    p.add_argument('--start', required=True, metavar='YYYY-MM-DD',
                   help='first anchor date')
    p.add_argument('--end', required=True, metavar='YYYY-MM-DD',
                   help='last anchor date (holdout data must exist through '
                        'end + days)')
    p.add_argument('--stride', type=int, default=7,
                   help='days between anchors (default 7)')
    p.add_argument('--days', type=int, default=7,
                   help='GDELT lookback window AND holdout length in days '
                        '(default 7): the story of the past week is scored '
                        'against the following one')
    p.add_argument('--horizon', type=int, default=5,
                   help='story length in beats (default 5)')
    p.add_argument('--budget', type=float, default=300.0,
                   help='seconds of optimization per anchor and quiet cost '
                        '(default 300: the standing question needs time to '
                        'find its first story on real worlds)')
    p.add_argument('--quiet-cost', nargs='*', type=int,
                   help='sweep these quiet-beat prices (surprise units): '
                        'each anchor is scored once per value; 0 = quiet '
                        'is free, the old behavior (default: one free-'
                        'quiet run)')
    p.add_argument('--transitions', metavar='JSON',
                   help='transition-frequency record (GdeltGrounder.'
                        'transitions, e.g. a cached auto artifact): '
                        'generate under outcome pricing (estimate it on '
                        'weeks ending before --start, or the weights are '
                        'fitted to the scored weeks)')
    p.add_argument('--out', default='backtest-results.json',
                   help='JSON results path (default: backtest-results.json)')
    args = p.parse_args()
    if date.fromisoformat(args.start) > date.fromisoformat(args.end):
        p.error('--start must not be after --end')
    if date.fromisoformat(args.end) + timedelta(days=args.days) > date.today():
        p.error(f'--end needs holdout data through end + {args.days} days; '
                f'latest usable end is '
                f'{date.today() - timedelta(days=args.days)}')
    main(args)
