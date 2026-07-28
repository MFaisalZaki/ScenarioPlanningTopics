#!/bin/bash
# The whole campaign, one command: generate the slurm array (one task
# per incident), warm the caches, and print — or with --submit, run —
# the sbatch. Everything else passes through to gen_slurm.py
# (--partition, --account, --qos, --time, --mem, --budget,
# --scenarios, --arm, --slurm-dir, ...; see gen_slurm.py --help).
#
#   ./campaign.sh --partition compute            # generate + warm, print the submit
#   ./campaign.sh --partition compute --submit   # ...and submit it
#   ./campaign.sh --no-warm --submit             # caches already warm
#
# No scheduler? ./run_local.sh runs the same campaign on this machine.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$(dirname "$HERE")/venv/bin/python"
[ -x "$PY" ] || { echo "campaign.sh: $PY not found — run ./setup.sh at the repo root first" >&2; exit 1; }

submit=0
warm=1
pass=()
sdir="$HERE/slurm"
prev=""
for a in "$@"; do
    case "$a" in
        --submit)      submit=1 ;;
        --no-warm)     warm=0 ;;
        --slurm-dir=*) sdir="${a#--slurm-dir=}"; pass+=("$a") ;;
        *)             [ "$prev" = "--slurm-dir" ] && sdir="$a"
                       pass+=("$a") ;;
    esac
    prev="$a"
done

echo "== generating the array (one task per incident)"
"$PY" "$HERE/gen_slurm.py" ${pass[@]+"${pass[@]}"}

if [ "$warm" -eq 1 ]; then
    echo
    echo "== warming the caches (interrupting is safe; --no-warm skips)"
    "$HERE/warm.sh"
else
    echo
    echo "== warm skipped (--no-warm): every GDELT day the sweep reads"
    echo "   must already sit in examples/cameo/gdelt-cache/"
fi

echo
if [ "$submit" -eq 1 ]; then
    command -v sbatch >/dev/null 2>&1 || {
        echo "campaign.sh: sbatch not found on this machine — run" >&2
        echo "  $sdir/submit.sh" >&2
        echo "on the cluster instead" >&2
        exit 1
    }
    echo "== submitting"
    exec "$sdir/submit.sh"
else
    echo "== ready. To submit:"
    echo "   $sdir/submit.sh"
fi
