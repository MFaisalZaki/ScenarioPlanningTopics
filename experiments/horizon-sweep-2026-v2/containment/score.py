#!/usr/bin/env python3
"""Score each v2 scenario's terminal focal relation against the realised
weekly record (walk-full.json): realised at week h, by week h, by now."""
import json, sys
from pathlib import Path

ROOT = Path("/Users/mustafafaisal/Developer/scenario-generation/DiversityPlanning-Scenario-Planning/experiments")
WALK = json.load(open(sys.argv[1]))

ISO = {"united-states": "USA", "israel": "ISR", "iran": "IRN",
       "russia": "RUS", "china": "CHN", "ukraine": "UKR"}

def pairkey(a, b):
    return "-".join(sorted((ISO[a], ISO[b])))

def parse_rel(rel):
    # "hostile(israel, iran)" -> ("hostile", pairkey)
    if not rel:
        return None
    lvl, rest = rel.split("(", 1)
    a, b = [x.strip() for x in rest.rstrip(")").split(",")]
    return lvl, pairkey(a, b)

def realised_in_week(lvl, pk, week):
    w = WALK.get(str(week))
    if not w or "error" in w:
        return None
    if lvl == "talks":
        return pk in w["talks"]
    if lvl == "partners":
        return pk in w["partners"]
    if lvl == "neutral":
        return w["ladder"].get(pk, "neutral") == "neutral"
    return w["ladder"].get(pk) == lvl

weeks_avail = sorted(int(k) for k, v in WALK.items() if "error" not in v)
NOW = max(weeks_avail)
print(f"weeks available: {weeks_avail[0]}..{NOW}")

for h in [5, 6, 7, 8, 9, 10]:
    d = json.load(open(ROOT / f"horizon-sweep-2026-v2/results/2026-01-01-h{h}.ledger.json"))
    rels = d["features"]["focal_terminal_relation"]
    print(f"\n===== horizon {h} =====")
    at = by = ever = scored = 0
    for i, rel in enumerate(rels):
        p = parse_rel(rel)
        if p is None:
            print(f"  s{i+1:>2}: (no focal terminal relation) — not scored")
            continue
        scored += 1
        lvl, pk = p
        r_at = realised_in_week(lvl, pk, h)
        wks = [w for w in weeks_avail if w >= 1 and realised_in_week(lvl, pk, w)]
        r_by = any(w <= h for w in wks)
        r_ever = bool(wks)
        at += bool(r_at); by += r_by; ever += r_ever
        span = ""
        if wks:
            span = f" (weeks {','.join(str(w) for w in wks[:6])}{'…' if len(wks) > 6 else ''})"
        mark = "AT-h" if r_at else ("BY-h" if r_by else ("LATER" if r_ever else "never"))
        print(f"  s{i+1:>2}: {rel:<32} -> {mark}{span}")
    print(f"  -- scored {scored}: at week h {at}, by week h {by}, by now (wk {NOW}) {ever}")
