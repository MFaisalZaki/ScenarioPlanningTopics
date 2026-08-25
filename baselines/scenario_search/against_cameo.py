#!/usr/bin/env python3
"""polyscene against scenario search on the cameo world — with the
method's REAL first step, not the sampled stand-in.

`against_polyscene.py` compares the two by reading the boundary off the
tellings the engine already produced, because scenario search has no
model of the cameo world to search. `cameo_sim.py` supplies one, so
this driver runs the paper's procedure as the paper wrote it: a
parameter sweep for the attainability cloud, two boundary searches over
the five driving forces (and the horizon), a maximin spread, and the
three alternative methods — two of which could not be run at all
without a parameterised model.

    venv/bin/python baselines/scenario_search/against_cameo.py
    venv/bin/python baselines/scenario_search/against_cameo.py \\
        --axes dyads_touched,net_stance_drift --k 4

**The two tables are the experiment.** Every scenario set is scored
twice, under one normalisation, against two different references:

  * **on the simulator's terms** — cloud and hull from the simulator.
    This is the paper's own setup, transplanted. Scenario search should
    win here, and if it does not, this implementation is wrong.
  * **on the world's terms** — cloud and hull from the tellings
    polyscene admits. Here plausibility asks a harder question: not
    "did some model produce this?" but "would the cameo world, with its
    realism families and its motivation gate, actually tell it?"

The simulator respects the ladder and a coarse intensity ceiling and
nothing else. It charges no implausibility, and it requires no driver
for a thaw. So it can reach futures the engine would refuse, and the
second table is where that shows up as distance. That is the generic
archetypes finding of the paper, reproduced with a model behind it —
and it is the thing a scenario method built on a surrogate has to
answer for.

Diversity is the same in both tables by construction: it depends only
on the scenarios and the scale, not on the reference.
"""

import argparse
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scenario_search import (Scenarios, clustering, compare, generic_archetypes,
                             hull_from_points, maximin, normalise, pareto_hull,
                             scales, scenario_matrices, table)
from scenario_search import bridge, cameo_sim

REPO = Path(__file__).resolve().parents[2]
SWEEP = REPO / 'experiments' / 'horizon-sweep-2026-v3' / 'results'
RESULTS = REPO / 'experiments' / 'scenario-search-2025'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--axes', default='coercive_beats,conciliatory_beats')
    ap.add_argument('--k', type=int, default=4)
    ap.add_argument('--sweep', type=int, default=3000)
    ap.add_argument('--nfe', type=int, default=10000)
    ap.add_argument('--population', type=int, default=100)
    ap.add_argument('--replications', type=int, default=10)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--engine', default=None)
    ap.add_argument('--cloud', nargs='*', default=None)
    ap.add_argument('--matrix', default='escalation,third_party',
                    help='the two driving forces the 2x2 is built on')
    ap.add_argument('--archetypes', default=None,
                    help='per-axis levels, e.g. "2:7,2:7"; default is a '
                         'quiet window against a loud one')
    ap.add_argument('--out', default=str(RESULTS))
    args = ap.parse_args(argv)

    axes = tuple(a.strip() for a in args.axes.split(','))
    if len(axes) != 2:
        ap.error('comprehensiveness is a plane area: name exactly two axes')
    ledgers = sorted(args.cloud or glob.glob(str(SWEEP / '*.ledger.json')))
    engine_run = args.engine or next((l for l in ledgers if 'h7' in l), ledgers[0])

    outs = cameo_sim.outcomes(*axes)
    problem = cameo_sim.problem(*axes, replications=args.replications,
                                seed=args.seed)

    # --- the simulator's own cloud and boundary --------------------------
    print(f'[sweep] {args.sweep} points x {args.replications} replications '
          f'over {len(cameo_sim.SPACE)} driving forces', flush=True)
    sweep_in = cameo_sim.SPACE.sample(args.sweep, args.seed)
    sim_cloud = problem.evaluate_many(sweep_in)
    sweep_in = cameo_sim.SPACE.cast(sweep_in)
    print(f'  {axes[0]} {sim_cloud[:, 0].min():.1f}..{sim_cloud[:, 0].max():.1f}   '
          f'{axes[1]} {sim_cloud[:, 1].min():.1f}..{sim_cloud[:, 1].max():.1f}',
          flush=True)

    print(f'[step one] 2 x {args.nfe} evaluations', flush=True)
    sim_hull = pareto_hull(problem, nfe=args.nfe, population=args.population,
                           rng=args.seed)
    print(f'  hull: {len(sim_hull.maximal)} maximal + {len(sim_hull.minimal)} minimal',
          flush=True)

    # --- what the world admits -------------------------------------------
    engine_cloud = bridge.cloud(ledgers, axes)
    engine_hull = hull_from_points(engine_cloud, outcomes=outs)
    engine_set = bridge.as_scenarios(engine_run, axes, name='polyscene')
    engine_set = Scenarios(name='polyscene', outputs=engine_set.outputs[:args.k],
                           outcomes=outs,
                           note=f'first {args.k} tellings of {Path(engine_run).name}')

    # --- the four methods, all now runnable ------------------------------
    scale = scales(outs, sim_cloud, engine_cloud, sim_hull.points)
    picked, report = maximin(normalise(sim_hull.points, scale), args.k)
    search = Scenarios(name='scenario search', outputs=sim_hull.points[picked],
                       outcomes=outs, inputs=sim_hull.inputs[picked],
                       parameters=tuple(cameo_sim.SPACE.names),
                       note='maximin separation {:.4f}'.format(report['separation']))
    matrices = scenario_matrices(
        problem, axes=tuple(a.strip() for a in args.matrix.split(',')))
    if args.archetypes:
        levels = {a: [float(v) for v in spec.split(':')]
                  for a, spec in zip(axes, args.archetypes.split(','))}
    else:
        # what an analyst writes down before running anything: a quiet
        # window and a loud one on each axis, in round numbers
        levels = {a: [2.0, 7.0] for a in axes}
    archetypes = generic_archetypes(outs, levels)
    clusters = clustering(sim_cloud, k=args.k, outcomes=outs, inputs=sweep_in,
                          parameters=tuple(cameo_sim.SPACE.names), scale=scale,
                          rng=args.seed)

    sets = [engine_set, search, matrices, archetypes, clusters]
    on_sim, _ = compare(sets, sim_cloud, sim_hull, outcomes=outs, scale=scale)
    on_world, _ = compare(sets, engine_cloud, engine_hull, outcomes=outs, scale=scale)

    print(f'\naxes     {axes[0]} x {axes[1]}   k = {args.k}')
    print(f'engine   {Path(engine_run).name}')
    print(f'clouds   simulator {len(sim_cloud)} runs / polyscene {len(engine_cloud)} tellings\n')
    for s in sets:
        print(f'--- {s.name} ---' + (f'  {s.note}' if s.note else ''))
        print(s.table())
        print()
    print('=== on the simulator\'s terms (the paper\'s setup, transplanted) ===')
    print(table(on_sim))
    print('\n=== on the world\'s terms (would polyscene actually tell it?) ===')
    print(table(on_world))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = f'cameo-{axes[0]}-x-{axes[1]}-k{args.k}'
    payload = {
        'axes': list(axes), 'k': args.k, 'settings': vars(args),
        'scale': scale.tolist(),
        'simulator': {'hull': sim_hull.points.tolist(),
                      'hull_inputs': sim_hull.inputs.tolist(),
                      'cloud_size': len(sim_cloud)},
        'engine': {'run': str(engine_run), 'cloud_size': len(engine_cloud),
                   'hull': engine_hull.points.tolist()},
        'sets': {s.name: {'outputs': s.outputs.tolist(), 'note': s.note}
                 for s in sets},
        'on_simulator': {s.name: {'diversity': s.diversity,
                                  'plausibility': s.plausibility,
                                  'comprehensiveness': s.comprehensiveness,
                                  'implausible': s.implausible} for s in on_sim},
        'on_world': {s.name: {'diversity': s.diversity,
                              'plausibility': s.plausibility,
                              'comprehensiveness': s.comprehensiveness,
                              'implausible': s.implausible,
                              'distances': s.distances.tolist()} for s in on_world},
    }
    (out / f'{stem}.json').write_text(json.dumps(payload, indent=1))
    (out / f'{stem}.txt').write_text(
        f'axes {axes[0]} x {axes[1]}, k={args.k}\n\n'
        "on the simulator's terms\n" + table(on_sim) +
        "\n\non the world's terms\n" + table(on_world) + '\n')
    print(f'\n[written] {out}/{stem}.json')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
