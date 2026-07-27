"""Re-judge a finished sweep without re-solving a single cell.

Every result file carries the tellings it generated AND the record it was
scored against, so changing one's mind about what counts as a hit costs a
re-read. That matters more here than it would in a solver benchmark: an
oracle is a piece of judgement about lossy sources, it WILL be revised,
and a sweep that took a cluster-day to produce must not have to be
repeated because one action moved from observable to not.

    polybench rescore --sandbox-dir sandbox            # in place, backed up
    polybench rescore --sandbox-dir sandbox --dry-run  # what would change

What it re-runs is the SCORING only: the verdicts, the per-cell best
scores, and the observability accounting. The record itself is reused as
stored unless `--refresh-record` is given, in which case the oracle is
asked again — which does touch the data sources, and is the right thing
after a threshold in the grounder changes.
"""

from __future__ import annotations

import json
import os
import shutil
from typing import Any, Dict, List, Optional

from .oracles import Realized, get as get_oracle, score as score_one


def rescore(args) -> int:
    sandbox = os.path.abspath(os.path.expanduser(args.sandbox_dir))
    results_dir = args.results_dir or os.path.join(sandbox, 'results')
    if not os.path.isdir(results_dir):
        print(f'No results under {results_dir}.')
        return 1

    oracles: Dict[str, Any] = {}
    changed = unchanged = skipped = 0
    deltas: List[str] = []

    for arm in sorted(os.listdir(results_dir)):
        arm_dir = os.path.join(results_dir, arm)
        if not os.path.isdir(arm_dir):
            continue
        for name in sorted(os.listdir(arm_dir)):
            if not name.endswith('.json'):
                continue
            path = os.path.join(arm_dir, name)
            try:
                with open(path) as handle:
                    payload = json.load(handle)
            except (ValueError, OSError):
                skipped += 1
                continue
            if not payload.get('scenarios') or not payload.get('realized'):
                skipped += 1
                continue

            topic = (payload.get('cell') or {}).get('topic')
            try:
                if topic not in oracles:
                    oracles[topic] = get_oracle(topic)
                oracle = oracles[topic]
            except KeyError:
                skipped += 1
                continue

            before = dict((payload.get('metrics') or {}).get('best-score') or {})
            record = _record(oracle, payload, args)
            _rescore_one(payload, record, oracle)
            after = (payload['metrics'] or {}).get('best-score') or {}

            if _differs(before, after):
                changed += 1
                deltas.append(
                    f'  {arm}/{(payload.get("cell") or {}).get("cell-id")}: '
                    + ', '.join(
                        f'{mode} {_show(before.get(mode))}->{_show(after.get(mode))}'
                        for mode in sorted(set(before) | set(after))
                        if _show(before.get(mode)) != _show(after.get(mode))))
            else:
                unchanged += 1

            if not args.dry_run:
                if args.backup:
                    backup = path + '.bak'
                    if not os.path.exists(backup):
                        shutil.copy2(path, backup)
                tmp = f'{path}.tmp.{os.getpid()}'
                with open(tmp, 'w') as handle:
                    json.dump(payload, handle, indent=1, default=str)
                os.replace(tmp, path)

    print(f'{changed} cell(s) changed, {unchanged} unchanged, '
          f'{skipped} skipped')
    for line in deltas[:40]:
        print(line)
    if len(deltas) > 40:
        print(f'  ... and {len(deltas) - 40} more')
    if args.dry_run:
        print('\n(dry run — nothing was written)')
    elif changed:
        print('\nre-run `polybench analyze` to see the new tables')
    return 0


def _record(oracle, payload, args) -> Realized:
    """The record to score against: the stored one, or a fresh reading."""
    cell = payload.get('cell') or {}
    if getattr(args, 'refresh_record', False):
        record = oracle.realized(cell.get('as-of'), int(cell.get('horizon') or 0),
                                 cell.get('panel') or [])
        payload['realized'] = record.to_dict()
        return record
    return Realized.from_dict(payload['realized'])


def _rescore_one(payload, record, oracle) -> None:
    cell = payload.get('cell') or {}
    axes = cell.get('axes') or []
    modes = ('beat-exact', 'beat-class', 'beat-root', 'beat-family',
             'terminal', 'feature')

    for entry in payload.get('scenarios') or []:
        # `extras` carries the topic's own whole-story fields (roles, and
        # whatever else its Scenario subclass contributes). Rebuilding the
        # ledger without them drops every protagonist- or
        # antagonist-relative axis SILENTLY, which is worse than failing.
        ledger = {**(entry.get('extras') or {}),
                  'beats': entry.get('beats') or [],
                  'features': entry.get('features') or {},
                  'terminal': entry.get('terminal') or {},
                  'focal': entry.get('focal')}
        verdict = score_one(ledger, record, family_of=oracle.family_of,
                            axes=axes, observable=oracle.observable,
                            root_of=oracle.root_of,
                            beat_modes=oracle.beat_modes,
                            record_features=oracle.feature_record(ledger, record))
        entry['verdict'] = verdict.to_dict()

    metrics = payload.setdefault('metrics', {})
    best = {}
    for mode in modes:
        values = [s['verdict']['scores'].get(mode)
                  for s in payload.get('scenarios') or []]
        values = [v for v in values if v is not None]
        best[mode] = max(values) if values else None
    metrics['best-score'] = best
    seen = [(s['verdict'].get('detail') or {}).get('observable-fraction')
            for s in payload.get('scenarios') or []]
    seen = [v for v in seen if v is not None]
    metrics['observable-fraction'] = (sum(seen) / len(seen)) if seen else None
    metrics['unobservable-actions'] = sorted({
        a for s in payload.get('scenarios') or []
        for a in (s['verdict'].get('detail') or {}).get(
            'unobservable-actions') or []})
    metrics['rescored'] = True


def _show(value) -> str:
    return 'n/a' if value is None else f'{float(value):.3f}'


def _differs(before: Dict[str, Any], after: Dict[str, Any]) -> bool:
    return any(_show(before.get(mode)) != _show(after.get(mode))
               for mode in set(before) | set(after))
