#!/usr/bin/env python3
"""Walk window_relations forward from 2026-01-01, one 7-day window per week,
dumping each week's ladder/talks/partners to JSON."""
import json, sys, datetime
sys.path.insert(0, "/Users/mustafafaisal/Developer/scenario-generation/DiversityPlanning-Scenario-Planning")
from topics.cameo.grounder import GdeltGrounder

COUNTRIES = ["USA", "ISR", "IRN", "RUS", "CHN", "UKR"]
BOARD = datetime.date(2026, 1, 1)
OUT = sys.argv[1] if len(sys.argv) > 1 else "walk.json"
WEEKS = range(int(sys.argv[2]), int(sys.argv[3]) + 1) if len(sys.argv) > 3 else range(0, 33)

rows = {}
for w in WEEKS:
    anchor = BOARD + datetime.timedelta(days=7 * w)
    g = GdeltGrounder(COUNTRIES, days=7, as_of=anchor)
    try:
        ladder, talks, partners = g.window_relations()
    except Exception as e:
        print(f"week {w} ({anchor}): FAILED {e}", flush=True)
        rows[str(w)] = {"anchor": str(anchor), "error": str(e)}
        continue
    rows[str(w)] = {
        "anchor": str(anchor),
        "ladder": {"-".join(p): v for p, v in ladder.items()},
        "talks": ["-".join(p) for p in talks],
        "partners": ["-".join(p) for p in partners],
        "coverage": dict(sorted(g.coverage.items())),
    }
    nontrivial = {k: v for k, v in rows[str(w)]["ladder"].items() if v != "neutral"}
    print(f"week {w} ({anchor}): {nontrivial} talks={rows[str(w)]['talks']}", flush=True)
    json.dump(rows, open(OUT, "w"), indent=1)
print("done ->", OUT)
