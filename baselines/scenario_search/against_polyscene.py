#!/usr/bin/env python3
"""Put polyscene and scenario search on the same three criteria.

Both methods choose a scenario set out of the same admissible space —
here, the tellings a polyscene run admits, read on two of the feature
axes `features.lp` emits. Scenario search takes the boundary of that
space and spreads over it; polyscene takes what its objective stack
ranked highest, subject to the spread bans. The table says where they
part.

    venv/bin/python baselines/scenario_search/against_polyscene.py
    venv/bin/python baselines/scenario_search/against_polyscene.py \\
        --axes coercive_beats,conciliatory_beats --k 4

With no arguments it runs against the shipped horizon sweep
(`experiments/horizon-sweep-2026-v3/`): six runs of twenty tellings on
one board, which is the largest admitted cloud this repository already
has on disk. Point `--cloud` at other ledgers to widen it — what the
cloud contains is what plausibility is measured against, and a thin one
flatters everybody.
"""

import argparse
import glob
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scenario_search import bridge
from scenario_search.criteria import table

REPO = Path(__file__).resolve().parents[2]
SWEEP = REPO / 'experiments' / 'horizon-sweep-2026-v3' / 'results'
RESULTS = REPO / 'experiments' / 'scenario-search-2025'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--cloud', nargs='*', default=None,
                    help='ledger JSONs standing for what the world admits')
    ap.add_argument('--engine', default=None,
                    help='the ledger under test (default: the h7 run)')
    ap.add_argument('--axes', default='dyads_touched,net_stance_drift',
                    help='two numeric feature axes, comma separated')
    ap.add_argument('--k', type=int, default=4)
    ap.add_argument('--out', default=str(RESULTS))
    ap.add_argument('--list-axes', action='store_true',
                    help='print the numeric axes the cloud carries and stop')
    args = ap.parse_args(argv)

    cloud = sorted(args.cloud or glob.glob(str(SWEEP / '*.ledger.json')))
    if not cloud:
        ap.error(f'no ledgers found; pass --cloud (looked in {SWEEP})')
    engine = args.engine or next((c for c in cloud if 'h7' in c), cloud[0])

    if args.list_axes:
        features = bridge.read_features(cloud[0])
        print('numeric axes:', ', '.join(bridge.numeric_axes(features)))
        print('other axes  :', ', '.join(sorted(
            set(features) - set(bridge.numeric_axes(features)))))
        return 0

    axes = tuple(a.strip() for a in args.axes.split(','))
    if len(axes) != 2:
        ap.error('comprehensiveness is a plane area: name exactly two axes')

    try:
        scores, detail = bridge.contest(engine, cloud, axes, k=args.k)
    except ValueError as thin:
        # not a crash: the cloud's boundary on these axes genuinely has
        # fewer than k distinct points, which is a finding about the
        # cloud (or the axes) and worth saying plainly
        print(f'cannot run this comparison: {thin}')
        print('\nThe boundary is thinner than the comparison needs. Either '
              'widen the\ncloud (--cloud with more ledgers), lower --k, or '
              'choose axes the world\nvaries on more — `--list-axes` names '
              'them.')
        return 1
    print(f'engine   {Path(engine).name}')
    print(f'cloud    {len(cloud)} runs, {len(detail["cloud"])} tellings, '
          f'{len(detail["hull"])} on the boundary')
    print(f'axes     {axes[0]} x {axes[1]}   k = {args.k}\n')
    for s in detail['sets']:
        print(f'--- {s.name} ---' + (f'  {s.note}' if s.note else ''))
        print(s.table())
        print()
    print(table(scores))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = f'polyscene-{axes[0]}-x-{axes[1]}-k{args.k}'
    (out / f'{stem}.json').write_text(json.dumps({
        'engine': str(engine), 'cloud': [str(c) for c in cloud],
        'axes': list(axes), 'k': args.k,
        'scale': detail['scale'].tolist(),
        'hull': detail['hull'].points.tolist(),
        'sets': {s.name: s.outputs.tolist() for s in detail['sets']},
        'criteria': {s.name: {'diversity': s.diversity,
                              'plausibility': s.plausibility,
                              'comprehensiveness': s.comprehensiveness,
                              'implausible': s.implausible} for s in scores},
    }, indent=1))
    (out / f'{stem}.txt').write_text(table(scores) + '\n')
    print(f'\n[written] {out}/{stem}.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
