"""Generate a slurm job array for the incident backtests — one array
task per incident.

Each task runs run.py on ONE incident file, which covers every one of
that incident's leads under the chosen arms; the incident files are
self-contained, so the task needs nothing but its own line. Stdlib
only: a sweep is planned anywhere, and only the compute nodes carry
the engine.

    python experiments/gen_slurm.py                          # all of incidents/
    python experiments/gen_slurm.py --arm all --mem 16G --partition compute
    python experiments/gen_slurm.py --partition compute --qos normal
    python experiments/gen_slurm.py incidents/russia-*.json --time 08:00:00

writes slurm/
    cmds.txt          one run.py command per line — line i+1 is array index i
    incidents.sbatch  the job array (submit with sbatch)
    submit.sh         convenience wrapper
    manifest.json     index -> incident, leads, arms, and the time estimate
    logs/             where slurm writes %x-%A-%a.out

The array's --time is the LARGEST per-incident estimate (solve budgets
x leads x engine arms, plus grounding/compile overhead and headroom) —
slurm arrays share one limit, and the manifest records each incident's
own estimate so an outlier is visible before it runs. Override with
--time.

WARM FIRST. Compute nodes are assumed offline; every source an
incident reads must already sit in examples/cameo/gdelt-cache/. On a
networked (login) node:

    venv/bin/python experiments/run.py experiments/incidents/*.json --warm

The cache is per publish-day and shared across incidents and arms;
interrupting is safe and re-running resumes.
"""

import argparse
import glob
import json
import math
import os
import stat
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

#: rough per-lead overhead beyond the solve budgets, seconds: the
#: grounding + record reads, the ASPPlanner compile + clingo grounding
#: per engine arm, and the replay/scoring tail. Generous on purpose —
#: an array's time limit kills, and a killed task reports nothing
GROUND_OVERHEAD = 300
COMPILE_OVERHEAD = 600
HEADROOM = 1.25          # multiplicative, on top of everything
FLOOR = 1800             # no task under half an hour


def hms(seconds):
    seconds = int(math.ceil(seconds / 60.0)) * 60
    return (f'{seconds // 3600:02d}:{seconds % 3600 // 60:02d}:'
            f'{seconds % 60:02d}')


def estimate(spec, arms, overrides):
    """Worst-case wall seconds for one incident: every lead, every
    arm, every scenario at full budget — the budget is a per-round
    cap, so this is a ceiling, not a forecast."""
    eng = dict(spec.get('engine', {}))
    leads = len(spec.get('as_of', []))
    k = overrides.get('scenarios') or eng.get('scenarios', 4)
    budget = overrides.get('budget') or eng.get('budget', 300)
    engine_arms = sum(1 for a in arms if a != 'base-rate')
    solve = leads * engine_arms * k * budget
    overhead = leads * (GROUND_OVERHEAD + engine_arms * COMPILE_OVERHEAD)
    return max(FLOOR, (solve + overhead) * HEADROOM)


SBATCH = """\
#!/bin/bash
#SBATCH --job-name=polyscene-incidents
#SBATCH --array=0-{last}
#SBATCH --time={time}
#SBATCH --mem={mem}
#SBATCH --cpus-per-task=1
#SBATCH --output={slurm_dir}/logs/%x-%A-%a.out
{extra}
set -u
CMD_FILE="{slurm_dir}/cmds.txt"
LINE=$((SLURM_ARRAY_TASK_ID + 1))
CMD=$(sed -n "${{LINE}}p" "$CMD_FILE")
[ -n "$CMD" ] || {{ echo "no command at line $LINE of $CMD_FILE" >&2; exit 1; }}
echo "[$(date)] task $SLURM_ARRAY_TASK_ID: $CMD"
exec bash -c "$CMD"
"""


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('incidents', nargs='*', metavar='INCIDENT.json',
                   help='incident files (default: incidents/*.json '
                        'beside this script)')
    p.add_argument('--arm', choices=['polyscene', 'random', 'base-rate',
                                     'all'],
                   default='all',
                   help='arm(s) each task runs (default all — the '
                        'campaign needs the nulls)')
    p.add_argument('--time', metavar='HH:MM:SS',
                   help='array time limit (default: the largest '
                        'per-incident estimate)')
    p.add_argument('--mem', default='16G',
                   help='memory per task (default 16G)')
    p.add_argument('--partition', help='slurm partition')
    p.add_argument('--account', help='slurm account')
    p.add_argument('--qos', help='slurm quality of service')
    p.add_argument('--python', metavar='PATH',
                   help='python the tasks run (default: the repo venv '
                        'beside this script)')
    p.add_argument('--budget', type=float,
                   help='passed through to run.py, and into the '
                        'time estimate')
    p.add_argument('--scenarios', type=int, metavar='K',
                   help='passed through to run.py, and into the '
                        'time estimate')
    p.add_argument('--horizon', type=int,
                   help='passed through to run.py')
    p.add_argument('--seed', type=int,
                   help='passed through to run.py (default: derived '
                        'from each as-of date)')
    p.add_argument('--out', metavar='DIR',
                   help='results directory passed to run.py '
                        '(default: run.py\'s own results/)')
    p.add_argument('--slurm-dir', default=os.path.join(HERE, 'slurm'),
                   help='where the array files land (default: slurm/ '
                        'beside this script)')
    args = p.parse_args()

    paths = sorted(args.incidents or
                   glob.glob(os.path.join(HERE, 'incidents', '*.json')))
    if not paths:
        sys.exit('no incident files found')
    arms = (['polyscene', 'random', 'base-rate'] if args.arm == 'all'
            else [args.arm])
    python = args.python or os.path.join(
        os.path.dirname(HERE), 'venv', 'bin', 'python')
    run_py = os.path.join(HERE, 'run.py')

    passthrough = [f'--arm {args.arm}']
    for flag in ('budget', 'scenarios', 'horizon', 'seed', 'out'):
        value = getattr(args, flag)
        if value is not None:
            passthrough.append(f'--{flag} {value}')
    overrides = {'budget': args.budget, 'scenarios': args.scenarios}

    cmds, manifest, worst = [], [], 0
    for i, path in enumerate(paths):
        with open(path) as f:
            spec = json.load(f)
        secs = estimate(spec, arms, overrides)
        worst = max(worst, secs)
        cmds.append(' '.join([python, run_py, os.path.abspath(path)]
                             + passthrough))
        manifest.append({'index': i, 'incident': spec.get('name', path),
                         'file': os.path.abspath(path),
                         'leads': len(spec.get('as_of', [])),
                         'arms': arms, 'estimate': hms(secs)})

    slurm_dir = os.path.abspath(args.slurm_dir)
    os.makedirs(os.path.join(slurm_dir, 'logs'), exist_ok=True)
    with open(os.path.join(slurm_dir, 'cmds.txt'), 'w') as f:
        f.write('\n'.join(cmds) + '\n')
    with open(os.path.join(slurm_dir, 'manifest.json'), 'w') as f:
        json.dump(manifest, f, indent=1)

    extra = ''.join(f'#SBATCH --{k}={v}\n'
                    for k, v in (('partition', args.partition),
                                 ('account', args.account),
                                 ('qos', args.qos)) if v)
    sbatch_path = os.path.join(slurm_dir, 'incidents.sbatch')
    with open(sbatch_path, 'w') as f:
        f.write(SBATCH.format(last=len(cmds) - 1,
                              time=args.time or hms(worst),
                              mem=args.mem, slurm_dir=slurm_dir,
                              extra=extra))
    submit = os.path.join(slurm_dir, 'submit.sh')
    with open(submit, 'w') as f:
        f.write(f'#!/bin/sh\nexec sbatch "{sbatch_path}" "$@"\n')
    os.chmod(submit, os.stat(submit).st_mode | stat.S_IXUSR)

    print(f'{len(cmds)} task(s) -> {slurm_dir}')
    for row in manifest:
        print(f"  [{row['index']}] {row['incident']}: "
              f"{row['leads']} lead(s) x {len(row['arms'])} arm(s), "
              f"<= {row['estimate']}")
    print(f"array --time {args.time or hms(worst)}, --mem {args.mem}")
    print(f"\nwarm the caches on a networked node first:\n"
          f"  {python} {run_py} "
          f"{os.path.join(HERE, 'incidents', '*.json')} --warm\n"
          f"then: {submit}")


if __name__ == '__main__':
    main()
