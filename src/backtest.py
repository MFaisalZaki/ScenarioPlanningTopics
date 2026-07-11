"""Backtest the generator against what actually happened.

Ground the world at a historical date T, generate the diverse portfolio
from that snapshot, reground at T+delta, and score the portfolio against
the realized world. This is ensemble-forecast verification, not point
accuracy — the portfolio is diverse by construction, so the questions are
coverage and sharpness:

  realized stratum   which delta stratum (new-war/escalation/resolution/
                     frozen) reality landed in, and which futures share it
  nearest future     min ladder distance from the realized dyad-level
                     vector to any generated future's final state
                     (levels are ordinal: neutral 0 .. in-conflict 3;
                     distance = sum over dyads of |realized - future|)
  skill              persistence-baseline distance minus nearest-future
                     distance: positive iff the portfolio beats "nothing
                     changes" at describing where the world went
  move coverage      of the dyads that actually moved, the fraction some
                     future moved in the same direction
  indicator firing   each future carries a leading indicator (scenario.py:
                     the earliest news-observable event separating it from
                     its siblings); the realized interval is scanned for
                     each indicator's (CAMEO root, actors) event class —
                     did the nearest future's tripwire actually trip, and
                     how many indicators fired portfolio-wide (all firing
                     every window = too generic to discriminate)

Scored set: the security ladder only. Curated statics (partners table,
alliances) don't move at these horizons; talks/discontent/mobilized are
recorded in the .json for later but not scored. The horizon has no
timescale, so --delta is a modelling probe: sweep 14/30/60 to see which
horizon the portfolio's dynamics correspond to.

Usage (one window; add --windows/--stride for a sweep):
  python backtest.py --countries USA CHN RUS UKR POL BLR \
      --as-of 2026-06-01 --delta 30

Writes backtests/<T>+<delta>d.md (+ .json sidecar) per window, plus the
grounded problem file for reproducibility. GDELT dailies download into
the shared cache on first use; a window needs ~(--days + 1) files per end,
plus the full --delta interval for the indicator scan (a sweep's windows
overlap, so the cache amortizes it).
"""

import argparse
import json
import sys
from datetime import date, timedelta
from itertools import combinations
from pathlib import Path

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None

from fbi_ext import init_fbi, ForbiddenBehaviorSMTPlanner
from gdelt_grounding import GdeltGrounder
from main import DOMAIN, build_dims, pick_strata
from narrate import Narrator
from scenario import Scenario, stamp_indicators

# the security ladder, index = severity; 'cooperative' verdicts fold to 0
LEVEL_INDEX = {"neutral": 0, "cooperative": 0, "tense": 1, "hostile": 2,
               "in-conflict": 3}
LEVEL_NAMES = ["neutral", "tense", "hostile", "in-conflict"]


# --- pure metric functions (unit-tested in tests/test_backtest.py) -----------

def stats_levels(stats, countries):
    """Dyad -> ladder level from a grounding stats dict; keys are
    sorted (code, code) tuples."""
    levels = {}
    for i, a in enumerate(countries):
        for b in countries[i + 1:]:
            entry = stats.get(f"{a}-{b}") or stats.get(f"{b}-{a}") or {}
            levels[tuple(sorted((a, b)))] = LEVEL_INDEX[entry.get("status", "neutral")]
    return levels


def realized_stratum(lv0, lvR):
    """The delta stratum reality landed in — same definitions as the
    ScenarioShape delta strata (W: new war; A: any rise; R: a standing
    war now below in-conflict)."""
    new_war = any(lvR[d] == 3 and lv0[d] < 3 for d in lv0)
    rose = any(lvR[d] > lv0[d] for d in lv0)
    resolved = any(lv0[d] == 3 and lvR[d] < 3 for d in lv0)
    if new_war:
        return "new-war"
    if rose:
        return "escalation"
    if resolved:
        return "resolution"
    return "frozen"


def distance(x, y):
    """Sum over dyads of the ordinal ladder gap."""
    return sum(abs(x[d] - y[d]) for d in x)


def covered_moves(lv0, lvR, future_levels):
    """(covered, missed): realized dyad moves some future anticipated in
    the same direction, and those none did."""
    covered, missed = [], []
    for d in lv0:
        move = lvR[d] - lv0[d]
        if move == 0:
            continue
        anticipated = any((f[d] - lv0[d]) * move > 0 for f in future_levels)
        (covered if anticipated else missed).append(d)
    return covered, missed


def indicator_fired(indicator, roots, code_by_pddl):
    """(fired, first event date) for one future's leading indicator
    against a realized interval's observed event classes (the grounder's
    observed_roots() dict). fired is None when the indicator is
    unscorable: no indicator at all, or a 3+-actor signature (a mediation
    trio has no single dyadic query). Mutual indicators match either
    direction; domestic ones use the grounder's self-target keying."""
    if not indicator:
        return None, None
    root = indicator["cameo_root"]
    actors = [code_by_pddl.get(a, a) for a in indicator["actors"]]
    if len(actors) == 1:
        keys = [(actors[0], actors[0], root)]
    elif len(actors) == 2:
        a, b = actors
        keys = [(a, b, root)] + ([(b, a, root)] if indicator["mutual"] else [])
    else:
        return None, None
    hits = [roots[k] for k in keys if k in roots]
    if not hits:
        return False, None
    return True, min(h[1] for h in hits)


# --- portfolio plumbing --------------------------------------------------------

def state_levels(task, state, pddl_by_code):
    """Dyad -> ladder level read off a simulated UP state, keyed like
    stats_levels (sorted code tuples); relations are symmetric by
    invariant, so one direction is probed."""
    levels = {}
    codes = sorted(pddl_by_code)
    for i, a in enumerate(codes):
        for b in codes[i + 1:]:
            oa, ob = task.object(pddl_by_code[a]), task.object(pddl_by_code[b])
            for idx, name in ((3, "in-conflict"), (2, "hostile"), (1, "tense")):
                if state.get_value(task.fluent(name)(oa, ob)).is_true():
                    levels[(a, b)] = idx
                    break
            else:
                levels[(a, b)] = 0
    return levels


def generate_portfolio(problem_path, horizon, per_stratum):
    """One FBI run per stratum (as main.py does), but keeping each
    stratum's parsed task so final states stay readable."""
    task0 = PDDLReader().parse_problem(DOMAIN, str(problem_path))
    scheme, strata = pick_strata("auto", task0)
    print(f"  strata ({scheme}): {', '.join(name for name, _ in strata)}")
    portfolio = []
    for stratum, shape in strata:
        task = PDDLReader().parse_problem(DOMAIN, str(problem_path))
        planner = ForbiddenBehaviorSMTPlanner(task, build_dims(shape),
                                              horizon_length=horizon,
                                              horizon_planning_mode=True)
        plans = planner.plan(per_stratum)
        narrator = Narrator(task)
        portfolio += [(task, Scenario(task, plan, stratum, narrator))
                      for plan in plans]
    return portfolio


# --- one backtest window --------------------------------------------------------

def run_window(countries, t0, delta, days, horizon, per_stratum, out_dir):
    t1 = t0 + timedelta(days=delta)
    if t1 >= date.today():
        sys.exit(f"window end {t1} is not in the past yet — pick an earlier "
                 f"--as-of or a shorter --delta")
    tag = f"{t0}+{delta}d"
    print(f"window {tag}: grounding both ends")

    start = GdeltGrounder(countries, days=days, as_of=t0)
    problem_path = out_dir / f"problem-{t0}.pddl"
    stats0 = start.ground(problem_path)
    statsR = GdeltGrounder(countries, days=days, as_of=t1).problem()[1]
    codes = start.countries
    if not any(e.get("events") for k, e in statsR.items()
               if k not in ("protests", "traits")):
        sys.exit(f"no GDELT events found for {t1} — data not downloadable?")

    lv0 = stats_levels(stats0, codes)
    lvR = stats_levels(statsR, codes)

    print(f"  generating from the {t0} snapshot")
    portfolio = generate_portfolio(problem_path, horizon, per_stratum)
    stamp_indicators([s for _, s in portfolio])
    pddl_by_code = {c: GdeltGrounder.pddl_name(c) for c in codes}
    code_by_pddl = {v: k for k, v in pddl_by_code.items()}
    futures = [{"stratum": s.stratum, "headline": s.headline,
                "indicator": s.indicator,
                "levels": state_levels(task, s.states[-1], pddl_by_code)}
               for task, s in portfolio]

    # --- score -----------------------------------------------------------
    stratum_R = realized_stratum(lv0, lvR)
    persistence = distance(lv0, lvR)
    print(f"  scanning the {delta}-day realized interval for indicator events")
    realized_roots = GdeltGrounder(countries, days=delta, as_of=t1).observed_roots()
    for f in futures:
        f["distance"] = distance(f["levels"], lvR)
        f["indicator_fired"], f["indicator_first"] = \
            indicator_fired(f["indicator"], realized_roots, code_by_pddl)
    nearest = min(futures, key=lambda f: f["distance"])
    skill = persistence - nearest["distance"]
    covered, missed = covered_moves(lv0, lvR, [f["levels"] for f in futures])

    # --- report ----------------------------------------------------------
    dyad = lambda d: f"{d[0]}–{d[1]}"
    moves = [f"{dyad(d)} {LEVEL_NAMES[lv0[d]]}→{LEVEL_NAMES[lvR[d]]}"
             f"{'' if d in covered else '  (MISSED)'}"
             for d in sorted(covered + missed)]

    def ind_label(i):
        if not i:
            return "—"
        sep = "–" if i["mutual"] else "→"
        actors = sep.join(code_by_pddl.get(a, a) for a in i["actors"])
        return f"{i['cameo_root']} {actors} @{i['step']}"

    def fired_label(f):
        if f["indicator_fired"] is None:
            return "n/a"
        if not f["indicator_fired"]:
            return "quiet"
        d = str(f["indicator_first"])
        return f"fired {d[:4]}-{d[4:6]}-{d[6:]}"

    scorable = [f for f in futures if f["indicator_fired"] is not None]
    fired_n = sum(1 for f in scorable if f["indicator_fired"])
    lines = [
        f"# Backtest {tag}",
        "",
        f"*{' '.join(codes)}; grounded {t0}, realized {t1} "
        f"({days}-day windows); {len(futures)} futures, horizon {horizon}.*",
        "",
        f"- **Realized stratum**: {stratum_R} — "
        f"{sum(1 for f in futures if f['stratum'] == stratum_R)} future(s) "
        "generated in it",
        f"- **Realized moves**: {'; '.join(moves) if moves else 'none — the world froze'}",
        f"- **Move coverage**: {len(covered)}/{len(covered) + len(missed)}"
        if covered or missed else "- **Move coverage**: n/a (no moves)",
        f"- **Persistence distance** (world-froze baseline): {persistence}",
        f"- **Nearest future**: “{nearest['headline']}” "
        f"[{nearest['stratum']}] at distance {nearest['distance']}",
        f"- **Skill vs persistence**: {skill:+d}",
        f"- **Nearest future's indicator**: {ind_label(nearest['indicator'])} "
        f"— {fired_label(nearest)}",
        f"- **Indicators fired**: {fired_n}/{len(scorable)} scorable"
        + (f" ({len(futures) - len(scorable)} n/a)"
           if len(scorable) < len(futures) else ""),
        "",
        "| # | stratum | future | distance | indicator | fired |",
        "|---|---------|--------|----------|-----------|-------|",
    ]
    lines += [f"| {i + 1} | {f['stratum']} | {f['headline']} | {f['distance']} "
              f"| {ind_label(f['indicator'])} | {fired_label(f)} |"
              for i, f in enumerate(sorted(futures, key=lambda f: f["distance"]))]

    (out_dir / f"{tag}.md").write_text("\n".join(lines) + "\n")
    record = {
        "countries": codes, "grounded": str(t0), "realized": str(t1),
        "delta_days": delta, "lookback_days": days, "horizon": horizon,
        "realized_stratum": stratum_R, "persistence": persistence,
        "nearest": {k: nearest[k] for k in ("stratum", "headline", "distance",
                                            "indicator", "indicator_fired",
                                            "indicator_first")},
        "skill": skill,
        "indicators_fired": [fired_n, len(scorable)],
        "moves": {f"{d[0]}-{d[1]}": [lv0[d], lvR[d]] for d in covered + missed},
        "covered": [f"{d[0]}-{d[1]}" for d in covered],
        "missed": [f"{d[0]}-{d[1]}" for d in missed],
        "futures": [{**f, "levels": {f"{d[0]}-{d[1]}": v
                                     for d, v in f["levels"].items()}}
                    for f in futures],
        "realized_flags": statsR.get("traits"),
    }
    (out_dir / f"{tag}.json").write_text(json.dumps(record, indent=2))
    print(f"  {tag}: realized={stratum_R}, nearest d={nearest['distance']} "
          f"“{nearest['headline']}”, persistence={persistence}, skill={skill:+d}"
          f" -> {out_dir / f'{tag}.md'}")
    return record


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--countries", nargs="+", required=True,
                    help="CAMEO/ISO-3 codes or full names")
    ap.add_argument("--as-of", required=True, metavar="YYYY-MM-DD",
                    help="grounding date T of the first window (historical)")
    ap.add_argument("--delta", type=int, default=30,
                    help="days between grounding and the realized snapshot")
    ap.add_argument("--windows", type=int, default=1,
                    help="number of consecutive windows to sweep")
    ap.add_argument("--stride", type=int, default=None,
                    help="days between window starts (default: --delta)")
    ap.add_argument("--days", type=int, default=7,
                    help="GDELT lookback per grounding")
    ap.add_argument("--horizon", type=int, default=10)
    ap.add_argument("--per-stratum", type=int, default=2)
    ap.add_argument("--out-dir", type=Path,
                    default=Path(__file__).resolve().parent.parent / "backtests")
    args = ap.parse_args()

    init_fbi()
    args.out_dir.mkdir(exist_ok=True)
    t0 = date.fromisoformat(args.as_of)
    stride = args.stride or args.delta

    records = [run_window(args.countries, t0 + timedelta(days=i * stride),
                          args.delta, args.days, args.horizon,
                          args.per_stratum, args.out_dir)
               for i in range(args.windows)]

    if len(records) > 1:
        skills = [r["skill"] for r in records]
        hits = sum(1 for r in records
                   if any(f["stratum"] == r["realized_stratum"]
                          for f in r["futures"]))
        ind_hits = sum(1 for r in records if r["nearest"].get("indicator_fired"))
        print(f"\nsweep: {len(records)} windows, mean skill "
              f"{sum(skills) / len(skills):+.1f}, realized stratum populated "
              f"in {hits}/{len(records)}, nearest future's indicator fired "
              f"in {ind_hits}/{len(records)}")


if __name__ == "__main__":
    main()
