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
  tier calibration   NEW vs the SMT harness: every future carries its
                     plausibility tier (likely / possible / tail risk from
                     the banded enumeration), so each window also reports
                     WHICH tier the realized world was nearest to. Reality
                     repeatedly landing nearest to tail-risk futures means
                     the penalty weights (realism.lp / plausibility.lp)
                     are over-charging what actually happens; reality
                     never leaving the likely tier means the bands are too
                     forgiving to discriminate. This is the feedback loop
                     the hand-set weights were waiting for.
  indicator timing   the tempo layer (tempo.py) stamps every indicator
                     with a predicted day window; each FIRED indicator
                     yields a (predicted, realized) day pair, scored here:
                     inside/early/late vs the window, plus signed error.
                     A quiet indicator whose window closed inside the
                     realized interval is a timing miss of its own kind
                     (predicted to have fired by now); one whose window is
                     still open at interval end is unresolved, not wrong.
                     Caveat: common event classes (standing-war sanctions)
                     fire on day one of any window — only rare indicator
                     classes carry real timing signal, so read the mean
                     error across windows, not any single row.

Scored set: the security ladder only. Curated statics (partners table,
alliances) don't move at these horizons; talks/discontent/mobilized are
recorded in the .json for later but not scored. The horizon has no
timescale, so --delta is a modelling probe: sweep 14/30/60 to see which
horizon the portfolio's dynamics correspond to.

Usage (one window; add --windows/--stride for a sweep):
  python backtest.py --countries USA CHN RUS UKR POL BLR \
      --as-of 2026-07-01 --delta 14

Writes backtests/<T>+<delta>d.md (+ .json sidecar) per window, plus the
grounded problem file for reproducibility. GDELT dailies download into
the shared cache on first use; a window needs ~(--days + 1) files per end,
plus the full --delta interval for the indicator scan (a sweep's windows
overlap, so the cache amortizes it).

Ported from fbi-approach/src/backtest.py: the metric layer is verbatim
(planner-agnostic); portfolio generation runs on ASPDiversePlanner's
tiered enumeration instead of the FBI forbid loop, which is what makes
the tier-calibration column possible at all.
"""

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None

sys.path.insert(0, str(Path(__file__).resolve().parent))

from asp_diverse import ASPDiversePlanner
from gdelt_grounding import GdeltGrounder
from generate import DELTA_STRATA, gdelt_heat_facts
from narrate import Narrator
from scenario import Scenario, stamp_indicators

HERE = Path(__file__).resolve().parent
DOMAIN = HERE / "cameo-v8" / "domain.pddl"   # the live model; problem
                                             # files still live in cameo-v7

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
    strata.lp delta scheme (new war beats any rise; a rise beats a
    resolution; neither is frozen)."""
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


def indicator_timing(indicator, fired, first_yyyymmdd, t0, delta,
                     standing=False):
    """The tempo verdict for one scored indicator: a dict with
    'realized_day' (days after t0; None when quiet), and 'verdict' in
    {'in_window', 'early', 'late', 'window_closed_unfired', 'open',
    'standing_class'} plus 'error' (realized - predicted typical day,
    timed cases only). `standing` marks an indicator whose event class
    was ALREADY firing in the lookback window before t0 — it recurs on
    its own schedule, so its firing date carries no timing signal and it
    is excluded from the error statistics. Returns None when the
    indicator is unscorable or carries no tempo stamp (older records)."""
    if not indicator or fired is None or 'expected_day' not in indicator:
        return None
    lo, typ, hi = (indicator['expected_lo'], indicator['expected_day'],
                   indicator['expected_hi'])
    if standing:
        return {'realized_day': None, 'verdict': 'standing_class',
                'error': None}
    if not fired:
        # quiet: a closed window is a miss, an open one is unresolved
        verdict = 'window_closed_unfired' if hi <= delta else 'open'
        return {'realized_day': None, 'verdict': verdict, 'error': None}
    d = str(first_yyyymmdd)
    realized = (date(int(d[:4]), int(d[4:6]), int(d[6:8])) - t0).days
    verdict = ('early' if realized < lo else
               'late' if realized > hi else 'in_window')
    return {'realized_day': realized, 'verdict': verdict,
            'error': realized - typ}


def indicator_keys(indicator, code_by_pddl):
    """The observed_roots() lookup keys for one indicator's event class
    (empty when unscorable) — shared by the fired scan and the
    standing-class check."""
    if not indicator:
        return []
    root = indicator["cameo_root"]
    actors = [code_by_pddl.get(a, a) for a in indicator["actors"]]
    if len(actors) == 1:
        return [(actors[0], actors[0], root)]
    if len(actors) == 2:
        a, b = actors
        return [(a, b, root)] + ([(b, a, root)] if indicator["mutual"] else [])
    return []


def indicator_fired(indicator, roots, code_by_pddl):
    """(fired, first event date) for one future's leading indicator
    against a realized interval's observed event classes (the grounder's
    observed_roots() dict). fired is None when the indicator is
    unscorable: no indicator at all, or a 3+-actor signature (a mediation
    trio has no single dyadic query). Mutual indicators match either
    direction; domestic ones use the grounder's self-target keying."""
    keys = indicator_keys(indicator, code_by_pddl)
    if not keys:
        return None, None
    hits = [roots[k] for k in keys if k in roots]
    if not hits:
        return False, None
    return True, min(h[1] for h in hits)


# --- portfolio plumbing -------------------------------------------------------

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
    """One tiered enumeration per delta stratum (what generate.py
    --portfolio runs), tiers and costs riding along on each scenario for
    the calibration report. Returns (portfolio, per-stratum stats)."""
    task = PDDLReader().parse_problem(str(DOMAIN), str(problem_path))
    heat = gdelt_heat_facts(str(problem_path))
    narrator = Narrator(task)
    portfolio, strata_stats = [], {}
    for stratum in DELTA_STRATA:
        planner = ASPDiversePlanner(task, horizon=horizon, stratum=stratum,
                                    extra_facts=heat)
        futures, stats = planner.priced_plans(per_stratum)
        strata_stats[stratum] = {
            "classes": stats["classes"], "cost_min": stats["cost_min"],
            "tier_sizes": stats["tier_sizes"],
            "truncated": stats["truncated"]}
        sizes = stats["tier_sizes"]
        print(f"    {stratum}: {len(futures)} future(s) of {stats['classes']}"
              f" classes (likely {sizes.get('likely', 0)} / possible"
              f" {sizes.get('possible', 0)} / tail risk"
              f" {sizes.get('tail risk', 0)})")
        for plan, _sig, cost, tier in futures:
            scenario = Scenario(task, plan, stratum, narrator)
            scenario.tier = tier
            scenario.cost = cost[0] if cost else 0
            portfolio.append((task, scenario))
    return portfolio, strata_stats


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
    portfolio, strata_stats = generate_portfolio(problem_path, horizon,
                                                 per_stratum)
    stamp_indicators([s for _, s in portfolio])
    pddl_by_code = {c: GdeltGrounder.pddl_name(c) for c in codes}
    code_by_pddl = {v: k for k, v in pddl_by_code.items()}
    futures = [{"stratum": s.stratum, "tier": s.tier, "cost": s.cost,
                "headline": s.headline, "indicator": s.indicator,
                "span": s.tempo[-1] if s.tempo else None,
                "levels": state_levels(task, s.states[-1], pddl_by_code)}
               for task, s in portfolio]

    # --- score -----------------------------------------------------------
    stratum_R = realized_stratum(lv0, lvR)
    persistence = distance(lv0, lvR)
    print(f"  scanning the {delta}-day realized interval for indicator events")
    realized_roots = GdeltGrounder(countries, days=delta, as_of=t1).observed_roots()
    baseline_roots = start.observed_roots()   # standing behaviour before t0
    for f in futures:
        f["distance"] = distance(f["levels"], lvR)
        f["indicator_fired"], f["indicator_first"] = \
            indicator_fired(f["indicator"], realized_roots, code_by_pddl)
        standing = any(k in baseline_roots
                       for k in indicator_keys(f["indicator"], code_by_pddl))
        f["timing"] = indicator_timing(f["indicator"], f["indicator_fired"],
                                       f["indicator_first"], t0, delta,
                                       standing=standing)
    nearest = min(futures, key=lambda f: f["distance"])
    skill = persistence - nearest["distance"]
    covered, missed = covered_moves(lv0, lvR, [f["levels"] for f in futures])

    # tier calibration: how close did each tier get to the realized world?
    tier_nearest = {}
    for f in futures:
        t = f["tier"]
        if t not in tier_nearest or f["distance"] < tier_nearest[t]:
            tier_nearest[t] = f["distance"]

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
        t, i = f["timing"], f["indicator"]
        if not f["indicator_fired"]:
            return ("quiet (window ≈d{expected_lo}–{expected_hi} closed)"
                    .format(**i) if t and t["verdict"] == "window_closed_unfired"
                    else "quiet")
        d = str(f["indicator_first"])
        label = f"fired {d[:4]}-{d[4:6]}-{d[6:]}"
        if t and t["verdict"] == "standing_class":
            label += " (standing class — no timing signal)"
        elif t:
            label += (f" (d{t['realized_day']} vs ≈d{i['expected_day']}"
                      f" [{i['expected_lo']}–{i['expected_hi']}]:"
                      f" {t['verdict'].replace('_', ' ')})")
        return label

    scorable = [f for f in futures if f["indicator_fired"] is not None]
    fired_n = sum(1 for f in scorable if f["indicator_fired"])
    in_realized = [f for f in futures if f["stratum"] == stratum_R]
    tier_line = ", ".join(f"{t} d={tier_nearest[t]}"
                          for t in ("likely", "possible", "tail risk")
                          if t in tier_nearest)

    # tempo scoring: fired indicators vs their predicted windows
    timed = [f["timing"] for f in futures if f["timing"]]
    fired_t = [t for t in timed if t["realized_day"] is not None]
    verdicts = {v: sum(1 for t in fired_t if t["verdict"] == v)
                for v in ("in_window", "early", "late")}
    closed_quiet = sum(1 for t in timed
                       if t["verdict"] == "window_closed_unfired")
    standing_n = sum(1 for t in timed if t["verdict"] == "standing_class")
    errors = [t["error"] for t in fired_t]
    mean_error = round(sum(errors) / len(errors), 1) if errors else None
    timing_summary = {"fired_scored": len(fired_t), **verdicts,
                      "window_closed_unfired": closed_quiet,
                      "standing_excluded": standing_n,
                      "mean_error_days": mean_error}
    if fired_t or closed_quiet or standing_n:
        timing_line = (f"{verdicts['in_window']}/{len(fired_t)} fired in "
                       f"window, {verdicts['early']} early, "
                       f"{verdicts['late']} late"
                       + (f"; mean signed error {mean_error:+.1f}d "
                          "(− = events came earlier than modeled)"
                          if mean_error is not None else "")
                       + (f"; {closed_quiet} predicted window(s) closed "
                          "unfired" if closed_quiet else "")
                       + (f"; {standing_n} standing class(es) excluded "
                          "(already firing before the window — no timing "
                          "signal)" if standing_n else ""))
    else:
        timing_line = "n/a (no tempo-scorable indicators this window)"
    nspan = nearest["span"]
    lines = [
        f"# Backtest {tag}",
        "",
        f"*{' '.join(codes)}; grounded {t0}, realized {t1} "
        f"({days}-day windows); {len(futures)} futures, horizon {horizon}.*",
        "",
        f"- **Realized stratum**: {stratum_R} — {len(in_realized)} future(s) "
        "generated in it"
        + (f" (tiers: {', '.join(sorted(f['tier'] for f in in_realized))})"
           if in_realized else ""),
        f"- **Realized moves**: {'; '.join(moves) if moves else 'none — the world froze'}",
        f"- **Move coverage**: {len(covered)}/{len(covered) + len(missed)}"
        if covered or missed else "- **Move coverage**: n/a (no moves)",
        f"- **Persistence distance** (world-froze baseline): {persistence}",
        f"- **Nearest future**: “{nearest['headline']}” "
        f"[{nearest['stratum']} · {nearest['tier']}] at distance {nearest['distance']}",
        f"- **Skill vs persistence**: {skill:+d}",
        f"- **Tier calibration** (nearest per tier): {tier_line}",
        f"- **Nearest future's indicator**: {ind_label(nearest['indicator'])} "
        f"— {fired_label(nearest)}",
        f"- **Nearest future's full span** (tempo priors): "
        + (f"≈ day {nspan['day']} (range {nspan['lo']}–{nspan['hi']}) — "
           f"scored {delta}d into it" if nspan else "n/a"),
        f"- **Indicators fired**: {fired_n}/{len(scorable)} scorable"
        + (f" ({len(futures) - len(scorable)} n/a)"
           if len(scorable) < len(futures) else ""),
        f"- **Indicator timing** (tempo priors): {timing_line}",
        f"- **Class space**: " + "; ".join(
            f"{s} {st['classes']} classes"
            f" (L {st['tier_sizes'].get('likely', 0)}"
            f" / P {st['tier_sizes'].get('possible', 0)}"
            f" / T {st['tier_sizes'].get('tail risk', 0)})"
            + (" [bands truncated — counts are lower bounds]"
               if st["truncated"] else "")
            for s, st in strata_stats.items()),
        "",
        "| # | stratum | tier | cost | future | distance | indicator | fired |",
        "|---|---------|------|------|--------|----------|-----------|-------|",
    ]
    lines += [f"| {i + 1} | {f['stratum']} | {f['tier']} | {f['cost']} "
              f"| {f['headline']} | {f['distance']} "
              f"| {ind_label(f['indicator'])} | {fired_label(f)} |"
              for i, f in enumerate(sorted(futures, key=lambda f: f["distance"]))]

    (out_dir / f"{tag}.md").write_text("\n".join(lines) + "\n")
    record = {
        "countries": codes, "grounded": str(t0), "realized": str(t1),
        "delta_days": delta, "lookback_days": days, "horizon": horizon,
        "realized_stratum": stratum_R, "persistence": persistence,
        "nearest": {k: nearest[k] for k in ("stratum", "tier", "cost",
                                            "headline", "distance",
                                            "indicator", "indicator_fired",
                                            "indicator_first", "span",
                                            "timing")},
        "skill": skill,
        "tier_nearest": tier_nearest,
        "timing_summary": timing_summary,
        "strata_stats": strata_stats,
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
          f"[{nearest['tier']}] “{nearest['headline']}”, "
          f"persistence={persistence}, skill={skill:+d}"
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
                    default=HERE.parent / "backtests")
    args = ap.parse_args()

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
        tiers = [r["nearest"]["tier"] for r in records]
        tier_counts = {t: tiers.count(t)
                       for t in ("likely", "possible", "tail risk")
                       if t in tiers}
        ts = [r["timing_summary"] for r in records]
        fired_scored = sum(t["fired_scored"] for t in ts)
        in_window = sum(t["in_window"] for t in ts)
        errs = [t["mean_error_days"] for t in ts
                if t["mean_error_days"] is not None]
        timing_bit = (f", indicator timing {in_window}/{fired_scored} in "
                      f"window (mean error {sum(errs) / len(errs):+.1f}d)"
                      if fired_scored else "")
        print(f"\nsweep: {len(records)} windows, mean skill "
              f"{sum(skills) / len(skills):+.1f}, realized stratum populated "
              f"in {hits}/{len(records)}, nearest future's indicator fired "
              f"in {ind_hits}/{len(records)}, nearest-future tiers: "
              f"{tier_counts}{timing_bit}")


if __name__ == "__main__":
    main()
