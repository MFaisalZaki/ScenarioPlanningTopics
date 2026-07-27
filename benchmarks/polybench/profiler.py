"""Where the seconds go, and what would give them back.

Four instruments, each answering a different question:

    stages     which phase costs what: topic.ground(), the ASPPlanner
               compile, clingo's own grounding, and each solve round
    python     cProfile over the whole run — the Python-side hot spots,
               which matter only if the answer to `stages` says they do
    layers     ABLATION over the engine's 13 encoding files: drop one,
               re-ground, and diff the atom and rule counts. This is the
               bottleneck finder that pays, because the solve is
               dominated by program SIZE and the size is owned by
               whichever layer grounds widest.
    solvers    the same cell under different clingo configurations, to
               the same proven optimum — the cheapest speedup available
               is usually a flag, and this is what finds it

Ablation is safe by construction here and nowhere else: every engine
read-back is declared `#defined`, so dropping a layer makes dependent
rules go QUIET rather than fail to ground. That is a property of this
architecture, and it is what makes a layer-by-layer cost attribution a
five-line experiment instead of a fork.
"""

from __future__ import annotations

import cProfile
import io
import json
import os
import pstats
import sys
import time
import warnings
from typing import Any, Dict, List, Optional, Sequence

#: clingo configurations worth trying. The first is the engine's own.
SOLVER_CONFIGS = (
    ('bb,lin', ['-t', '1', '--opt-strategy=bb,lin']),
    ('bb,dec', ['-t', '1', '--opt-strategy=bb,dec']),
    ('bb,inc', ['-t', '1', '--opt-strategy=bb,inc']),
    ('usc,oll', ['-t', '1', '--opt-strategy=usc,oll']),
    ('usc,k', ['-t', '1', '--opt-strategy=usc,k']),
    ('bb,lin+trendy', ['-t', '1', '--opt-strategy=bb,lin',
                       '--configuration=trendy']),
    ('bb,lin+jumpy', ['-t', '1', '--opt-strategy=bb,lin',
                      '--configuration=jumpy']),
    # four threads is the biggest single win measured (2.8x at h12) but
    # it is NOT free: the engine pins `-t 1` on purpose, because a
    # portfolio's anytime incumbent depends on thread timing and two runs
    # of one instance stop telling the same story. Reported, not adopted.
    ('bb,lin 4t', ['-t', '4', '--opt-strategy=bb,lin']),
)


def profile(args) -> int:
    _add_examples_to_path()
    warnings.filterwarnings('ignore')

    report: Dict[str, Any] = {
        'topic': args.topic, 'as-of': args.as_of, 'horizon': args.horizon,
        'budget': args.budget, 'scenarios': args.scenarios,
        'panel': list(args.panel or []), 'axes': list(args.axes or []),
    }
    wanted = set(args.what or ('stages', 'layers', 'solvers'))

    if 'stages' in wanted:
        report['stages'] = _stages(args)
        print(_render_stages(report['stages']))
    if 'python' in wanted:
        report['python'] = _python_hotspots(args)
        print('\n' + report['python']['text'])
    if 'layers' in wanted:
        report['layers'] = _layers(args)
        print('\n' + _render_layers(report['layers']))
    if 'solvers' in wanted:
        report['solvers'] = _solvers(args)
        print('\n' + _render_solvers(report['solvers']))

    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)) or '.',
                    exist_ok=True)
        with open(args.output, 'w') as handle:
            json.dump(report, handle, indent=2, default=str)
        print(f'\nwrote {args.output}')
    return 0


def _add_examples_to_path():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    examples = os.path.join(os.path.dirname(here), 'examples')
    if examples not in sys.path:
        sys.path.insert(0, examples)


def _topic(args, spread=()):
    if args.topic == 'outbreak':
        from outbreak import OutbreakTopic
        return OutbreakTopic(countries=args.panel or None, as_of=args.as_of,
                             spread=spread)
    if args.topic == 'cameo':
        from cameo import CameoTopic
        return CameoTopic(args.panel, as_of=args.as_of, spread=spread)
    if args.topic == 'macrofin':
        from macrofin import MacrofinTopic
        return MacrofinTopic(countries=args.panel or None, as_of=args.as_of,
                             spread=spread)
    raise ValueError(f'no topic {args.topic!r}')


# ----------------------------------------------------------------------
# stages
# ----------------------------------------------------------------------

def _stages(args) -> Dict[str, Any]:
    """Phase-by-phase wall time, plus what the solver says it did.

    `topic.ground()` is called once HERE and the engine is then built,
    which grounds a second time — so the reported build time INCLUDES a
    redundant ground and the two are reported separately rather than
    subtracted. Measuring honestly beats measuring tidily.
    """
    from polyscene import ScenarioEngine

    out: Dict[str, Any] = {}
    topic = _topic(args, spread=args.axes or ())

    start = time.perf_counter()
    task = topic.ground()
    out['topic-ground-seconds'] = time.perf_counter() - start

    from aspplanners.plasp.planner import PLASPPlanner
    start = time.perf_counter()
    planner = PLASPPlanner(task, 'seq', [])
    out['asp-compile-seconds'] = time.perf_counter() - start
    out['task-facts-bytes'] = len(planner.task_facts)

    start = time.perf_counter()
    engine = ScenarioEngine(_topic(args, spread=args.axes or ()),
                            horizon=args.horizon)
    out['engine-build-seconds'] = time.perf_counter() - start
    out['program-bytes'] = len(engine.lp_program)

    rounds: List[Dict[str, Any]] = []
    start = time.perf_counter()
    scenarios = engine.outcome(budget=args.budget, k=args.scenarios)
    out['outcome-seconds'] = time.perf_counter() - start
    out['scenarios-returned'] = len(scenarios)
    for index, scenario in enumerate(scenarios, 1):
        rounds.append({'scenario': index, 'cost': scenario.cost,
                       'optimality-proven': scenario.optimality_proven,
                       'beats': len(scenario.plan.actions)})
    out['rounds'] = rounds

    from .runner import _stat

    stats = engine.ctl.statistics
    out['clingo'] = {
        'atoms': _stat(stats, 'problem', 'lp', 'atoms'),
        'rules': _stat(stats, 'problem', 'lp', 'rules'),
        'bodies': _stat(stats, 'problem', 'lp', 'bodies'),
        'total-seconds': _stat(stats, 'summary', 'times', 'total'),
        'solve-seconds': _stat(stats, 'summary', 'times', 'solve'),
        'conflicts': _stat(stats, 'solving', 'solvers', 'conflicts'),
        'choices': _stat(stats, 'solving', 'solvers', 'choices'),
    }
    return out


def _render_stages(stages: Dict[str, Any]) -> str:
    clingo_stats = stages.get('clingo') or {}
    build = stages.get('engine-build-seconds') or 0.0
    solve = stages.get('outcome-seconds') or 0.0
    total = build + solve
    share = lambda x: f'{100 * x / total:5.1f}%' if total else '    -'
    lines = [
        'STAGES',
        f'  topic.ground()          {stages.get("topic-ground-seconds", 0):8.3f}s'
        f'   (called again inside the build)',
        f'  ASPPlanner compile      {stages.get("asp-compile-seconds", 0):8.3f}s'
        f'   task facts '
        f'{(stages.get("task-facts-bytes") or 0) / 1e6:.2f} MB',
        f'  engine build (total)    {build:8.3f}s   {share(build)}'
        f'   program '
        f'{(stages.get("program-bytes") or 0) / 1e6:.2f} MB',
        f'  outcome() enumeration   {solve:8.3f}s   {share(solve)}'
        f'   {stages.get("scenarios-returned", 0)} scenario(s)',
        '',
        f'  grounded program: {clingo_stats.get("atoms")} atoms, '
        f'{clingo_stats.get("rules")} rules',
        f'  solver: {clingo_stats.get("conflicts")} conflicts, '
        f'{clingo_stats.get("choices")} choices',
    ]
    for entry in stages.get('rounds') or []:
        lines.append(f'    scenario {entry["scenario"]}: '
                     f'{entry["beats"]} beats, cost {entry["cost"]}, '
                     f'{"proven" if entry["optimality-proven"] else "INCUMBENT"}')
    return '\n'.join(lines)


# ----------------------------------------------------------------------
# python hot spots
# ----------------------------------------------------------------------

def _python_hotspots(args) -> Dict[str, Any]:
    """cProfile over one whole cell.

    Read this only after `stages` says the Python side is worth reading:
    when the solve dominates, every name here is `clingo.Control.solve`
    and the profile says nothing a stopwatch did not.
    """
    from polyscene import ScenarioEngine

    profiler = cProfile.Profile()
    profiler.enable()
    engine = ScenarioEngine(_topic(args, spread=args.axes or ()),
                            horizon=args.horizon)
    engine.outcome(budget=args.budget, k=args.scenarios)
    profiler.disable()

    buffer = io.StringIO()
    stats = pstats.Stats(profiler, stream=buffer)
    stats.sort_stats('cumulative').print_stats(25)
    return {'text': 'PYTHON HOT SPOTS (cumulative)\n' + buffer.getvalue()}


# ----------------------------------------------------------------------
# layer ablation
# ----------------------------------------------------------------------

def _layers(args) -> List[Dict[str, Any]]:
    """Drop one engine encoding at a time; diff the grounded size.

    Safe by construction: every read-back on the interface seam is
    `#defined`, so a dropped layer makes dependent rules go quiet rather
    than fail to ground. The engine's own README states the property;
    this is what puts a number on each layer's share of the bill.

    A layer whose removal barely moves the atom count is not where the
    grounding goes, however much of the story it owns.
    """
    from polyscene import ScenarioEngine

    baseline = _ground_once(args, drop=None)
    out = [dict(layer='(none — baseline)', **baseline)]

    engine_dir = ScenarioEngine.ENCODINGS_DIR
    layers = sorted(f for f in os.listdir(engine_dir) if f.endswith('.lp'))
    for name in layers:
        # interface.lp is the contract itself and runtime.lp carries the
        # #script the spelling bridge rides on; dropping either is not a
        # question about cost, it is a broken program
        if name in ('interface.lp', 'runtime.lp', 'tuning.lp'):
            out.append({'layer': name, 'skipped':
                        'load-bearing: the contract, the script bridge, '
                        'or the constants'})
            continue
        try:
            measured = _ground_once(args, drop=name)
        except Exception as error:                   # noqa: BLE001
            out.append({'layer': name,
                        'error': f'{type(error).__name__}: {error}'})
            continue
        for key in ('atoms', 'rules'):
            base, now = baseline.get(key) or 0, measured.get(key) or 0
            measured[f'{key}-saved'] = base - now
            measured[f'{key}-saved-pct'] = (
                100.0 * (base - now) / base if base else 0.0)
        out.append(dict(layer=name, **measured))
    return out


def _ground_once(args, drop: Optional[str]) -> Dict[str, Any]:
    """Build the program with one engine layer withheld, and measure it."""
    from polyscene import ScenarioEngine

    original = ScenarioEngine.encoding_files

    def without(self):
        return [(name, path) for name, path in original(self)
                if os.path.basename(path) != drop]

    from .runner import _stat

    if drop:
        ScenarioEngine.encoding_files = without
    try:
        start = time.perf_counter()
        engine = ScenarioEngine(_topic(args, spread=() if drop else (args.axes or ())),
                                horizon=args.horizon)
        build = time.perf_counter() - start
        solve_start = time.perf_counter()
        scenarios = engine.outcome(budget=args.budget, k=1)
        solve = time.perf_counter() - solve_start
        # AFTER the solve: clingo's counters are all zero until one has
        # run, so reading them next to the grounding call — which is
        # where they belong conceptually — reports an empty program
        stats = engine.ctl.statistics
        return {'build-seconds': round(build, 3),
                'solve-seconds': round(solve, 3),
                'atoms': int(_stat(stats, 'problem', 'lp', 'atoms') or 0),
                'rules': int(_stat(stats, 'problem', 'lp', 'rules') or 0),
                'scenarios': len(scenarios)}
    finally:
        if drop:
            ScenarioEngine.encoding_files = original


def _render_layers(layers: Sequence[Dict[str, Any]]) -> str:
    lines = [
        'LAYER ABLATION — drop one engine encoding, re-ground, re-solve.',
        '  `saved` is what the layer costs the GROUNDING: a layer whose '
        'removal barely',
        '  moves the atom count is not where the program size goes, '
        'however much of the',
        '  story it owns.',
        '',
        '  `solve s` is NOT time spent inside the layer — it is how hard '
        'the problem is',
        '  WITHOUT it, and it cuts both ways. A layer that carries an '
        'objective prunes the',
        '  search, so dropping it can make the solve much SLOWER; a gate '
        'that only forbids',
        '  makes it faster. Read the direction, not just the magnitude.',
        '',
        '  A row with 0 scenarios did not measure anything: that layer is '
        'load-bearing and',
        '  the program without it has no story to tell.',
        '',
        f'  {"layer":<22}{"atoms":>10}{"saved":>9}{"rules":>10}'
        f'{"saved":>9}{"build s":>9}{"solve s":>9}{"vs base":>9}{"k":>4}']
    lines.append('  ' + '-' * 91)
    baseline = next((e for e in layers if e['layer'].startswith('(none')), None)
    base_solve = (baseline or {}).get('solve-seconds')
    for entry in layers:
        if entry.get('skipped'):
            lines.append(f'  {entry["layer"]:<22}  skipped — {entry["skipped"]}')
            continue
        if entry.get('error'):
            lines.append(f'  {entry["layer"]:<22}  ERROR {entry["error"]}')
            continue
        saved_atoms = entry.get('atoms-saved-pct')
        saved_rules = entry.get('rules-saved-pct')
        solve = entry.get('solve-seconds', 0) or 0.0
        ratio = (solve / base_solve if base_solve else None)
        lines.append(
            f'  {entry["layer"]:<22}{entry.get("atoms", 0):>10}'
            f'{(f"{saved_atoms:.1f}%" if saved_atoms is not None else "-"):>9}'
            f'{entry.get("rules", 0):>10}'
            f'{(f"{saved_rules:.1f}%" if saved_rules is not None else "-"):>9}'
            f'{entry.get("build-seconds", 0):>9.2f}'
            f'{solve:>9.2f}'
            f'{(f"{ratio:.2f}x" if ratio else "-"):>9}'
            f'{entry.get("scenarios", 0):>4}')
    return '\n'.join(lines)


# ----------------------------------------------------------------------
# solver configurations
# ----------------------------------------------------------------------

def _solvers(args) -> List[Dict[str, Any]]:
    """The same cell under each clingo configuration.

    The COST VECTOR is reported beside the time, and it is the number
    that matters: a configuration that is faster to a WORSE optimum has
    not sped anything up, it has changed the question. Only a row with
    the baseline's cost vector and a smaller time is a real speedup.
    """
    import clingo
    from polyscene import ScenarioEngine

    out: List[Dict[str, Any]] = []
    original = clingo.Control
    for label, argv in SOLVER_CONFIGS:
        clingo.Control = lambda _ignored, _argv=argv: original(_argv)
        try:
            engine = ScenarioEngine(_topic(args, spread=args.axes or ()),
                                    horizon=args.horizon)
            start = time.perf_counter()
            scenarios = engine.outcome(budget=args.budget, k=args.scenarios)
            elapsed = time.perf_counter() - start
            out.append({
                'config': label, 'args': argv,
                'seconds': round(elapsed, 2),
                'scenarios': len(scenarios),
                'cost': list(scenarios[0].cost) if len(scenarios) else None,
                'optimality-proven': (scenarios[0].optimality_proven
                                      if len(scenarios) else None),
            })
        except Exception as error:                   # noqa: BLE001
            out.append({'config': label, 'args': argv,
                        'error': f'{type(error).__name__}: {error}'})
        finally:
            clingo.Control = original
    return out


def _render_solvers(rows: Sequence[Dict[str, Any]]) -> str:
    baseline = next((r for r in rows if r.get('config') == 'bb,lin'), None)
    base_seconds = (baseline or {}).get('seconds')
    base_cost = (baseline or {}).get('cost')
    lines = ['SOLVER CONFIGURATIONS — same cell, same k.',
             '  Only a row with the SAME cost vector and a smaller time is a '
             'real speedup;',
             '  a faster row with a worse cost has changed the question, not '
             'answered it faster.',
             '',
             f'  {"config":<16}{"seconds":>9}{"speedup":>9}{"proven":>8}'
             f'  cost']
    lines.append('  ' + '-' * 78)
    for row in rows:
        if row.get('error'):
            lines.append(f'  {row["config"]:<16}  ERROR {row["error"]}')
            continue
        speedup = (base_seconds / row['seconds']
                   if base_seconds and row.get('seconds') else None)
        same = ' ' if row.get('cost') == base_cost else '  <-- DIFFERENT COST'
        lines.append(
            f'  {row["config"]:<16}{row["seconds"]:>9.2f}'
            f'{(f"{speedup:.2f}x" if speedup else "-"):>9}'
            f'{str(row.get("optimality-proven")):>8}  {row.get("cost")}{same}')
    return '\n'.join(lines)
