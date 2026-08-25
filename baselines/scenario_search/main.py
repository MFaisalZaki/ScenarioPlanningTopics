#!/usr/bin/env python3
"""Replicate the paper's comparison, from the model up.

Runs the whole of Steinmann et al. (2025) section by section — the
parameter sweep that stands as the attainability cloud, the two
boundary searches, the maximin selection, the three alternative
methods, and the comparison on the three criteria — and writes the
result where the repository keeps its campaigns.

    venv/bin/python baselines/scenario_search/main.py            # paper budget
    venv/bin/python baselines/scenario_search/main.py --quick    # minutes

The paper's budget is 3000 swept points and 10,000 function evaluations
per direction, every evaluation the mean of ten replications: 230,000
model runs, a little over an hour spread across the cores this box has.
`--quick` cuts every one of those and is for checking the pipeline
runs, not for reading the numbers off.
"""

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scenario_search import (Hull, Problem, Scenarios, clustering, compare,
                             generic_archetypes, maximin, normalise,
                             replicated, scales, scenario_matrices, table)
from scenario_search.method import boundary_front
from scenario_search.schelling import OUTCOMES, SPACE, model

REPO = Path(__file__).resolve().parents[2]
RESULTS = REPO / 'experiments' / 'scenario-search-2025'


# --- the sweep -----------------------------------------------------------

def _sweep_point(job):
    density, homophily, replications, seed = job
    totals = {}
    for i in range(replications):
        out = model(density=density, homophily=int(round(homophily)),
                    seed=seed + i)
        for k, v in out.items():
            totals[k] = totals.get(k, 0.0) + v
    return [totals['n_patches'] / replications, totals['happiness'] / replications]


def sweep(n, replications, seed=0, workers=None):
    """A Latin hypercube over the uncertainty space, every point the
    mean of `replications` runs — the paper's own design, and the
    evidence every plausibility judgement is made against."""
    points = SPACE.sample(n, np.random.default_rng(seed))
    jobs = [(p[0], p[1], replications, seed * 1000 + i * replications)
            for i, p in enumerate(points)]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        outputs = list(pool.map(_sweep_point, jobs, chunksize=8))
    inputs = np.array([[p[0], int(round(p[1]))] for p in points])
    return inputs, np.array(outputs, dtype=float)


# --- step one ------------------------------------------------------------

def _boundary_job(job):
    direction, nfe, population, replications, seed = job
    problem = Problem(space=SPACE, outcomes=OUTCOMES,
                      model=replicated(model, n=replications, seed=seed))
    X, Y, history = boundary_front(problem, direction, nfe=nfe,
                                   population=population, rng=seed)
    return X.tolist(), Y.tolist(), history[-5:]


def boundary(nfe, population, replications, seed=0, workers=None):
    """Both searches, side by side: they share nothing, so they run at
    the same time wherever there is a second core."""
    jobs = [(-1, nfe, population, replications, seed + 1),
            (+1, nfe, population, replications, seed + 2)]
    with ProcessPoolExecutor(max_workers=min(2, workers or 2)) as pool:
        (Xmax, Ymax, _), (Xmin, Ymin, _) = list(pool.map(_boundary_job, jobs))
    return Hull(maximal=np.array(Ymax), minimal=np.array(Ymin),
                outcomes=OUTCOMES, maximal_inputs=np.array(Xmax),
                minimal_inputs=np.array(Xmin))


# --- the campaign --------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--k', type=int, default=4, help='scenarios per set')
    ap.add_argument('--sweep', type=int)
    ap.add_argument('--nfe', type=int)
    ap.add_argument('--population', type=int, default=100)
    ap.add_argument('--replications', type=int)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--workers', type=int, default=os.cpu_count())
    ap.add_argument('--out', default=str(RESULTS))
    ap.add_argument('--quick', action='store_true',
                    help='a tenth of everything: for checking it runs')
    args = ap.parse_args(argv)
    # the paper's budget, or a tenth of it, for whatever was left unset
    defaults = dict(zip(('sweep', 'nfe', 'replications'),
                        (300, 1000, 3) if args.quick else (3000, 10000, 10)))
    for name, value in defaults.items():
        if getattr(args, name) is None:
            setattr(args, name, value)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    started = time.time()

    print(f'[sweep] {args.sweep} points x {args.replications} replications',
          flush=True)
    sweep_in, sweep_out = sweep(args.sweep, args.replications, args.seed,
                                args.workers)
    print(f'  n_patches {sweep_out[:, 0].min():.1f}..{sweep_out[:, 0].max():.1f}'
          f'   happiness {sweep_out[:, 1].min():.3f}..{sweep_out[:, 1].max():.3f}'
          f'   [{time.time() - started:.0f}s]', flush=True)

    print(f'[step one] 2 x {args.nfe} evaluations, population {args.population}',
          flush=True)
    hull = boundary(args.nfe, args.population, args.replications, args.seed,
                    args.workers)
    print(f'  hull: {len(hull.maximal)} maximal + {len(hull.minimal)} minimal'
          f'   [{time.time() - started:.0f}s]', flush=True)

    scale = scales(OUTCOMES, hull.points, sweep_out)
    picked, report = maximin(normalise(hull.points, scale), args.k)
    search = Scenarios(name='scenario search', outputs=hull.points[picked],
                       outcomes=OUTCOMES, inputs=hull.inputs[picked],
                       parameters=tuple(SPACE.names),
                       note='maximin separation {:.4f}'.format(report['separation']))

    print('[alternatives]', flush=True)
    problem = Problem(space=SPACE, outcomes=OUTCOMES,
                      model=replicated(model, n=args.replications, seed=args.seed))
    matrices = scenario_matrices(problem)
    archetypes = generic_archetypes(
        OUTCOMES, {'n_patches': [10.0, 100.0], 'happiness': [0.2, 0.8]})
    clusters = clustering(sweep_out, k=args.k, outcomes=OUTCOMES,
                          inputs=sweep_in, parameters=tuple(SPACE.names),
                          scale=scale, rng=args.seed)

    sets = [search, matrices, archetypes, clusters]
    scores, scale = compare(sets, sweep_out, hull, outcomes=OUTCOMES, scale=scale)

    print()
    for s in sets:
        print(f'--- {s.name} ---  {s.note}')
        print(s.table())
        print()
    print(table(scores))
    print(f'\n[done] {time.time() - started:.0f}s')

    payload = {
        'settings': vars(args),
        'scale': scale.tolist(),
        'hull': {'maximal': hull.maximal.tolist(), 'minimal': hull.minimal.tolist(),
                 'maximal_inputs': hull.maximal_inputs.tolist(),
                 'minimal_inputs': hull.minimal_inputs.tolist(),
                 'area': hull.area(scale)},
        'sweep': {'inputs': sweep_in.tolist(), 'outputs': sweep_out.tolist()},
        'scenarios': {s.name: {'outputs': s.outputs.tolist(),
                               'inputs': None if s.inputs is None else s.inputs.tolist(),
                               'note': s.note} for s in sets},
        'criteria': {s.name: {'diversity': s.diversity,
                              'plausibility': s.plausibility,
                              'comprehensiveness': s.comprehensiveness,
                              'implausible': s.implausible,
                              'pairwise': s.pairwise.tolist(),
                              'distances': s.distances.tolist()} for s in scores},
        'seconds': time.time() - started,
    }
    tag = 'quick' if args.quick else 'full'
    (out / f'schelling-{tag}.json').write_text(json.dumps(payload, indent=1))
    (out / f'schelling-{tag}.txt').write_text(
        '\n\n'.join([f'--- {s.name} ---  {s.note}\n' + s.table() for s in sets]
                    + [table(scores)]) + '\n')
    print(f'[written] {out}/schelling-{tag}.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
