"""Aggregate a finished sweep: results.csv, accuracy tables, cost tables.

The headline number is HIT@K: the fraction of cells in which at least one
of the k generated tellings scored at or above the bar. That is the
user-facing question — "was the task predicted successfully?" — and it is
computed here rather than in the runner, so re-scoring a finished sweep
under a different bar costs a re-read and not a re-run.

Three things this module refuses to do, because each would flatter the
result:

  * COUNT AN UNSCOREABLE CELL AS A MISS. A window the record says nothing
    about (NO-RECORD) leaves the denominator entirely. A gap in the data
    is a claim about the data.
  * COMPARE ARMS ON DIFFERENT CELLS. The head-to-head is restricted to
    the cells EVERY arm produced a scoreable result for, so a null model
    that crashed on the hard boards cannot win by absence.
  * REPORT A HIT RATE WITHOUT ITS BASELINE. k tries over an h-beat window
    match something by chance; the null arms measure how often, and the
    table always shows them side by side.
"""

from __future__ import annotations

import csv
import json
import os
import statistics
from collections import defaultdict
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from .runner import (ERROR, KILLED, MEMOUT, MISSING, NO_RECORD, NO_STORY,
                     SCORED, TIMEOUT)

MODES = ('beat-exact', 'beat-class', 'beat-root', 'beat-family',
         'terminal', 'feature')
STATUSES = (SCORED, NO_STORY, NO_RECORD, TIMEOUT, MEMOUT, ERROR, KILLED, MISSING)


def analyze(args) -> int:
    sandbox = os.path.abspath(os.path.expanduser(args.sandbox_dir))
    results_dir = args.results_dir or os.path.join(sandbox, 'results')
    output_dir = args.output_dir or os.path.join(sandbox, 'analysis')
    os.makedirs(output_dir, exist_ok=True)

    rows = load(results_dir)
    planned, scoring = load_plan(sandbox)
    rows = add_missing(rows, planned)
    if not rows:
        print(f'No results under {results_dir}.')
        return 1

    thresholds = [float(t) for t in (args.thresholds
                                     or scoring.get('thresholds')
                                     or [0.25, 0.5, 0.75, 1.0])]
    primary_mode = args.mode or scoring.get('primary') or 'beat-class'
    primary_threshold = float(args.threshold
                              if args.threshold is not None
                              else scoring.get('primary-threshold', 0.5))

    csv_path = os.path.join(output_dir, 'results.csv')
    write_csv(rows, csv_path)

    report: Dict[str, Any] = {
        'cells': len(rows),
        'primary': {'mode': primary_mode, 'threshold': primary_threshold},
    }
    lines: List[str] = []
    say = lines.append

    say('=' * 78)
    say(f'polybench — {len(rows)} cells, primary bar: '
        f'{primary_mode} >= {primary_threshold}')
    say('=' * 78)

    say('')
    say(_status_table(rows, report))
    say('')
    say(_accuracy_table(rows, primary_mode, thresholds, report))
    say('')
    say(_head_to_head(rows, primary_mode, primary_threshold, report))
    say('')
    say(_budget_curve(rows, primary_mode, primary_threshold, report))
    say('')
    say(_horizon_curve(rows, primary_mode, primary_threshold, report))
    say('')
    say(_mode_table(rows, primary_threshold, report))
    say('')
    say(_feature_set_table(rows, primary_mode, primary_threshold, report))
    say('')
    say(_topic_table(rows, thresholds, report))
    say('')
    say(_cost_table(rows, report))
    say('')
    say(_gap_table(rows, report))

    text = '\n'.join(lines)
    print(text)
    with open(os.path.join(output_dir, 'summary.txt'), 'w') as handle:
        handle.write(text + '\n')
    with open(os.path.join(output_dir, 'summary.json'), 'w') as handle:
        json.dump(report, handle, indent=2, default=str)
    print(f'\nwrote {csv_path}')
    print(f'wrote {os.path.join(output_dir, "summary.txt")}')
    print(f'wrote {os.path.join(output_dir, "summary.json")}')
    return 0


# ----------------------------------------------------------------------
# Loading
# ----------------------------------------------------------------------

def load(results_dir: str) -> List[Dict[str, Any]]:
    """One flat row per result file, plus a KILLED row per orphan marker."""
    rows: List[Dict[str, Any]] = []
    if not os.path.isdir(results_dir):
        return rows
    for arm in sorted(os.listdir(results_dir)):
        arm_dir = os.path.join(results_dir, arm)
        if not os.path.isdir(arm_dir):
            continue
        done = set()
        for name in sorted(os.listdir(arm_dir)):
            if not name.endswith('.json'):
                continue
            path = os.path.join(arm_dir, name)
            try:
                with open(path) as handle:
                    payload = json.load(handle)
            except (ValueError, OSError):
                continue
            rows.append(flatten(payload))
            done.add(name[:-len('.json')])
        # a marker with no result beside it: the scheduler killed the job
        # hard enough that nothing else ran
        for name in sorted(os.listdir(arm_dir)):
            if not name.endswith('.running'):
                continue
            slug = name[:-len('.running')]
            if slug in done:
                continue
            try:
                with open(os.path.join(arm_dir, name)) as handle:
                    payload = json.load(handle)
            except (ValueError, OSError):
                continue
            payload['status'] = KILLED
            rows.append(flatten(payload))
    return rows


def load_plan(sandbox: str) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """`cells.json` — what was ATTEMPTED, so a hit rate is never computed
    over a quietly smaller denominator."""
    path = os.path.join(sandbox, 'cells.json')
    if not os.path.isfile(path):
        return [], {}
    try:
        with open(path) as handle:
            payload = json.load(handle)
    except (ValueError, OSError):
        return [], {}
    return payload.get('cells') or [], payload.get('scoring') or {}


def add_missing(rows: List[Dict[str, Any]],
                planned: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """A planned cell with no result at all is MISSING and counted."""
    seen = {(r['arm'], r['cell-id']) for r in rows}
    for cell in planned:
        key = (cell.get('arm'), cell.get('cell-id'))
        if key in seen or not key[0]:
            continue
        rows.append({
            'arm': cell.get('arm'), 'cell-id': cell.get('cell-id'),
            'topic': cell.get('topic'), 'as-of': cell.get('as-of'),
            'horizon': cell.get('horizon'), 'budget': cell.get('budget'),
            'feature-set': cell.get('feature-set'),
            'status': MISSING, 'scenarios-returned': 0,
            'total-seconds': None, 'peak-memory-mb': None,
            **{f'best-{m}': 0.0 for m in MODES},
        })
    return rows


def flatten(payload: Dict[str, Any]) -> Dict[str, Any]:
    cell = payload.get('cell') or {}
    metrics = payload.get('metrics') or {}
    timings = payload.get('timings') or {}
    best = metrics.get('best-score') or {}
    realized = payload.get('realized') or {}
    row = {
        'arm': (payload.get('arm') or {}).get('tag'),
        'generator': (payload.get('arm') or {}).get('generator'),
        'cell-id': cell.get('cell-id'),
        'topic': cell.get('topic'),
        'as-of': cell.get('as-of'),
        'horizon': cell.get('horizon'),
        'budget': cell.get('budget'),
        'feature-set': cell.get('feature-set'),
        'scenarios-asked': cell.get('scenarios'),
        'status': payload.get('status'),
        'scenarios-returned': metrics.get('scenarios-returned', 0),
        'realized-beats': metrics.get('realized-beats'),
        'record-gaps': metrics.get('record-gaps'),
        'lp-atoms': metrics.get('lp-atoms'),
        'lp-rules': metrics.get('lp-rules'),
        'conflicts': metrics.get('conflicts'),
        'choices': metrics.get('choices'),
        'build-seconds': timings.get('build-seconds'),
        'solve-seconds': timings.get('solve-seconds'),
        'score-seconds': timings.get('score-seconds'),
        'total-seconds': timings.get('total-seconds'),
        'peak-memory-mb': metrics.get('peak-memory-mb'),
        'gaps': len(realized.get('gaps') or []),
        'observable-fraction': metrics.get('observable-fraction'),
        'unobservable-actions': ' '.join(
            metrics.get('unobservable-actions') or []),
    }
    for mode in MODES:
        value = best.get(mode)
        # None survives as None: the record had no opinion on any of this
        # cell's tellings, and `float(None or 0.0)` would silently turn
        # "cannot say" into "said no"
        row[f'best-{mode}'] = None if value is None else float(value)
    # the ordered (subsequence) score, best over the cell's tellings
    for mode in ('beat-exact', 'beat-class', 'beat-root', 'beat-family'):
        values = [((s.get('verdict') or {}).get('ordered') or {}).get(mode)
                  for s in payload.get('scenarios') or []]
        values = [v for v in values if v is not None]
        row[f'ordered-{mode}'] = max(values) if values else None
    return row


def write_csv(rows: Sequence[Dict[str, Any]], path: str) -> None:
    fields: List[str] = []
    for row in rows:
        for key in row:
            if key not in fields:
                fields.append(key)
    with open(path, 'w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


# ----------------------------------------------------------------------
# Tables
# ----------------------------------------------------------------------

def _scoreable(rows: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Cells that can be scored at all.

    NO-RECORD leaves the denominator: the record said nothing about that
    window, so a miss there would be a claim about the data dressed up as
    a claim about the generator. Everything else stays in — a TIMEOUT
    that produced no telling IS a miss, and counting it is the honest
    reading of "did the system predict this".
    """
    return [r for r in rows if r.get('status') != NO_RECORD]


def _hit(row: Dict[str, Any], mode: str, threshold: float) -> Optional[bool]:
    """None when the record had no opinion on this cell in this mode."""
    value = row.get(f'best-{mode}')
    if value is None:
        # a cell that produced NO telling at all is a genuine miss, not
        # an absent opinion: the system was asked and said nothing
        if row.get('status') in (NO_STORY, TIMEOUT, MEMOUT, ERROR,
                                 KILLED, MISSING):
            return False
        return None
    return float(value) >= threshold


def _rate(rows: Sequence[Dict[str, Any]], mode: str, threshold: float):
    """(rate, hits, denominator) — cells the record has an opinion on.

    A cell whose every telling was unobservable leaves the denominator.
    A cell that produced no telling stays in it as a miss: silence from
    the generator is a failure to predict, silence from the record is not
    evidence about the generator.
    """
    judged = [(r, _hit(r, mode, threshold)) for r in _scoreable(rows)]
    judged = [(r, h) for r, h in judged if h is not None]
    if not judged:
        return 0.0, 0, 0
    hits = sum(1 for _r, h in judged if h)
    return hits / len(judged), hits, len(judged)


def _table(headers: Sequence[str], rows: Sequence[Sequence[Any]],
           title: str = '') -> str:
    if not rows:
        return f'{title}\n  (nothing to report)' if title else '  (nothing)'
    columns = list(zip(*([headers] + [list(map(str, r)) for r in rows])))
    widths = [max(len(str(c)) for c in col) for col in columns]
    line = lambda cells: '  ' + '  '.join(
        str(c).ljust(w) for c, w in zip(cells, widths))
    out = [title] if title else []
    out.append(line(headers))
    out.append('  ' + '  '.join('-' * w for w in widths))
    out += [line(r) for r in rows]
    return '\n'.join(out)


def _status_table(rows, report) -> str:
    per = defaultdict(lambda: defaultdict(int))
    for row in rows:
        per[row['arm']][row.get('status') or ERROR] += 1
    body = []
    for arm in sorted(per):
        counts = per[arm]
        body.append([arm, sum(counts.values())]
                    + [counts.get(s, 0) for s in STATUSES])
    report['status'] = {a: dict(c) for a, c in per.items()}
    return _table(['arm', 'cells'] + list(STATUSES), body,
                  'OUTCOMES — what each arm produced')


def _accuracy_table(rows, mode, thresholds, report) -> str:
    per = defaultdict(list)
    for row in rows:
        per[row['arm']].append(row)
    body = []
    detail = {}
    for arm in sorted(per):
        cells = per[arm]
        line = [arm]
        detail[arm] = {}
        for threshold in thresholds:
            rate, hits, total = _rate(cells, mode, threshold)
            line.append(f'{100 * rate:5.1f}% ({hits}/{total})')
            detail[arm][threshold] = {'rate': rate, 'hits': hits,
                                      'scoreable': total}
        body.append(line)
    report['accuracy'] = {'mode': mode, 'by-arm': detail}
    return _table(['arm'] + [f'>= {t:g}' for t in thresholds], body,
                  f'HIT@K by threshold — mode {mode!r}. A cell is a hit '
                  f'when ANY of its k tellings clears the bar.')


def _head_to_head(rows, mode, threshold, report) -> str:
    """Arms compared on the cells EVERY arm scored — no absence wins."""
    per_arm = defaultdict(dict)
    for row in rows:
        per_arm[row['arm']][row['cell-id']] = row
    if len(per_arm) < 2:
        return ('HEAD-TO-HEAD\n  (only one arm ran; nothing to compare '
                'against — a hit rate without a null model is unreadable)')
    common = set.intersection(*[set(cells) for cells in per_arm.values()])
    common = {cid for cid in common
              if all(per_arm[a][cid].get('status') != NO_RECORD
                     for a in per_arm)}
    body = []
    detail = {}
    for arm in sorted(per_arm):
        cells = [per_arm[arm][cid] for cid in sorted(common)]
        rate, hits, total = _rate(cells, mode, threshold)
        means = {}
        for m in MODES:
            values = [c.get(f'best-{m}') for c in cells]
            values = [float(v) for v in values if v is not None]
            # None, not 0.0, when the arm never made a claim this mode
            # could judge — averaging an empty list into a zero is the
            # same lie the per-scenario score already refuses to tell
            means[m] = statistics.fmean(values) if values else None
        show = lambda m: 'n/a' if means[m] is None else f'{means[m]:.3f}'
        seen = [c.get('observable-fraction') for c in cells]
        seen = [float(v) for v in seen if v is not None]
        body.append([arm, f'{100 * rate:5.1f}%', f'{hits}/{total}',
                     show('beat-class'), show('beat-family'),
                     show('terminal'), show('feature'),
                     f'{statistics.fmean(seen):.2f}' if seen else '-'])
        detail[arm] = {'hit-rate': rate, 'hits': hits, 'cells': total,
                       'mean-scores': means,
                       'mean-observable-fraction':
                           statistics.fmean(seen) if seen else None}
    report['head-to-head'] = {'common-cells': len(common), 'by-arm': detail}
    return _table(['arm', 'hit@k', 'n', 'mean beat-class',
                   'mean beat-family', 'mean terminal', 'mean feature',
                   'observable'], body,
                  f'HEAD-TO-HEAD on the {len(common)} cells every arm '
                  f'scored — {mode} >= {threshold:g}.\n  The gap between '
                  f'polyscene and the nulls IS the result; the absolute '
                  f'number alone is not.\n  `observable` is the share of '
                  f'each arm\'s beats the record could see at all — read '
                  f'the\n  hit rates against it, because a null drawn from '
                  f'the record\'s own vocabulary\n  is observable by '
                  f'construction and the engine is not.')


def _curve(rows, mode, threshold, key, label, report_key, report) -> str:
    per = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row.get(key) is None:
            continue
        per[row['arm']][row[key]].append(row)
    values = sorted({v for arm in per.values() for v in arm})
    body = []
    detail = {}
    for arm in sorted(per):
        line = [arm]
        detail[arm] = {}
        for value in values:
            cells = per[arm].get(value) or []
            if not cells:
                line.append('  ·')
                continue
            rate, hits, total = _rate(cells, mode, threshold)
            line.append(f'{100 * rate:5.1f}% ({total})')
            detail[arm][str(value)] = {'rate': rate, 'cells': total}
        body.append(line)
    report[report_key] = detail
    return _table([label] + [str(v) for v in values], body,
                  f'HIT@K by {label} — {mode} >= {threshold:g} '
                  f'(cell count in parentheses)')


def _budget_curve(rows, mode, threshold, report) -> str:
    return _curve(rows, mode, threshold, 'budget', 'budget (s)',
                  'by-budget', report) + (
        '\n  Reading: a cell that misses at a low budget and hits at a high '
        'one\n  says the telling was reachable and the solver had not got '
        'there yet.\n  A flat row says the budget is not what is binding.')


def _horizon_curve(rows, mode, threshold, report) -> str:
    return _curve(rows, mode, threshold, 'horizon', 'horizon',
                  'by-horizon', report) + (
        '\n  Reading: accuracy should DECAY with horizon. A row that does '
        'not decay\n  is a warning that the bar is too loose to '
        'discriminate.')


def _mode_table(rows, threshold, report) -> str:
    per = defaultdict(list)
    for row in rows:
        per[row['arm']].append(row)
    body = []
    detail = {}
    for arm in sorted(per):
        line = [arm]
        detail[arm] = {}
        for mode in MODES:
            rate, hits, total = _rate(per[arm], mode, threshold)
            # a mode with an empty denominator is 'n/a', not 0% — the
            # base-rate null emits no feature vector, so it never made a
            # claim the feature mode could judge
            line.append(f'{100 * rate:5.1f}%' if total else '  n/a')
            detail[arm][mode] = rate if total else None
        body.append(line)
    report['by-mode'] = detail
    return _table(['arm'] + list(MODES), body,
                  f'HIT@K by scoring mode, all at >= {threshold:g} — '
                  f'strictest (beat-exact) to loosest (beat-family).\n'
                  f'  `n/a` means the arm made no claim that mode could '
                  f'judge, which is not a zero.')


def _feature_set_table(rows, mode, threshold, report) -> str:
    return _curve(rows, mode, threshold, 'feature-set', 'feature set',
                  'by-feature-set', report) + (
        '\n  Reading: which axes are worth spreading on. A feature set '
        'whose cells\n  hit no more often than another is not buying '
        'diversity that pays.')


#: when a record is beat-poor, the modes worth reporting, best first;
#: when it is beat-rich, likewise. Ties on denominator are broken by
#: this order rather than by whichever mode happens to be first in MODES.
_BEAT_RICH = ('beat-class', 'beat-root', 'beat-family', 'terminal',
              'feature', 'beat-exact')
_BEAT_POOR = ('terminal', 'feature', 'beat-class', 'beat-root',
              'beat-family', 'beat-exact')


def _supported_mode(rows: Sequence[Dict[str, Any]]) -> str:
    """The mode this topic's record can actually judge it in.

    Denominator first — a mode nothing is scoreable in is no use. Ties
    are broken on whether the record is beat-RICH or beat-POOR, because
    a nonzero denominator is not the same as a meaningful comparison: a
    macrofin window yields two or three typed beats over six quarters,
    so its beat modes are technically scoreable and substantively empty,
    and its real question is the closing board.
    """
    beats = [r.get('realized-beats') for r in rows]
    beats = [int(b) for b in beats if b is not None]
    horizons = [r.get('horizon') for r in rows if r.get('horizon')]
    median_beats = statistics.median(beats) if beats else 0
    median_horizon = statistics.median(horizons) if horizons else 1
    order = _BEAT_RICH if median_beats >= median_horizon else _BEAT_POOR

    best, best_key = order[0], (-1, 0)
    for mode in MODES:
        _rate_, _hits, n = _rate(rows, mode, 0.5)
        key = (n, -order.index(mode) if mode in order else -99)
        if key > best_key:
            best, best_key = mode, key
    return best


def _topic_table(rows, thresholds, report) -> str:
    """Per topic, in the mode that topic's record can actually support.

    Averaging topics together would be meaningless. An outbreak record
    carries dozens of typed beats a week and `beat-class` discriminates;
    a macrofin record is BIS levels read quarterly, yields two or three
    beats over a whole window, and its real question is whether the
    closing board was called right. So each topic is reported under the
    mode its sources support, and the mode is named in the row rather
    than assumed.
    """
    per = defaultdict(lambda: defaultdict(list))
    for row in rows:
        per[row.get('topic')][row['arm']].append(row)

    body, detail = [], {}
    for topic in sorted(per, key=lambda t: str(t)):
        pooled = [r for cells in per[topic].values() for r in cells]
        best_mode = _supported_mode(pooled)
        for arm in sorted(per[topic]):
            cells = per[topic][arm]
            line = [topic, arm, best_mode]
            detail.setdefault(f'{topic}/{arm}', {'mode': best_mode})
            for threshold in thresholds:
                rate, hits, total = _rate(cells, best_mode, threshold)
                line.append(f'{100 * rate:5.1f}% ({hits}/{total})'
                            if total else '        n/a')
                detail[f'{topic}/{arm}'][threshold] = (rate if total else None)
            body.append(line)
    report['by-topic'] = detail
    return _table(['topic', 'arm', 'mode'] + [f'>= {t:g}' for t in thresholds],
                  body,
                  'PER TOPIC, in the mode that topic\'s record supports.\n'
                  '  Chosen as the mode with the largest scoreable '
                  'denominator — a macrofin record is\n  quarterly BIS '
                  'levels and yields a handful of beats, so `terminal` is '
                  'its real question;\n  an outbreak record is dense in '
                  'typed beats and `beat-class` discriminates there.')


def _cost_table(rows, report) -> str:
    per = defaultdict(list)
    for row in rows:
        if row.get('status') == SCORED and row.get('total-seconds'):
            per[(row['arm'], row.get('horizon'))].append(row)
    body = []
    detail = {}
    for (arm, horizon) in sorted(per, key=lambda k: (k[0], k[1] or 0)):
        cells = per[(arm, horizon)]
        pick = lambda key: [float(c[key]) for c in cells
                            if c.get(key) is not None]
        total, build, solve = pick('total-seconds'), pick('build-seconds'), pick('solve-seconds')
        memory, atoms = pick('peak-memory-mb'), pick('lp-atoms')
        body.append([
            arm, horizon, len(cells),
            f'{statistics.median(total):.1f}' if total else '-',
            f'{max(total):.1f}' if total else '-',
            f'{statistics.median(build):.2f}' if build else '-',
            f'{statistics.median(solve):.1f}' if solve else '-',
            f'{statistics.median(memory):.0f}' if memory else '-',
            f'{statistics.median(atoms):.0f}' if atoms else '-',
        ])
        detail[f'{arm}/h{horizon}'] = {
            'cells': len(cells),
            'median-total-seconds': statistics.median(total) if total else None,
            'median-build-seconds': statistics.median(build) if build else None,
            'median-solve-seconds': statistics.median(solve) if solve else None,
            'median-peak-mb': statistics.median(memory) if memory else None,
        }
    report['cost'] = detail
    return _table(['arm', 'h', 'n', 'median s', 'max s', 'build s',
                   'solve s', 'MB', 'atoms'], body,
                  'COST per cell — where the seconds go. `build` is '
                  'ground+compile+clingo-ground;\n  `solve` is the '
                  'k-round enumeration.')


def _gap_table(rows, report) -> str:
    """What the record could not settle — the honest limit on the number
    above it."""
    counts = defaultdict(int)
    for row in rows:
        if row.get('gaps'):
            counts[(row.get('topic'), row.get('as-of'))] += int(row['gaps'])
    body = [[topic, when, n] for (topic, when), n in
            sorted(counts.items(), key=lambda kv: -kv[1])[:15]]
    report['record-gaps'] = {f'{t}/{w}': n for (t, w), n in counts.items()}
    return _table(['topic', 'as-of', 'gaps'], body,
                  'RECORD GAPS — derivations the sources could not make '
                  'cleanly.\n  A gap makes an axis or a beat unscoreable, '
                  'never a miss: it is a claim\n  about the data, not '
                  'about the generator.')
