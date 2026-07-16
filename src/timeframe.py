"""Standalone timeframe reasoner over a recorded scenarios.json.

Generation and timing are separable concerns: `generate.py
--no-timeframe` emits timeless futures, and this program reasons about
their calendars AFTER the fact, from the recorded action sequences alone
— no solver, no re-generation, stdlib + tempo.py only.

Three things it can do, composable in one invocation:

  report (default)   a timing table: per future, the span window, the
                     leading indicator's expected window, and — when
                     calendar constraints are given — whether any
                     credible calendar fits them
  --deadline/--span-max
                     calendar-feasibility queries against the RECORDED
                     futures: which of these stories could put a war
                     event inside 21 days? Feasibility uses the same
                     lo-bound test as the solver encoding (tempo.lp),
                     and feasible futures get their fitted calendar
                     (tempo.fit). NOTE the scope difference: this
                     filters the futures that were generated; only
                     generate.py --deadline prunes the full behaviour
                     space class-exactly.
  --write [--strip]  annotate the json in place with the timing fields
                     generate.py would have written ('tempo' timelines,
                     indicator expected_* windows) — or strip them all,
                     returning the record to timeless form

Usage:
  python timeframe.py src/scenarios.json
  python timeframe.py src/scenarios.json --deadline war=21 --span-max 60
  python timeframe.py src/scenarios.json --write            # annotate
  python timeframe.py src/scenarios.json --strip --write    # de-annotate
"""

import argparse
import json
from pathlib import Path

import tempo

TIMING_KEYS = ('expected_lo', 'expected_day', 'expected_hi')


def action_names(record):
    """Lifted action names off a record's action strings
    ("attack(borvia, cedra, cedra-pop)" -> "attack")."""
    return [a.split('(', 1)[0] for a in record.get('actions', [])]


def prefix_caps(names, deadlines=None, span_max=None):
    """The prefix caps [(k, max_days)] the given constraints impose on
    this action sequence — a deadline binds at the EARLIEST family
    event (prefix sums are monotone, so that placement is least
    binding). A deadline whose family never occurs in the sequence is
    unmeetable: represented as a cap at step 0, which no calendar
    satisfies."""
    caps = []
    if span_max:
        caps.append((len(names), int(span_max)))
    for name, days in (deadlines or {}).items():
        bases = tempo.family_bases(name)
        idxs = [i for i, n in enumerate(names) if n in bases]
        caps.append((min(idxs) + 1, int(days)) if idxs else (0, -1))
    return caps


def feasible(names, caps):
    """Same test as tempo.lp's minDay constraints: a calendar exists
    iff the all-lo calendar meets every cap."""
    los = [tempo.step_days(n)[0] for n in names]
    return all(k > 0 and sum(los[:k]) <= max_days for k, max_days in caps)


def annotate(record, deadlines=None, span_max=None):
    """The timing fields for one record, honoring any constraints:
    {'tempo': timeline-or-None, 'fits': bool-or-None (None: no
    constraints given), 'expected': indicator window or None}. The
    timeline of an infeasible future is its unconstrained one — the
    story still has a natural calendar, it just misses the date."""
    names = action_names(record)
    caps = prefix_caps(names, deadlines, span_max)
    fits = feasible(names, caps) if caps else None
    spans = tempo.fit(names, caps) if caps and fits else None
    timeline = tempo.timeline(names, spans)
    expected = None
    indicator = record.get('indicator')
    if (indicator and timeline
            and 0 < indicator.get('step', 0) <= len(timeline)):
        when = timeline[indicator['step'] - 1]
        expected = {'expected_lo': when['lo'], 'expected_day': when['day'],
                    'expected_hi': when['hi']}
    return {'tempo': timeline or None, 'fits': fits, 'expected': expected}


def apply_annotation(record, info):
    """Write annotate()'s fields into the record, generate.py-shaped."""
    record['tempo'] = info['tempo']
    if record.get('indicator') and info['expected']:
        record['indicator'].update(info['expected'])
    return record


def strip_timing(record):
    """Return the record to timeless form."""
    record['tempo'] = None
    if record.get('indicator'):
        for key in TIMING_KEYS:
            record['indicator'].pop(key, None)
    return record


def report_lines(records, deadlines=None, span_max=None):
    constrained = bool(deadlines or span_max)
    lines = []
    fitting = 0
    for i, record in enumerate(records, 1):
        info = annotate(record, deadlines, span_max)
        span = tempo.span(info['tempo'] or [])
        bits = [f"{i}. {record.get('headline', '(no headline)')}",
                f"[{record.get('stratum')}"
                + (f" · {record['tier']}]" if record.get('tier') else "]")]
        bits.append(f"spans {tempo.fmt_when(*span)}" if span else "empty plan")
        if info['expected']:
            e = info['expected']
            bits.append(f"indicator expected {tempo.fmt_when(e['expected_lo'], e['expected_day'], e['expected_hi'])}")
        if constrained:
            fitting += bool(info['fits'])
            bits.append('FITS' if info['fits'] else 'cannot fit')
        lines.append('  '.join(bits))
    if constrained:
        cons = [f'{n}≤{d}d' for n, d in (deadlines or {}).items()]
        if span_max:
            cons.append(f'span≤{span_max}d')
        lines.append(f"{fitting}/{len(records)} recorded futures can fit "
                     f"{', '.join(cons)} (note: filters the recorded set; "
                     "generate.py --deadline prunes the full class space)")
    return lines


def deadline_arg(value):
    name, _, days = value.partition('=')
    if not days:
        raise argparse.ArgumentTypeError(f'expected EVENT=DAYS, got {value!r}')
    return name, int(days)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('scenarios', type=Path, help='scenarios.json path')
    ap.add_argument('--deadline', action='append', type=deadline_arg,
                    metavar='EVENT=DAYS',
                    help="feasibility query ('war' = attack/strike/join-war);"
                         ' repeatable')
    ap.add_argument('--span-max', type=int, metavar='DAYS',
                    help='feasibility query: whole story within DAYS')
    ap.add_argument('--write', action='store_true',
                    help='write timing annotations back into the json')
    ap.add_argument('--strip', action='store_true',
                    help='with --write: remove all timing fields instead')
    args = ap.parse_args()
    deadlines = dict(args.deadline) if args.deadline else None

    records = json.loads(args.scenarios.read_text())
    if args.write:
        for record in records:
            if args.strip:
                strip_timing(record)
            else:
                apply_annotation(record,
                                 annotate(record, deadlines, args.span_max))
        args.scenarios.write_text(json.dumps(records, indent=2))
        verb = 'stripped from' if args.strip else 'annotated into'
        print(f'timing {verb} {args.scenarios} ({len(records)} futures)')
    else:
        print('\n'.join(report_lines(records, deadlines, args.span_max)))


if __name__ == '__main__':
    main()
