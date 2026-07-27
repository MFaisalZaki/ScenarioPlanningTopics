#!/bin/bash
# The campaign without a scheduler: run each incident on this machine,
# N at a time, one log per incident under local-logs/.
#
#   ./run_local.sh                               # every incident, serial, --arm all
#   ./run_local.sh -j 2                          # two incidents at a time
#   ./run_local.sh incidents/russia-*.json -- --arm polyscene --budget 120
#
# Incident files (default: all of incidents/) come before --; anything
# after -- passes through to run.py verbatim (default: --arm all, the
# same campaign the slurm array runs). Incidents are independent, and
# the GDELT cache is shared and per-day, so parallel runs do not
# conflict — but an unwarmed run downloads, so ./warm.sh first is
# still the right order.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$(dirname "$HERE")/venv/bin/python"
[ -x "$PY" ] || { echo "run_local.sh: $PY not found — run ./setup.sh at the repo root first" >&2; exit 1; }

jobs_max=1
files=()
pass=()
while [ $# -gt 0 ]; do
    case "$1" in
        -j)        jobs_max="$2"; shift 2 ;;
        -j*)       jobs_max="${1#-j}"; shift ;;
        --)        shift; pass=("$@"); break ;;
        -h|--help) sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *)         files+=("$1"); shift ;;
    esac
done
[ "${#files[@]}" -gt 0 ] || files=("$HERE"/incidents/*.json)
[ "${#pass[@]}"  -gt 0 ] || pass=(--arm all)

logdir="$HERE/local-logs"
mkdir -p "$logdir"

pids=()
names=()
for f in "${files[@]}"; do
    while [ "$(jobs -rp | wc -l)" -ge "$jobs_max" ]; do sleep 5; done
    name="$(basename "$f" .json)"
    echo "== $name -> local-logs/$name.log"
    "$PY" "$HERE/run.py" "$f" "${pass[@]}" > "$logdir/$name.log" 2>&1 &
    pids+=($!)
    names+=("$name")
done

failed=0
i=0
for pid in "${pids[@]}"; do
    if wait "$pid"; then
        echo "ok   ${names[$i]}"
    else
        echo "FAIL ${names[$i]} (see local-logs/${names[$i]}.log)"
        failed=$((failed + 1))
    fi
    i=$((i + 1))
done
[ "$failed" -eq 0 ] || { echo "$failed incident(s) failed"; exit 1; }
echo "all ${#pids[@]} incident(s) done — results under results/"
