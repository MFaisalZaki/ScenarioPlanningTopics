#!/bin/sh
# Ablation: the same spread, priced board-wide (control) and per dyad
# (dyad_rarity=1). Same budget both arms, so the comparison is like for
# like; the budget is smaller than the paper sweep's 300s, so read the
# arms against each other and not against Table 2.
set -e
cd /Users/mustafafaisal/Developer/scenario-generation/DiversityPlanning-Scenario-Planning
OUT=experiments/horizon-sweep-2026/results/ablation
SANDBOX=topics/cameo/sandbox
mkdir -p "$OUT"
BUDGET=${BUDGET:-60}
AS_OF=2026-01-01

for ARM in control dyad; do
    [ "$ARM" = dyad ] && CONST="--const dyad_rarity=1" || CONST=""
    for H in 5 7 10; do
        echo "== $ARM h$H =="
        ./venv/bin/python topics/cameo/main.py \
            --gdelt USA ISR IRN RUS CHN UKR \
            --as-of "$AS_OF" --history-weeks 13 --horizon "$H" \
            --spread protagonist focal_terminal_relation antagonist third_party_entry \
            --scenarios 10 --budget "$BUDGET" --ledger $CONST \
            > "$OUT/$ARM-h$H.log" 2>&1 || echo "  (arm failed)"
        for ext in md ledger.json; do
            [ -f "$SANDBOX/$AS_OF-h$H.$ext" ] && \
                cp "$SANDBOX/$AS_OF-h$H.$ext" "$OUT/$ARM-h$H.$ext"
        done
        echo "   done $ARM h$H"
    done
done
echo "ablation complete: $OUT"
