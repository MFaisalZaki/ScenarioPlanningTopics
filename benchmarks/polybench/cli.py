"""Command line entry point: ``polybench <command>``."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__


def main(argv: Optional[List[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, 'func', None):
        parser.print_help()
        return 1
    return args.func(args) or 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='polybench',
        description='Backtest and profile polyscene: ground a board as it '
                    'stood at a past date, generate scenarios, and ask '
                    'whether any of them is what happened.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            'typical flow:\n'
            '  polybench init      --exp-dir exp-1\n'
            '  polybench plan      --exp-dir exp-1\n'
            '  polybench generate  --exp-dir exp-1 --sandbox-dir sandbox '
            '--venv-dir ../venv\n'
            '  bash sandbox/slurm/submit_all.sh\n'
            '  polybench analyze   --sandbox-dir sandbox\n'
            '\n'
            'and, separately, the cost question:\n'
            '  polybench profile   --topic outbreak --horizon 10\n'
        ),
    )
    parser.add_argument('--version', action='version',
                        version=f'polybench {__version__}')
    subparsers = parser.add_subparsers(dest='command')

    # -- init ----------------------------------------------------------
    init = subparsers.add_parser('init',
                                 help='write a starter experiment directory')
    init.add_argument('--exp-dir', required=True)
    init.add_argument('--time-limit', help='e.g. 01:00:00 or 60m')
    init.add_argument('--memory-limit', help='e.g. 16GB')
    init.add_argument('--topics', nargs='+',
                      help='topics the grid sweeps (default: outbreak)')
    init.set_defaults(func=_init)

    # -- plan ----------------------------------------------------------
    plan = subparsers.add_parser(
        'plan', help='show the cells a grid would produce, without writing')
    plan.add_argument('--exp-dir', required=True)
    _add_grid_arguments(plan)
    plan.add_argument('--json', dest='as_json', action='store_true')
    plan.set_defaults(func=_plan)

    # -- generate ------------------------------------------------------
    generate = subparsers.add_parser(
        'generate', help='one run command per cell, plus slurm arrays')
    generate.add_argument('--exp-dir', required=True)
    generate.add_argument('--sandbox-dir', required=True)
    _add_grid_arguments(generate)
    generate.add_argument('--venv-dir',
                          help='virtualenv the commands should activate')
    generate.add_argument('--apptainer-image',
                          help='run each command inside this image instead')
    generate.add_argument('--skip-existing', action='store_true',
                          help='skip cells that already have a result')
    generate.add_argument('--per-task-scripts', action='store_true',
                          help='also emit one .sbatch per cell')
    generate.add_argument('--local-jobs', type=int, default=4,
                          help='parallelism baked into run_local.sh')
    generate.set_defaults(func=_generate)

    # -- run -----------------------------------------------------------
    run = subparsers.add_parser(
        'run', help='run ONE cell and score it (called by slurm)')
    run.add_argument('--cell-id', required=True)
    run.add_argument('--topic', required=True)
    run.add_argument('--as-of', required=True)
    run.add_argument('--horizon', type=int, required=True)
    run.add_argument('--budget', type=float, required=True)
    run.add_argument('--scenarios', type=int, default=1)
    run.add_argument('--feature-set', default='')
    run.add_argument('--axes', nargs='*', default=[])
    run.add_argument('--panel', nargs='*', default=[])
    run.add_argument('--arm', default='polyscene')
    run.add_argument('--arm-cfg', default=None)
    run.add_argument('--results-dir', required=True)
    run.add_argument('--errors-dir', default=None)
    run.add_argument('--run-dir', default=None)
    run.add_argument('--keep-run-dir', action='store_true')
    run.add_argument('--time-limit', type=int, default=3600,
                     help='seconds; 0 disables the runner-side limit')
    run.add_argument('--memory-limit', type=int, default=16384,
                     help='MB; 0 disables the runner-side limit')
    run.set_defaults(func=_run)

    # -- analyze -------------------------------------------------------
    analyze = subparsers.add_parser(
        'analyze', help='results.csv plus the accuracy and cost tables')
    analyze.add_argument('--sandbox-dir', required=True)
    analyze.add_argument('--results-dir', default=None)
    analyze.add_argument('--output-dir', default=None)
    analyze.add_argument('--mode', default=None,
                         help='scoring mode for the headline table')
    analyze.add_argument('--threshold', type=float, default=None,
                         help='the bar a telling must clear to count')
    analyze.add_argument('--thresholds', nargs='+', type=float, default=None,
                         help='the bars the sweep table shows')
    analyze.set_defaults(func=_analyze)

    # -- rescore -------------------------------------------------------
    rescore = subparsers.add_parser(
        'rescore', help='re-judge a finished sweep after an oracle change, '
                        'without re-solving anything')
    rescore.add_argument('--sandbox-dir', required=True)
    rescore.add_argument('--results-dir', default=None)
    rescore.add_argument('--dry-run', action='store_true',
                         help='report what would change, write nothing')
    rescore.add_argument('--no-backup', dest='backup', action='store_false',
                         help='do not keep a .bak of each result file')
    rescore.add_argument('--refresh-record', action='store_true',
                         help='ask the oracle again instead of reusing the '
                              'stored record (touches the data sources; the '
                              'right thing after a grounder threshold moves)')
    rescore.set_defaults(func=_rescore, backup=True)

    # -- report --------------------------------------------------------
    report = subparsers.add_parser(
        'report', help='paper-ready tables (text + LaTeX) and figures')
    report.add_argument('--sandbox-dir', required=True)
    report.add_argument('--results-dir', default=None)
    report.add_argument('--output-dir', default=None)
    report.add_argument('--mode', default=None)
    report.add_argument('--threshold', type=float, default=None)
    report.add_argument('--formats', default='pdf,png')
    report.add_argument('--no-plots', action='store_true')
    report.set_defaults(func=_report)

    # -- oracle --------------------------------------------------------
    oracle = subparsers.add_parser(
        'oracle', help='print what the record says happened, for one window')
    oracle.add_argument('--topic', required=True)
    oracle.add_argument('--as-of', required=True)
    oracle.add_argument('--horizon', type=int, default=8)
    oracle.add_argument('--panel', nargs='+', default=[])
    oracle.add_argument('--json', dest='as_json', action='store_true')
    oracle.set_defaults(func=_oracle)

    # -- warm ----------------------------------------------------------
    warm = subparsers.add_parser(
        'warm', help='fetch every source the grid needs, once, so the '
                     'compute nodes never touch the network')
    warm.add_argument('--exp-dir', required=True)
    warm.add_argument('--topics', nargs='+', default=None)
    warm.add_argument('--horizons', nargs='+', type=int, default=None,
                      help='warm only up to these horizons (default: the '
                           'deepest the grid asks for)')
    warm.set_defaults(func=_warm)

    # -- check ---------------------------------------------------------
    check = subparsers.add_parser(
        'check', help='does every oracle still cover the domain it answers '
                      'for? (exits non-zero if not)')
    check.add_argument('--topics', nargs='+', default=None)
    check.set_defaults(func=_check)

    # -- profile -------------------------------------------------------
    profile = subparsers.add_parser(
        'profile', help='where the seconds go, and what would give them back')
    profile.add_argument('--topic', default='outbreak')
    profile.add_argument('--as-of', default='2020-03-15')
    profile.add_argument('--horizon', type=int, default=10)
    profile.add_argument('--budget', type=float, default=60.0)
    profile.add_argument('--scenarios', type=int, default=1)
    profile.add_argument('--panel', nargs='*', default=[])
    profile.add_argument('--axes', nargs='*', default=[])
    profile.add_argument('--what', nargs='+',
                         choices=('stages', 'python', 'layers', 'solvers'),
                         default=None,
                         help='which instruments to run '
                              '(default: stages layers solvers)')
    profile.add_argument('--output', default=None, help='write the JSON here')
    profile.set_defaults(func=_profile)

    return parser


def _add_grid_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument('--topics', nargs='+', default=None)
    parser.add_argument('--horizons', nargs='+', type=int, default=None)
    parser.add_argument('--budgets', nargs='+', type=float, default=None)
    parser.add_argument('--as-of', nargs='+', default=None,
                        help='override the grid\'s as-of dates')
    parser.add_argument('--feature-sets', nargs='+', default=None,
                        help='restrict to these named feature sets')
    parser.add_argument('--auto-windows', nargs='+', default=None,
                        metavar='TOPIC=START:STOP[:DAYS]',
                        help='fill a topic\'s as-of list with evenly spaced '
                             'dates instead of hand-picking them')
    parser.add_argument('--today', default=None, metavar='YYYY-MM-DD',
                        help='pretend today is this date when deciding which '
                             'windows have closed (reproducible planning)')


# ----------------------------------------------------------------------
# Dispatch (imports stay inside, so only `run`/`profile` need polyscene)
# ----------------------------------------------------------------------

def _init(args) -> int:
    from .config import write_default_experiment
    path = write_default_experiment(args.exp_dir, args.time_limit,
                                    args.memory_limit, args.topics)
    print(f'Wrote {path} and starter arms in {args.exp_dir}/arms')
    print('Arms: polyscene (the engine), polyscene-trendy (a solver '
          'configuration),\n      random and base-rate (the null models '
          'the hit rate is read against).')
    return 0


def _plan(args) -> int:
    from .config import Experiment
    from .generator import _apply_auto_windows
    from .grid import cells, summarize, unscoreable

    experiment = Experiment.load(args.exp_dir)
    grid = experiment.grid
    if args.auto_windows:
        _apply_auto_windows(grid, args.auto_windows)
    planned = cells(grid, experiment.arms, topics=args.topics,
                    horizons=args.horizons, budgets=args.budgets,
                    as_of=args.as_of, feature_sets=args.feature_sets,
                    today=args.today)
    if args.as_json:
        json.dump([c.to_dict() for c in planned], sys.stdout, indent=2)
        print()
        return 0

    counts = summarize(planned)
    print(f'{len(planned)} cells')
    for key in ('per-topic', 'per-arm', 'per-horizon', 'per-budget',
                'per-feature-set'):
        print(f'  {key:<18} '
              + ', '.join(f'{k}:{v}' for k, v in counts[key].items()))
    dropped = unscoreable(grid, topics=args.topics, horizons=args.horizons,
                          today=args.today)
    if dropped:
        print(f'\n{len(dropped)} not yet scoreable (the realized window has '
              f'not closed):')
        for line in dropped[:20]:
            print(f'  {line}')
    return 0


def _generate(args) -> int:
    from .generator import generate
    return generate(args)


def _run(args) -> int:
    from .runner import run
    return run(args)


def _analyze(args) -> int:
    from .analyzer import analyze
    return analyze(args)


def _rescore(args) -> int:
    from .rescore import rescore
    return rescore(args)


def _report(args) -> int:
    from .report import report
    return report(args)


def _oracle(args) -> int:
    """What the record says happened — readable on its own, because an
    oracle nobody can inspect is an oracle nobody should trust."""
    from .oracles import get

    record = get(args.topic).realized(args.as_of, args.horizon, args.panel)
    if args.as_json:
        json.dump(record.to_dict(), sys.stdout, indent=2, default=str)
        print()
        return 0

    print(f'{args.topic} — the record from {args.as_of}, '
          f'{args.horizon} beats forward')
    print(f'{len(record.beats)} realized beats\n')
    for beat in record.beats:
        confidence = ('' if beat.confidence >= 1.0
                      else f'  [inferred, {beat.confidence:.1f}]')
        print(f'  {beat.index:>3}. {beat.action:<26} '
              f'({", ".join(beat.args)})  <{beat.source}>{confidence}')
    print('\nclosing board:')
    for ladder, subjects in sorted(record.terminal.items()):
        for subject, rung in sorted(subjects.items()):
            print(f'  {ladder:<14} {subject:<18} {rung}')
    print('\nthe record\'s own feature vector:')
    for axis, value in sorted(record.features.items()):
        if not axis.startswith('_'):
            print(f'  {axis:<28} {value}')
    # the protagonist-relative axes have a value per country, because the
    # record has no opinion about whose story it was — they are resolved
    # against a telling's own elected focal at scoring time
    for axis, key in (('opening_transmission',
                       '_opening_transmission_by_country'),
                      ('terminal_transmission', '_transmission_by_country'),
                      ('terminal_stringency', '_stringency_by_country')):
        per_country = record.features.get(key) or {}
        if per_country:
            print(f'  {axis:<28} '
                  + ', '.join(f'{c}={v}' for c, v in sorted(per_country.items()))
                  + '   [resolved per telling\'s focal]')
    if record.unscoreable_axes:
        print(f'\naxes the record cannot settle (excluded from scoring): '
              f'{", ".join(record.unscoreable_axes)}')
    if record.gaps:
        print(f'\n{len(record.gaps)} gaps in the derivation:')
        for gap in record.gaps[:20]:
            print(f'  - {gap}')
    return 0


def _warm(args) -> int:
    from .warm import warm
    return warm(args)


def _check(args) -> int:
    from .check import check
    return check(args)


def _profile(args) -> int:
    from .profiler import profile
    return profile(args)


if __name__ == '__main__':
    sys.exit(main())
