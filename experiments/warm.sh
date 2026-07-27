#!/bin/bash
# Warm every source the incident backtests read into the shared GDELT
# cache — run on a NETWORKED node before submitting a sweep, because a
# day a compute node cannot fetch is only a stderr warning and a
# thinner window, not an error. Interrupting is safe; re-running
# resumes (the cache is per publish-day, shared across incidents and
# arms).
#
#   ./warm.sh                                    # every incident
#   ./warm.sh incidents/russia-ukraine-2022.json # just one
#   ./warm.sh incidents/*.json --history-weeks 8 # flags pass to run.py
#
# Arguments ending in .json select incidents (default: all of
# incidents/); everything else passes through to run.py.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="$(dirname "$HERE")/venv/bin/python"
[ -x "$PY" ] || { echo "warm.sh: $PY not found — run ./setup.sh at the repo root first" >&2; exit 1; }

files=()
flags=()
for a in "$@"; do
    case "$a" in
        *.json) files+=("$a") ;;
        *)      flags+=("$a") ;;
    esac
done
[ "${#files[@]}" -gt 0 ] || files=("$HERE"/incidents/*.json)

exec "$PY" "$HERE/run.py" "${files[@]}" --warm ${flags[@]+"${flags[@]}"}
