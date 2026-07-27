#!/usr/bin/env bash
#
# One script from a fresh checkout to an sbatch command.
#
# Creates (or reuses) the virtualenv, installs polyscene and this harness
# into it, warms the data caches so the compute nodes never touch the
# network, writes an experiment with the limits you give, and generates
# the slurm job arrays. It ends by printing the command that starts the
# sweep.
#
# Everything it asks for also has a flag, so a scripted run is the same
# script:
#
#   ./setup_benchmark.sh --time-limit 1h --memory-limit 16GB \
#                        --topics outbreak --horizons "4 8 12" \
#                        --budgets "30 120 600" --partition compute --yes
#
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$HERE")"

VENV="$ROOT/venv"
EXP_DIR="$HERE/experiment"
SANDBOX="$HERE/sandbox"
TIME_LIMIT=""
MEMORY_LIMIT=""
TOPICS=""
HORIZONS=""
BUDGETS=""
PARTITION=""
ACCOUNT=""
MAX_PARALLEL=""
TODAY=""
ASSUME_YES=0
WARM_CACHE=1
SKIP_EXISTING=0

die() { echo "error: $*" >&2; exit 1; }
say() { printf '\033[1m%s\033[0m\n' "$*"; }

usage() {
    sed -n '2,/^set -uo/p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//;$d'
    cat <<'USAGE'
Flags:
  --venv DIR             virtualenv to create/reuse   (default: ../venv)
  --exp-dir DIR          experiment directory         (default: ./experiment)
  --sandbox-dir DIR      where results land           (default: ./sandbox)
  --time-limit T         per cell, e.g. 1h or 01:00:00
  --memory-limit M       per cell, e.g. 16GB
  --topics "a b"         topics to sweep              (default: outbreak)
  --horizons "4 8 12"    horizons to sweep
  --budgets "30 120"     per-scenario solving budgets, seconds
  --partition NAME       slurm partition
  --account NAME         slurm account
  --max-parallel N       array throttle (--array=...%N)
  --today YYYY-MM-DD     pretend today is this date when deciding which
                         realized windows have closed
  --no-warm-cache        do not pre-download the data sources
  --skip-existing        keep results already in the sandbox
  --yes                  never prompt
USAGE
    exit 0
}

while [ $# -gt 0 ]; do
    case "$1" in
        --venv) VENV="$2"; shift 2 ;;
        --exp-dir) EXP_DIR="$2"; shift 2 ;;
        --sandbox-dir) SANDBOX="$2"; shift 2 ;;
        --time-limit) TIME_LIMIT="$2"; shift 2 ;;
        --memory-limit) MEMORY_LIMIT="$2"; shift 2 ;;
        --topics) TOPICS="$2"; shift 2 ;;
        --horizons) HORIZONS="$2"; shift 2 ;;
        --budgets) BUDGETS="$2"; shift 2 ;;
        --partition) PARTITION="$2"; shift 2 ;;
        --account) ACCOUNT="$2"; shift 2 ;;
        --max-parallel) MAX_PARALLEL="$2"; shift 2 ;;
        --today) TODAY="$2"; shift 2 ;;
        --no-warm-cache) WARM_CACHE=0; shift ;;
        --skip-existing) SKIP_EXISTING=1; shift ;;
        --yes|-y) ASSUME_YES=1; shift ;;
        -h|--help) usage ;;
        *) die "unknown flag: $1 (try --help)" ;;
    esac
done

ask() {
    local prompt="$1" default="$2" answer
    if [ "$ASSUME_YES" = 1 ]; then echo "$default"; return; fi
    read -r -p "$prompt [$default]: " answer </dev/tty || answer=""
    echo "${answer:-$default}"
}

[ -n "$TIME_LIMIT" ]   || TIME_LIMIT="$(ask 'Time limit per cell' '1h')"
[ -n "$MEMORY_LIMIT" ] || MEMORY_LIMIT="$(ask 'Memory limit per cell' '16GB')"
[ -n "$TOPICS" ]       || TOPICS="$(ask 'Topics to sweep' 'outbreak')"

# ----------------------------------------------------------------------
say "==> virtualenv: $VENV"
if [ ! -x "$VENV/bin/python" ]; then
    python3 -m venv "$VENV" || die "could not create $VENV"
fi
"$VENV/bin/python" -m pip install --quiet --upgrade pip setuptools wheel \
    || die "pip bootstrap failed"

say "==> installing polyscene (editable) and polybench"
"$VENV/bin/python" -m pip install --quiet -e "$ROOT" \
    || die "installing polyscene failed — is $ROOT/pyproject.toml present?"
"$VENV/bin/python" -m pip install --quiet -e "$HERE" \
    || die "installing polybench failed"

"$VENV/bin/python" - <<'PY' || die "the install does not import"
import polyscene, polybench, clingo
print(f'  polyscene ok, polybench {polybench.__version__}, clingo {clingo.__version__}')
PY

# ----------------------------------------------------------------------
# The compute nodes must never touch the network: an array of hundreds of
# tasks all fetching a 44 MB policy panel at once is both slow and rude,
# and a node without egress would fail every cell for a reason that has
# nothing to do with the experiment. Warming here downloads each source
# ONCE, into the caches beside the topics.
if [ "$WARM_CACHE" = 1 ]; then
    say "==> warming the data caches (one download per source, not per cell)"
    for topic in $TOPICS; do
        "$VENV/bin/python" - "$topic" <<'PY'
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath('.')), 'examples'))
topic = sys.argv[1]
try:
    if topic == 'outbreak':
        sys.path.insert(0, 'examples')
        from outbreak.grounder import OutbreakGrounder
        g = OutbreakGrounder(['KR', 'IT', 'VN', 'TH', 'SG', 'US'],
                             as_of='2021-01-15')
        g.cases(); g.policy(); g.denominators(); g.outbreak_news()
        print('  outbreak: OxCGRT, JHU, World Bank and WHO DON cached')
    else:
        print(f'  {topic}: no warm step wired up; cells will fetch on first use')
except Exception as error:
    print(f'  {topic}: warm failed ({type(error).__name__}: {error}); '
          f'cells will fetch on first use')
PY
    done
fi

# ----------------------------------------------------------------------
say "==> experiment: $EXP_DIR"
if [ ! -f "$EXP_DIR/exp-details.json" ]; then
    "$VENV/bin/polybench" init --exp-dir "$EXP_DIR" \
        --time-limit "$TIME_LIMIT" --memory-limit "$MEMORY_LIMIT" \
        --topics $TOPICS || die "polybench init failed"
else
    echo "  reusing the experiment already there (local edits survive)"
fi

# Any arm template this experiment does not have yet is copied in;
# existing files are never overwritten, so local edits survive a re-run.
mkdir -p "$EXP_DIR/arms"
for template in "$HERE/exp-configurations/default/arms/"*.json; do
    [ -e "$template" ] || continue
    target="$EXP_DIR/arms/$(basename "$template")"
    [ -e "$target" ] || cp "$template" "$target"
done

"$VENV/bin/python" - "$EXP_DIR/exp-details.json" \
    "$TIME_LIMIT" "$MEMORY_LIMIT" "$PARTITION" "$ACCOUNT" "$MAX_PARALLEL" \
    "$HORIZONS" "$BUDGETS" <<'PY' || die "could not update exp-details.json"
import json, sys
path, time_limit, memory, partition, account, parallel, horizons, budgets = sys.argv[1:9]
with open(path) as handle:
    details = json.load(handle)
cfgs = details.setdefault('cfgs', {})
if time_limit: cfgs['timelimit'] = time_limit
if memory:     cfgs['memorylimit'] = memory
slurm = cfgs.setdefault('slurm', {})
if partition: slurm['partition'] = partition
if account:   slurm['account'] = account
if parallel:  slurm['max-parallel-jobs'] = int(parallel)
grid = details.setdefault('grid', {})
if horizons: grid['horizons'] = [int(h) for h in horizons.split()]
if budgets:  grid['budgets'] = [float(b) for b in budgets.split()]
with open(path, 'w') as handle:
    json.dump(details, handle, indent=4)
    handle.write('\n')
print(f'  limits {cfgs["timelimit"]} / {cfgs["memorylimit"]}; '
      f'horizons {grid.get("horizons")}; budgets {grid.get("budgets")}')
PY

# ----------------------------------------------------------------------
say "==> generating the sweep into $SANDBOX"
GENERATE_ARGS=(generate --exp-dir "$EXP_DIR" --sandbox-dir "$SANDBOX"
               --venv-dir "$VENV")
[ -n "$TODAY" ] && GENERATE_ARGS+=(--today "$TODAY")
[ "$SKIP_EXISTING" = 1 ] && GENERATE_ARGS+=(--skip-existing)
"$VENV/bin/polybench" "${GENERATE_ARGS[@]}" || die "generate failed"

cat <<EOF

$(say '==> ready')

  submit the sweep : bash $SANDBOX/slurm/submit_all.sh
  watch it         : squeue -u \$USER -n polybench
  or run locally   : bash $SANDBOX/run_local.sh 8

  then             : $VENV/bin/polybench analyze --sandbox-dir $SANDBOX
  and              : $VENV/bin/polybench report  --sandbox-dir $SANDBOX

  the cost question, separately:
                     $VENV/bin/polybench profile --topic outbreak --horizon 10
EOF
