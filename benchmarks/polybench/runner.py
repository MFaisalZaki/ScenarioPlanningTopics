"""Run ONE cell and dump a JSON result.

This is the only stage that imports polyscene, and the only one that runs
on a compute node. It does three things and records all of them:

    generate   build the board as it stood at T, ask for k scenarios
    score      walk the record forward from T and ask whether any of
               them is what happened
    account    what it cost — per stage, in seconds and megabytes

Limits are enforced twice, the way aspbench does it: the runner arms its
own alarm and address-space limit, and slurm gets those plus headroom, so
a cell that runs out of time comes back as a TIMEOUT row with whatever it
had rather than as a missing file and a line in the accounting log.

THREE ARMS, and the two nulls are the point. A hit rate with nothing to
compare it against is unreadable: k tellings over an h-beat window will
match SOMETHING by chance, and how often is exactly what the nulls
measure. They run the same cells, under the same limits, scored by the
same oracle.

    polyscene   the engine: realism gates gate, the story tiers pick
    random      the same board and the same gates with the OBJECTIVES
                IGNORED (`--opt-mode=ignore`, randomized polarity) — an
                admissible telling nobody chose. Isolates what the
                objective stack is worth.
    base-rate   the engine not consulted at all: beats drawn from the
                empirical class frequencies the record itself showed
                BEFORE T. The forecaster's climatology baseline — does
                the machine beat "expect the usual"?
"""

from __future__ import annotations

import json
import os
import platform
import random as _random
import resource
import signal
import socket
import sys
import time
import traceback
import warnings
from typing import Any, Dict, List, Optional, Sequence

# statuses this harness reports
SCORED = 'SCORED'              # scenarios generated and scored
NO_STORY = 'NO-STORY'          # the board admits none, or none in budget
NO_RECORD = 'NO-RECORD'        # the record says nothing about this window
TIMEOUT = 'TIMEOUT'
MEMOUT = 'MEMOUT'
ERROR = 'ERROR'
KILLED = 'KILLED'
MISSING = 'MISSING'            # the cell never produced a result at all


class _LimitReached(Exception):
    def __init__(self, status: str, detail: str):
        super().__init__(detail)
        self.status = status
        self.detail = detail


def run(args) -> int:
    """Entry point for ``polybench run``. Always writes a result file."""
    started_wall = time.time()
    started = time.monotonic()

    for attribute in ('results_dir', 'errors_dir', 'run_dir', 'arm_cfg'):
        value = getattr(args, attribute, None)
        if value:
            setattr(args, attribute, os.path.abspath(os.path.expanduser(value)))

    arm_cfg: Dict[str, Any] = {}
    if getattr(args, 'arm_cfg', None) and os.path.isfile(args.arm_cfg):
        with open(args.arm_cfg) as handle:
            arm_cfg = json.load(handle)
    generator = arm_cfg.get('generator', 'polyscene')
    params = dict(arm_cfg.get('params') or {})

    slug = _slug(args.cell_id)
    os.makedirs(args.results_dir, exist_ok=True)
    result_file = os.path.join(args.results_dir, f'{slug}.json')
    marker_file = os.path.join(args.results_dir, f'{slug}.running')

    panel = list(args.panel or [])
    axes = list(args.axes or [])

    result: Dict[str, Any] = {
        'cell': {
            'cell-id': args.cell_id,
            'topic': args.topic,
            'as-of': args.as_of,
            'horizon': args.horizon,
            'budget': args.budget,
            'scenarios': args.scenarios,
            'feature-set': args.feature_set,
            'axes': axes,
            'panel': panel,
        },
        'arm': {'tag': args.arm, 'generator': generator, 'params': params,
                'config-file': getattr(args, 'arm_cfg', None)},
        'limits': {'time-seconds': args.time_limit,
                   'memory-mb': args.memory_limit},
        'run': {
            'host': socket.gethostname(),
            'pid': os.getpid(),
            'started': started_wall,
            'slurm-job-id': os.environ.get('SLURM_JOB_ID'),
            'slurm-array-task-id': os.environ.get('SLURM_ARRAY_TASK_ID'),
            'python': platform.python_version(),
        },
        'status': ERROR,
        'timings': {},
        'metrics': {},
        'scenarios': [],
        'realized': None,
        'logs': [],
    }

    _write_marker(marker_file, result)
    _install_limits(args.time_limit, args.memory_limit)
    workdir = _enter_workdir(args.run_dir, args.arm, slug)
    result['run']['work-dir'] = workdir

    try:
        # a dead-citation warning is a finding about the topic, not about
        # this run; collected into the result rather than dumped on stderr
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always')
            ledgers, account = _generate(generator, args, params, result)
            result['logs'] += [str(w.message) for w in caught]
        result['timings'].update(account)

        if not ledgers:
            result['status'] = NO_STORY
            result['logs'].append(
                'no telling came back: the board admits none, or the budget '
                'ran out before the first model')

        scoring_start = time.monotonic()
        _score(args, panel, axes, ledgers, result)
        result['timings']['score-seconds'] = time.monotonic() - scoring_start

        if result['status'] == ERROR:
            result['status'] = SCORED

    except _LimitReached as limit:
        result['status'] = limit.status
        result['logs'].append(limit.detail)
    except MemoryError:
        result['status'] = MEMOUT
        result['logs'].append(f'MemoryError under a {args.memory_limit}MB limit.')
    except Exception as error:                       # noqa: BLE001 — reported
        result['status'] = ERROR
        result['error'] = {'type': type(error).__name__, 'message': str(error)}
        _dump_traceback(args, args.arm, slug, error)
        result['logs'].append(f'{type(error).__name__}: {error}')
    finally:
        _leave_workdir(workdir, keep=getattr(args, 'keep_run_dir', False))

    return _finish(result, result_file, marker_file, started)


# ----------------------------------------------------------------------
# Generating
# ----------------------------------------------------------------------

def _topic(args, axes, params=None):
    """The topic, grounded at the as-of date on the cell's panel."""
    return build_topic(args.topic, args.as_of, args.panel, axes, params)


def build_topic(topic: str, as_of: str, panel: Optional[Sequence[str]],
                axes: Sequence[str] = (), params: Optional[Dict] = None):
    """Construct a Topic the way a cell does.

    Public because the setup script warms its caches by doing exactly
    what a cell does, minus the solve — which is the only way to
    guarantee it fetches what the sweep will actually need and nothing
    else.
    """
    class _Args:
        pass

    args = _Args()
    args.topic, args.as_of, args.panel = topic, as_of, list(panel or [])
    _add_examples_to_path()
    params = params or {}
    if args.topic == 'outbreak':
        from outbreak import OutbreakTopic
        return OutbreakTopic(countries=args.panel or None, as_of=args.as_of,
                             spread=axes)
    if args.topic == 'cameo':
        from cameo import CameoTopic
        # `history_weeks` is a real modelling input — it prices per-root
        # rarity and the drift gate — and it is also the one knob that
        # decides whether a cell touches the network: the topic's own
        # default of 26 walks half a year of daily GDELT back from T,
        # which a compute node with a cold cache cannot do. Defaulted low
        # and set per arm, so the choice is recorded in the result rather
        # than buried.
        return CameoTopic(args.panel, as_of=args.as_of,
                          history_weeks=int(params.get('history-weeks', 4)),
                          spread=axes)
    if args.topic == 'macrofin':
        from macrofin import MacrofinTopic
        return MacrofinTopic(countries=args.panel or None, as_of=args.as_of,
                             spread=axes)
    raise ValueError(f'no topic {args.topic!r}')


def _add_examples_to_path():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    examples = os.path.join(os.path.dirname(here), 'examples')
    if examples not in sys.path:
        sys.path.insert(0, examples)


def _generate(generator, args, params, result):
    """(ledgers, stage timings) for one cell, by whichever arm."""
    if generator == 'base-rate':
        return _generate_base_rate(args, params, result)
    return _generate_engine(generator, args, params, result)


def _generate_engine(generator, args, params, result):
    """The engine, with or without its objectives.

    `random` is the SAME program with `--opt-mode=ignore` and randomized
    polarity: every realism gate still gates, no story tier picks. That
    is the null that isolates what the objective stack is worth, which a
    uniform-random action sequence could not — such a sequence is not
    even admissible, so beating it would prove nothing.
    """
    import clingo
    from polyscene import ScenarioEngine

    axes = list(args.axes or [])
    timings: Dict[str, float] = {}

    clingo_args = list(params.get('clingo-args')
                       or ['-t', '1', '--opt-strategy=bb,lin'])
    if generator == 'random':
        seed = int(params.get('seed', 0)) + args.horizon * 7919
        clingo_args = ['-t', '1', '--opt-mode=ignore',
                       f'--seed={seed % 2 ** 30}', '--sign-def=rnd',
                       '--rand-freq=0.15']

    build_start = time.monotonic()
    original = clingo.Control
    clingo.Control = lambda _ignored, _argv=clingo_args: original(_argv)
    try:
        topic = _topic(args, axes, params)
        ground_start = time.monotonic()
        engine = ScenarioEngine(topic, horizon=args.horizon)
        timings['build-seconds'] = time.monotonic() - ground_start
    finally:
        clingo.Control = original
    timings['setup-seconds'] = ground_start - build_start
    result['metrics']['program-bytes'] = len(engine.lp_program)
    result['metrics']['clingo-args'] = clingo_args

    solve_start = time.monotonic()
    scenarios = engine.outcome(budget=args.budget, k=args.scenarios)
    timings['solve-seconds'] = time.monotonic() - solve_start

    result['metrics'].update(_clingo_metrics(engine))
    result['metrics']['scenarios-returned'] = len(scenarios)
    result['metrics']['varying-axes'] = scenarios.varying() if len(scenarios) else []

    ledgers = []
    for scenario in scenarios:
        ledger = scenario.ledger()
        ledger['features'] = dict(scenario.features)
        ledger['optimality-proven'] = bool(scenario.optimality_proven)
        ledgers.append(ledger)
    return ledgers, timings


def _generate_base_rate(args, params, result):
    """The forecaster's climatology: beats drawn from what the record
    itself did BEFORE T, with no engine consulted at all.

    This is the baseline that matters. A generator that cannot beat
    "expect the usual, in the usual proportions" has not earned its
    machinery, and the comparison is only fair if the null is drawn from
    the same window the board was built from — which is why the
    frequencies come from the grounder's own pre-T transition counts and
    not from a hand-written table.
    """
    from .oracles import get as get_oracle

    timings: Dict[str, float] = {}
    start = time.monotonic()
    oracle = get_oracle(args.topic)
    weights = oracle.base_rates(args.as_of, list(args.panel or []))
    timings['build-seconds'] = time.monotonic() - start

    if not weights:
        result['logs'].append('no pre-T base rates: the null cannot be drawn')
        return [], timings

    rng = _random.Random(int(params.get('seed', 0)) + args.horizon)
    population = [key for key in sorted(weights)]
    mass = [max(1e-9, weights[key]) for key in population]

    draw_start = time.monotonic()
    ledgers = []
    for _ in range(max(1, args.scenarios)):
        beats = []
        for index in range(1, args.horizon + 1):
            action, argv = rng.choices(population, weights=mass, k=1)[0]
            beats.append({'beat': index, 'action': action,
                          'args': list(argv)})
        ledgers.append({'cost': [], 'beats': beats, 'assumptions': [],
                        'implausibility': [], 'features': {},
                        'focal': None, 'optimality-proven': False})
    timings['solve-seconds'] = time.monotonic() - draw_start
    return ledgers, timings


def _stat(node, *path):
    """Read clingo's statistics tree by SUBSCRIPT, never by `.get()`.

    clingo's statistics map answers `.get(key)` with 0.0 for keys whose
    subscript access returns the real figure, so `.get()` silently
    reports a fully-grounded program as having no atoms and no rules.
    Everything here therefore subscripts and catches, which also covers
    the genuine case: statistics are empty until a solve has run.
    """
    try:
        for key in path:
            node = node[key]
        return node
    except (KeyError, TypeError, RuntimeError):
        return None


def _clingo_metrics(engine) -> Dict[str, Any]:
    """What the solver says it did — the numbers a bottleneck hunt reads.

    Only meaningful AFTER a solve: before one, every counter is zero.
    """
    try:
        stats = engine.ctl.statistics
        return {
            'lp-atoms': _stat(stats, 'problem', 'lp', 'atoms'),
            'lp-rules': _stat(stats, 'problem', 'lp', 'rules'),
            'lp-bodies': _stat(stats, 'problem', 'lp', 'bodies'),
            'clingo-total-seconds': _stat(stats, 'summary', 'times', 'total'),
            'clingo-solve-seconds': _stat(stats, 'summary', 'times', 'solve'),
            'clingo-unsat-seconds': _stat(stats, 'summary', 'times', 'unsat'),
            'clingo-cpu-seconds': _stat(stats, 'summary', 'times', 'cpu'),
            'choices': _stat(stats, 'solving', 'solvers', 'choices'),
            'conflicts': _stat(stats, 'solving', 'solvers', 'conflicts'),
            'restarts': _stat(stats, 'solving', 'solvers', 'restarts'),
        }
    except Exception as error:                       # noqa: BLE001
        return {'clingo-statistics-error': f'{type(error).__name__}: {error}'}


# ----------------------------------------------------------------------
# Scoring
# ----------------------------------------------------------------------

def _score(args, panel, axes, ledgers, result):
    """Every scenario against the record, every mode at once."""
    from .oracles import get as get_oracle, score as score_one

    oracle = get_oracle(args.topic)
    record = oracle.realized(args.as_of, args.horizon, panel)
    result['realized'] = record.to_dict()
    result['metrics']['realized-beats'] = len(record.beats)
    result['metrics']['record-gaps'] = len(record.gaps)

    if record.empty:
        result['status'] = NO_RECORD
        result['logs'].append(
            'the record says nothing about this window: scoring would be '
            'scoring against silence, so this cell is out of the denominator')
        return

    for index, ledger in enumerate(ledgers, 1):
        # the closing board this telling implies, replayed from the
        # opening one with the same rung tables the record is read with
        try:
            ledger['terminal'] = oracle.terminal_of(
                ledger, args.as_of, args.horizon, panel)
        except Exception as error:                   # noqa: BLE001
            result['logs'].append(
                f'scenario {index}: terminal replay failed: '
                f'{type(error).__name__}: {error}')
            ledger['terminal'] = {}
        verdict = score_one(ledger, record, family_of=oracle.family_of,
                            axes=axes, observable=oracle.observable,
                            root_of=oracle.root_of,
                            beat_modes=oracle.beat_modes,
                            record_features=oracle.feature_record(ledger, record))
        # every whole-story field the topic contributed, kept verbatim.
        # `focal` alone is not enough: cameo's focal_terminal_relation is
        # relative to the ANTAGONIST too, and a rescore that rebuilt the
        # ledger without it would silently drop the axis rather than
        # fail — which is the failure mode this harness exists to avoid.
        bulky = ('beats', 'implausibility', 'features', 'terminal', 'cost')
        result['scenarios'].append({
            'index': index,
            'cost': ledger.get('cost'),
            'focal': ledger.get('focal'),
            'optimality-proven': ledger.get('optimality-proven'),
            'extras': {k: v for k, v in ledger.items() if k not in bulky},
            'beats': ledger.get('beats'),
            'features': ledger.get('features'),
            'terminal': ledger.get('terminal'),
            'verdict': verdict.to_dict(),
        })

    # the cell's own headline: the BEST any of its tellings did, per
    # mode. `hit@k` at analysis time is this number against a threshold.
    #
    # A None score is not a zero — it means the record had no opinion on
    # that telling — so it is dropped before the max rather than dragging
    # it down. A cell where EVERY telling was unobservable keeps None,
    # and the analyzer leaves it out of the denominator.
    best = {}
    for mode in ('beat-exact', 'beat-class', 'beat-root',
                 'beat-family', 'terminal', 'feature'):
        values = [s['verdict']['scores'].get(mode)
                  for s in result['scenarios']]
        values = [v for v in values if v is not None]
        best[mode] = max(values) if values else None
    result['metrics']['best-score'] = best
    observable = [(s['verdict'].get('detail') or {}).get('observable-fraction')
                  for s in result['scenarios']]
    observable = [v for v in observable if v is not None]
    result['metrics']['observable-fraction'] = (
        sum(observable) / len(observable) if observable else None)
    result['metrics']['unobservable-actions'] = sorted({
        a for s in result['scenarios']
        for a in (s['verdict'].get('detail') or {}).get(
            'unobservable-actions') or []})


# ----------------------------------------------------------------------
# Limits (same shape as aspbench's, for the same reasons)
# ----------------------------------------------------------------------

def _install_limits(time_limit: Optional[int], memory_limit: Optional[int]) -> None:
    for signame, status, detail in (
        ('SIGALRM', TIMEOUT, 'Hit the cell time limit.'),
        ('SIGTERM', KILLED, 'Received SIGTERM (scheduler cancellation).'),
        ('SIGXCPU', TIMEOUT, 'Received SIGXCPU (CPU limit).'),
        ('SIGUSR1', KILLED, 'Received SIGUSR1 (slurm --signal warning).'),
    ):
        signum = getattr(signal, signame, None)
        if signum is None:
            continue
        try:
            signal.signal(signum, _make_handler(status, detail))
        except (ValueError, OSError):
            pass

    if time_limit and time_limit > 0:
        signal.alarm(int(time_limit))

    if memory_limit and memory_limit > 0:
        limit_bytes = int(memory_limit) * 1024 * 1024
        for limit_name in ('RLIMIT_AS', 'RLIMIT_DATA'):
            rlimit = getattr(resource, limit_name, None)
            if rlimit is None:
                continue
            try:
                soft, hard = resource.getrlimit(rlimit)
                capped = (limit_bytes if hard in (resource.RLIM_INFINITY, -1)
                          else min(limit_bytes, hard))
                resource.setrlimit(rlimit, (capped, hard))
                break
            except (ValueError, OSError):
                continue


def _make_handler(status: str, detail: str):
    def handler(signum, frame):                      # noqa: ARG001
        raise _LimitReached(status, detail)
    return handler


def _peak_memory_mb() -> float:
    """Peak RSS. ``ru_maxrss`` is KiB on Linux, bytes on macOS."""
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    divisor = 1024.0 * 1024.0 if sys.platform == 'darwin' else 1024.0
    return round(peak / divisor, 2)


def _enter_workdir(run_dir: Optional[str], tag: str, slug: str) -> Optional[str]:
    """Every cell gets its own working directory: the grounders write
    caches relative to their own package, but a topic that ever writes a
    scratch file would otherwise share it with every task in the array."""
    if not run_dir:
        return None
    try:
        workdir = os.path.join(run_dir, f'{_slug(tag)}__{slug}.{os.getpid()}')
        os.makedirs(workdir, exist_ok=True)
        os.chdir(workdir)
        return workdir
    except OSError:
        return None


def _leave_workdir(workdir: Optional[str], keep: bool = False) -> None:
    if not workdir:
        return
    import shutil
    try:
        os.chdir(os.path.dirname(workdir) or '/')
        if not keep:
            shutil.rmtree(workdir, ignore_errors=True)
    except OSError:
        pass


# ----------------------------------------------------------------------
# Result files
# ----------------------------------------------------------------------

def _finish(result, result_file, marker_file, started) -> int:
    signal.alarm(0)
    result['timings']['total-seconds'] = time.monotonic() - started
    result['metrics']['peak-memory-mb'] = _peak_memory_mb()
    _write_json(result_file, result)
    if os.path.exists(marker_file):
        try:
            os.remove(marker_file)
        except OSError:
            pass
    # report a mode this topic's record can actually express: `beat-class`
    # is "no opinion" for every oracle whose sources are coarser than the
    # domain, and printing a dash for every cameo cell says nothing
    scores = result['metrics'].get('best-score') or {}
    shown = next(((mode, scores[mode])
                  for mode in ('beat-class', 'beat-root', 'terminal',
                               'beat-family', 'feature')
                  if scores.get(mode) is not None), (None, None))
    headline = (f'best {shown[0]}={shown[1]:.3f}' if shown[0]
                else 'no scoreable mode')
    print(f"{result['status']:<10} {result['cell']['cell-id']} "
          f"[{result['timings']['total-seconds']:.1f}s, "
          f"{result['metrics']['peak-memory-mb']:.0f}MB] "
          f"{headline} -> {result_file}")
    # exit 0 whatever happened: a recorded TIMEOUT is a successful
    # measurement, and a non-zero exit would fail the rest of the array
    return 0


def _write_json(path: str, payload: Dict[str, Any]) -> None:
    """Write atomically, so a kill mid-write cannot leave truncated JSON."""
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    tmp = f'{path}.tmp.{os.getpid()}'
    with open(tmp, 'w') as handle:
        json.dump(payload, handle, indent=1, default=str)
    os.replace(tmp, path)


def _write_marker(path: str, result: Dict[str, Any]) -> None:
    """A breadcrumb, so a cell the scheduler kills hard is counted as
    KILLED rather than dropped out of the denominator."""
    try:
        _write_json(path, {'cell': result['cell'], 'arm': result['arm'],
                           'run': result['run'], 'limits': result['limits']})
    except OSError:
        pass


def _dump_traceback(args, tag: str, slug: str, error: Exception) -> None:
    errors_dir = getattr(args, 'errors_dir', None)
    if not errors_dir:
        return
    try:
        os.makedirs(errors_dir, exist_ok=True)
        with open(os.path.join(errors_dir, f'{tag}__{slug}.log'), 'w') as handle:
            handle.write(f'{args.cell_id}\n{type(error).__name__}: {error}\n\n')
            handle.write(traceback.format_exc())
    except OSError:
        pass


def _slug(cell_id: str) -> str:
    import re
    return re.sub(r'[^A-Za-z0-9._-]+', '_', cell_id)
