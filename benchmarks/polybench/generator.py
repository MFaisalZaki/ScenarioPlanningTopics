"""Command generation: cells x arms -> one run command each, plus slurm.

The unit of work is a single cell, run by ``polybench run``. Everything
else here is packaging: writing those commands to files and wrapping them
in job arrays.

One array per arm rather than one ``sbatch`` per cell — a full sweep is
thousands of cells, which is slow to submit one at a time and unfriendly
to schedulers with a submission-rate limit. ``--per-task-scripts`` still
emits the one-file-per-cell form for sites that need it.
"""

from __future__ import annotations

import json
import os
import shlex
import stat
import sys
from typing import Dict, List, Sequence

from .config import Arm, Experiment
from .grid import Cell, cells, summarize, unscoreable


class Sandbox:
    """The directory layout every stage agrees on."""

    def __init__(self, root: str):
        self.root = os.path.abspath(os.path.expanduser(root))
        self.cells_file = os.path.join(self.root, 'cells.json')
        self.cmds_dir = os.path.join(self.root, 'cmds')
        self.slurm_dir = os.path.join(self.root, 'slurm')
        self.slurm_logs_dir = os.path.join(self.slurm_dir, 'logs')
        self.results_dir = os.path.join(self.root, 'results')
        self.errors_dir = os.path.join(self.root, 'errors')
        self.runs_dir = os.path.join(self.root, 'runs')

    def create(self) -> None:
        for path in (self.root, self.cmds_dir, self.slurm_dir,
                     self.slurm_logs_dir, self.results_dir, self.errors_dir,
                     self.runs_dir):
            os.makedirs(path, exist_ok=True)

    def arm_results_dir(self, tag: str) -> str:
        return os.path.join(self.results_dir, tag)

    def result_file(self, tag: str, slug: str) -> str:
        return os.path.join(self.arm_results_dir(tag), f'{slug}.json')


def generate(args) -> int:
    experiment = Experiment.load(args.exp_dir)
    sandbox = Sandbox(args.sandbox_dir)
    sandbox.create()

    grid = experiment.grid
    if getattr(args, 'auto_windows', None):
        _apply_auto_windows(grid, args.auto_windows)

    planned = cells(grid, experiment.arms,
                    topics=args.topics, horizons=args.horizons,
                    budgets=args.budgets, as_of=args.as_of,
                    feature_sets=args.feature_sets, today=args.today)
    if not planned:
        print('No cells matched the grid; nothing to generate.')
        return 1

    dropped = unscoreable(grid, topics=args.topics, horizons=args.horizons,
                          today=args.today)
    # NEVER SILENT: a window whose realized end has not arrived cannot be
    # scored, and dropping it quietly would shrink the denominator a
    # hit rate is computed over without saying so.
    for line in dropped:
        print(f'note: not scoreable yet, dropped — {line}', file=sys.stderr)

    # The budget is PER SCENARIO ROUND, so a k-scenario cell can take up
    # to k budgets. A cell that cannot finish its rounds inside the time
    # limit does not come back with fewer scenarios — it comes back as a
    # TIMEOUT with NONE, because the rounds happen inside one call. That
    # turns a whole row of the grid into misses for a reason that has
    # nothing to do with the generator, so it is worth saying loudly
    # while the limits are still editable.
    overrunning = sorted({
        (c.budget, c.scenarios) for c in planned
        if c.budget * c.scenarios > experiment.time_limit_seconds})
    for budget, k in overrunning:
        print(f'WARNING: budget {budget:g}s x k={k} = {budget * k:g}s exceeds '
              f'the {experiment.time_limit_seconds}s cell limit. Those cells '
              f'can TIME OUT WITH NO SCENARIOS AT ALL, which scores as a '
              f'miss. Raise timelimit to at least {int(budget * k * 1.2)}s, '
              f'or lower the budget or k.', file=sys.stderr)

    with open(sandbox.cells_file, 'w') as handle:
        json.dump({'summary': summarize(planned),
                   'dropped-not-yet-scoreable': dropped,
                   'scoring': experiment.scoring,
                   'cells': [c.to_dict() for c in planned]}, handle, indent=2)

    prefix = _launcher_prefix(args)
    time_limit = experiment.time_limit_seconds
    memory_limit = experiment.memory_limit_mb

    per_arm: Dict[str, List[str]] = {}
    skipped = 0
    by_tag = {arm.tag: arm for arm in experiment.arms}
    for arm in experiment.arms:
        commands: List[str] = []
        os.makedirs(sandbox.arm_results_dir(arm.tag), exist_ok=True)
        for cell in planned:
            if cell.arm != arm.tag:
                continue
            if (args.skip_existing
                    and os.path.exists(sandbox.result_file(arm.tag, cell.slug))):
                skipped += 1
                continue
            commands.append(prefix + run_command(arm, cell, sandbox,
                                                 time_limit, memory_limit))
        per_arm[arm.tag] = commands

    total = sum(len(c) for c in per_arm.values())
    if total == 0:
        print('Every cell already has a result; nothing to generate.')
        return 0

    written = _write_command_files(sandbox, per_arm)
    _write_slurm_arrays(sandbox, experiment, per_arm)
    _write_local_runner(sandbox, args.local_jobs)
    if args.per_task_scripts:
        _write_per_task_scripts(sandbox, experiment, per_arm)

    _report(sandbox, experiment, planned, per_arm, total, skipped,
            written, dropped)
    return 0


def _apply_auto_windows(grid, specs: Sequence[str]) -> None:
    """``--auto-windows outbreak=2020-02-01:2021-06-01:28`` — fill a
    topic's as-of list with evenly spaced dates instead of hand-picking."""
    from .grid import auto_windows

    for spec in specs:
        topic, _, rest = spec.partition('=')
        parts = rest.split(':')
        if len(parts) < 2:
            raise ValueError(f'--auto-windows wants TOPIC=START:STOP[:DAYS], '
                             f'got {spec!r}')
        every = int(parts[2]) if len(parts) > 2 else 28
        slot = grid.setdefault('windows', {}).setdefault(topic, {})
        slot['as-of'] = auto_windows(topic, parts[0], parts[1], every)


# ----------------------------------------------------------------------
# Commands
# ----------------------------------------------------------------------

def run_command(arm: Arm, cell: Cell, sandbox: Sandbox,
                time_limit: int, memory_limit: int) -> str:
    """The ``polybench run`` invocation for one cell.

    Paths are absolute and quoted: the command has to be runnable from
    any working directory, which is what a compute node gives you.
    """
    parts = [
        'polybench', 'run',
        '--arm', arm.tag,
        '--arm-cfg', arm.path or '',
        '--cell-id', cell.cell_id,
        '--topic', cell.topic,
        '--as-of', cell.as_of,
        '--horizon', str(cell.horizon),
        '--budget', str(cell.budget),
        '--scenarios', str(cell.scenarios),
        '--feature-set', cell.feature_set,
        '--results-dir', sandbox.arm_results_dir(arm.tag),
        '--errors-dir', sandbox.errors_dir,
        '--run-dir', sandbox.runs_dir,
        '--time-limit', str(time_limit),
        '--memory-limit', str(memory_limit),
    ]
    if cell.axes:
        parts += ['--axes', *cell.axes]
    if cell.panel:
        parts += ['--panel', *cell.panel]
    return ' '.join(shlex.quote(p) for p in parts)


def _launcher_prefix(args) -> str:
    """What has to happen before ``polybench`` is on PATH on the node."""
    if getattr(args, 'apptainer_image', None):
        image = shlex.quote(os.path.abspath(args.apptainer_image))
        return f'apptainer run --cleanenv {image} '
    if getattr(args, 'venv_dir', None):
        activate = shlex.quote(os.path.join(os.path.abspath(args.venv_dir),
                                            'bin', 'activate'))
        return f'. {activate} && '
    return ''


def _write_command_files(sandbox: Sandbox,
                         per_arm: Dict[str, List[str]]) -> Dict[str, str]:
    written = {}
    everything: List[str] = []
    for tag, commands in per_arm.items():
        if not commands:
            continue
        path = os.path.join(sandbox.cmds_dir, f'{tag}.txt')
        with open(path, 'w') as handle:
            handle.write('\n'.join(commands) + '\n')
        written[tag] = path
        everything.extend(commands)

    combined = os.path.join(sandbox.cmds_dir, 'generated_cmds.sh')
    with open(combined, 'w') as handle:
        handle.write('#!/bin/bash\n')
        handle.write('\n'.join(everything) + '\n')
    _make_executable(combined)
    written['__all__'] = combined
    return written


# ----------------------------------------------------------------------
# Slurm
# ----------------------------------------------------------------------

def _slurm_directives(experiment: Experiment, job_name: str,
                      sandbox: Sandbox) -> List[str]:
    slurm = experiment.slurm
    lines = [
        f'#SBATCH --job-name={job_name}',
        f'#SBATCH --output={sandbox.slurm_logs_dir}/%x_%A_%a.out',
        f'#SBATCH --error={sandbox.slurm_logs_dir}/%x_%A_%a.err',
        f'#SBATCH --cpus-per-task={slurm.get("cpus-per-task", 1)}',
        f'#SBATCH --mem={experiment.slurm_memory}',
        f'#SBATCH --time={experiment.slurm_time}',
    ]
    for key, flag in (('partition', '--partition'), ('account', '--account'),
                      ('qos', '--qos')):
        value = slurm.get(key)
        if value:
            lines.append(f'#SBATCH {flag}={value}')
    for directive in slurm.get('extra-directives') or []:
        directive = str(directive).strip()
        lines.append(directive if directive.startswith('#SBATCH')
                     else f'#SBATCH {directive}')
    return lines


def _write_slurm_arrays(sandbox: Sandbox, experiment: Experiment,
                        per_arm: Dict[str, List[str]]) -> List[str]:
    """One job array per arm, split so no array exceeds ``MaxArraySize``."""
    slurm = experiment.slurm
    chunk_size = int(slurm.get('max-array-size') or 1000)
    throttle = int(slurm.get('max-parallel-jobs') or 0)
    scripts: List[str] = []

    for tag, commands in per_arm.items():
        if not commands:
            continue
        cmd_file = os.path.join(sandbox.cmds_dir, f'{tag}.txt')
        chunks = [(i, min(i + chunk_size, len(commands)))
                  for i in range(0, len(commands), chunk_size)]
        for number, (start, end) in enumerate(chunks, start=1):
            suffix = f'.{number}' if len(chunks) > 1 else ''
            job_name = f'polybench-{tag}{suffix}'
            array = f'0-{end - start - 1}'
            if throttle > 0:
                array += f'%{throttle}'
            body = '\n'.join([
                '#!/bin/bash',
                *_slurm_directives(experiment, job_name, sandbox),
                f'#SBATCH --array={array}',
                '',
                '# Each array index picks its own line out of the command',
                '# file, so the whole sweep is one submission.',
                'set -uo pipefail',
                f'CMD_FILE={shlex.quote(cmd_file)}',
                f'OFFSET={start}',
                'LINE=$((OFFSET + SLURM_ARRAY_TASK_ID + 1))',
                'CMD=$(sed -n "${LINE}p" "$CMD_FILE")',
                'if [ -z "$CMD" ]; then',
                '    echo "no command at line $LINE of $CMD_FILE" >&2',
                '    exit 1',
                'fi',
                'echo "[$(date -Is)] host=$(hostname) line=$LINE"',
                'echo "$CMD"',
                'eval "$CMD"',
                'status=$?',
                'echo "[$(date -Is)] exit=$status"',
                '# The runner records timeouts and crashes itself, so a',
                '# non-zero exit is reported but not propagated: it must',
                '# not fail the rest of the array.',
                'exit 0',
                '',
            ])
            path = os.path.join(sandbox.slurm_dir, f'{job_name}.sbatch')
            with open(path, 'w') as handle:
                handle.write(body)
            _make_executable(path)
            scripts.append(path)

    submit = os.path.join(sandbox.slurm_dir, 'submit_all.sh')
    with open(submit, 'w') as handle:
        handle.write('#!/bin/bash\n# Submit every generated job array.\n'
                     'set -euo pipefail\n')
        for path in scripts:
            handle.write(f'sbatch {shlex.quote(path)}\n')
    _make_executable(submit)
    return scripts


def _write_per_task_scripts(sandbox: Sandbox, experiment: Experiment,
                            per_arm: Dict[str, List[str]]) -> None:
    """One ``.sbatch`` per cell, for sites without job arrays."""
    scripts_dir = os.path.join(sandbox.slurm_dir, 'per_task')
    os.makedirs(scripts_dir, exist_ok=True)
    submit = os.path.join(scripts_dir, 'submit_all.sh')
    with open(submit, 'w') as submit_handle:
        submit_handle.write('#!/bin/bash\nset -euo pipefail\n')
        for tag, commands in per_arm.items():
            for index, command in enumerate(commands):
                job_name = f'polybench-{tag}-{index}'
                path = os.path.join(scripts_dir, f'{job_name}.sbatch')
                with open(path, 'w') as handle:
                    handle.write('\n'.join([
                        '#!/bin/bash',
                        *_slurm_directives(experiment, job_name, sandbox),
                        '', command, '',
                    ]))
                submit_handle.write(f'sbatch {shlex.quote(path)}\n')
    _make_executable(submit)


def _write_local_runner(sandbox: Sandbox, jobs: int) -> None:
    """A no-slurm fallback: the same commands, N at a time."""
    path = os.path.join(sandbox.root, 'run_local.sh')
    combined = os.path.join(sandbox.cmds_dir, 'generated_cmds.sh')
    with open(path, 'w') as handle:
        handle.write('\n'.join([
            '#!/bin/bash',
            '# Run the whole sweep locally, N cells at a time.',
            '# Usage: ./run_local.sh [jobs]',
            'set -uo pipefail',
            f'JOBS=${{1:-{max(1, jobs)}}}',
            f'CMDS={shlex.quote(combined)}',
            '',
            'if command -v parallel >/dev/null 2>&1; then',
            '    grep -v "^#" "$CMDS" | grep -v "^[[:space:]]*$" | '
            'parallel -j "$JOBS" --halt never',
            '    exit 0',
            'fi',
            '',
            '# No GNU parallel: keep at most $JOBS children alive. (xargs -I',
            '# is not an option — BSD xargs caps the replacement at 255 bytes',
            '# and these commands are far longer than that.)',
            'while IFS= read -r cmd; do',
            '    case "$cmd" in ""|"#"*) continue ;; esac',
            '    while [ "$(jobs -rp | wc -l | tr -d " ")" -ge "$JOBS" ]; '
            'do sleep 0.5; done',
            '    bash -c "$cmd" &',
            'done < "$CMDS"',
            'wait',
            '',
        ]))
    _make_executable(path)


# ----------------------------------------------------------------------
# Reporting
# ----------------------------------------------------------------------

def _report(sandbox, experiment, planned, per_arm, total, skipped,
            written, dropped) -> None:
    counts = summarize(planned)
    print(f'Experiment      : {experiment.name} ({experiment.path})')
    print(f'Sandbox         : {sandbox.root}')
    print(f'Time limit      : {experiment.time_limit_seconds}s per cell '
          f'(slurm --time={experiment.slurm_time})')
    print(f'Memory limit    : {experiment.memory_limit_mb}MB per cell '
          f'(slurm --mem={experiment.slurm_memory})')
    print(f'Cells           : {len(planned)}')
    for key in ('per-topic', 'per-horizon', 'per-budget', 'per-feature-set'):
        pretty = ', '.join(f'{k}:{v}' for k, v in counts[key].items())
        print(f'  {key:<16} {pretty}')
    print(f'Arms            : {len(experiment.arms)}')
    for tag, commands in per_arm.items():
        print(f'  {tag:<24} {len(commands):>6} commands')
    if skipped:
        print(f'Skipped         : {skipped} cells that already have results')
    if dropped:
        print(f'Not yet scoreable: {len(dropped)} (window has not closed)')
    print(f'Total commands  : {total}')
    print()
    print(f'Commands        : {written.get("__all__")}')
    print(f'Slurm arrays    : {sandbox.slurm_dir}')
    print(f'Submit with     : bash '
          f'{os.path.join(sandbox.slurm_dir, "submit_all.sh")}')
    print(f'Or run locally  : bash '
          f'{os.path.join(sandbox.root, "run_local.sh")} 8')


def _make_executable(path: str) -> None:
    mode = os.stat(path).st_mode
    os.chmod(path, mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
