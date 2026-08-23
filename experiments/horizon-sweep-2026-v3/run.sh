#!/bin/sh
# Re-run of the horizon-sweep-2026 experiment on the encodings-v3 engine.
#
# Same experiment as ../horizon-sweep-2026-v2: the six-power board
# (United States, Israel, Iran, Russia, China, Ukraine) as of
# 2026-01-01 with 13 weeks of history behind the data-derived rates,
# a SPREAD of up to 20 scenarios per horizon distinct on
#   protagonist / focal_terminal_relation / antagonist / third_party_entry
# at 300s of solving per scenario.
#
# What differs: the engine layer is src/polyscene/encodings-v3 (v2 plus
# the foresight instruments), and the BOARD is not re-grounded from
# GDELT -- each horizon's compiled task facts and driver facts are read
# out of the shipped v2 dump (../horizon-sweep-2026-v2/results), so the
# world is bit-identical to the original run and the re-run needs no
# network. rerun.py mirrors ScenarioEngine.outcome()'s ban-and-resolve
# protocol exactly; nothing from the foresight layer is declared, so
# this is v3's default-behavior arm -- the new read-outs (signposts,
# the arc axis) ride along in every ledger for free.
#
# Serial by default; horizons are independent, so an operator with
# cores to spare can run several concurrently (each solve is pinned to
# one thread). BUDGET is seconds of solving per scenario, wall clock:
# incumbents under an expired budget are machine-relative, the
# distinctness of the fingerprints is not.
set -e
cd "$(dirname "$0")/../.."

[ -x venv/bin/python ] || sh setup.sh
mkdir -p experiments/horizon-sweep-2026-v3/results

K="${SCENARIOS:-20}"
BUDGET="${BUDGET:-300}"
for H in ${HORIZONS:-5 6 7 8 9 10}; do
    echo "== horizon $H (k=$K, budget ${BUDGET}s/scenario, encodings-v3) =="
    venv/bin/python experiments/horizon-sweep-2026-v3/rerun.py "$H" "$K" "$BUDGET" \
        2>&1 | tee "experiments/horizon-sweep-2026-v3/results/h$H.rerun.log"
done
echo "re-run complete: experiments/horizon-sweep-2026-v3/results"
