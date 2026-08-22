#!/bin/sh
# Paper experiment: horizon sweep on the six-power board.
#
# One board -- United States, Israel, Iran, Russia, China, Ukraine --
# grounded from GDELT as of 1 Jan 2026 with three months (13 weeks) of
# history behind the data-derived rates. Six runs, horizons 5..10, one
# per week-beat length. Every run enumerates a SPREAD of scenarios
# distinct on the axes the paper differentiates by:
#
#   protagonist              WHO the focal country is -- without this
#                            axis two tellings with different focal
#                            countries but the same relation readings
#                            count as the same scenario and the second
#                            is never sought
#   focal_terminal_relation  where the focal pair STANDS when the story
#                            closes (in_conflict .. allied), the value
#                            naming the pair -- so "ends at war with X"
#                            and "ends allied with X" are different
#                            scenarios, and so is the same ending with
#                            a different X
#   antagonist               who the opposition to the focal country is
#   third_party_entry        the deepest outside entry and the side it
#                            served (diplomatic / material / combat) --
#                            who came in as an ally, and for whom
#
# Per horizon H the run leaves three reproducibility artifacts in
# results/:
#   2026-01-01-hH.lp           the COMPLETE logic program handed to
#                              clingo -- directly re-runnable standalone
#                              (`clingo <file>` with a python-enabled
#                              build; the header carries a no-binary
#                              fallback invocation)
#   2026-01-01-hH.md           the narrated scenarios (world tables,
#                              every telling, how they differ)
#   2026-01-01-hH.ledger.json  the machine-readable account: cost
#                              vector, roles, premise, per-beat drivers,
#                              every implausibility charge
#   h H.log                    the run's full stdout/stderr
#
# Server notes:
#   - first run downloads GDELT daily exports for the window (Oct 2025 -
#     Jan 2026) into topics/cameo/gdelt-cache/; copy that directory from
#     a warmed machine to run offline, or let it fetch (network needed).
#   - BUDGET is seconds of solving PER SCENARIO, not per horizon: with
#     SCENARIOS unset the enumeration runs one budgeted round per
#     distinct scenario the board admits, plus one closing round that
#     comes back empty (the proof the axes are exhausted). A horizon
#     that yields N scenarios therefore costs up to (N+1)*BUDGET of
#     solving -- at BUDGET=300 and, say, 8 scenarios, ~45min per
#     horizon and several hours for the sweep. Bound the wall clock
#     with SCENARIOS=K (K rounds max) or a smaller BUDGET, not by
#     killing the run. Override for a bigger machine: BUDGET=900 sh run.sh
#   - horizons run longest-last; a partial sweep still leaves complete
#     artifacts for every finished horizon.

set -e
cd "$(dirname "$0")/../.."   # repo root

AS_OF=2026-01-01
HISTORY_WEEKS=13             # three months of GDELT history
COUNTRIES="USA ISR IRN RUS CHN UKR"
SPREAD="protagonist focal_terminal_relation antagonist third_party_entry"
HORIZONS="${HORIZONS:-5 6 7 8 9 10}"
BUDGET="${BUDGET:-300}"      # seconds of solving per scenario
SCENARIOS="${SCENARIOS:-20}" # within budget; set K to cap (cheapest first)

OUT="experiments/horizon-sweep-2026/results"
SANDBOX="topics/cameo/sandbox"

# the environment: venv + polyscene editable, which pins aspplanners
[ -x venv/bin/python ] || sh setup.sh
mkdir -p "$OUT"

for H in $HORIZONS; do
    echo "== horizon $H (as of $AS_OF, ${HISTORY_WEEKS}w history, budget ${BUDGET}s/scenario) =="
    # shellcheck disable=SC2086  -- COUNTRIES/SPREAD are word lists
    ./venv/bin/python topics/cameo/main.py \
        --gdelt $COUNTRIES \
        --as-of "$AS_OF" \
        --history-weeks "$HISTORY_WEEKS" \
        --horizon "$H" \
        --spread $SPREAD \
        ${SCENARIOS:+--scenarios "$SCENARIOS"} \
        --budget "$BUDGET" \
        --ledger \
        2>&1 | tee "$OUT/h$H.log"

    # keep the reproducibility artifacts beside the experiment: the
    # program, the narrated scenarios, the ledger. The .lp always
    # exists (dumped before solving); .md and .ledger.json only when a
    # story was found — a storyless horizon keeps its program and log
    # and the sweep moves on rather than aborting.
    for ext in lp md ledger.json; do
        if [ -f "$SANDBOX/$AS_OF-h$H.$ext" ]; then
            cp "$SANDBOX/$AS_OF-h$H.$ext" "$OUT/"
        else
            echo "WARNING: horizon $H produced no $AS_OF-h$H.$ext (no story within budget?)"
        fi
    done
    echo "== horizon $H done: see $OUT/ =="
done

echo "sweep complete: $OUT"
