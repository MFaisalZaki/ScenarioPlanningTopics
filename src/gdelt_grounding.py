"""Ground a cameo-toy problem in real GDELT event data.

Downloads the GDELT 1.0 daily event exports for a lookback window, aggregates
the dyadic events between the chosen countries, maps each pair onto the
domain's escalation ladder, and writes a problem PDDL whose :init is the
world as currently reported — so the FBI planner generates diverse futures
from today's actual state.

Usage:
  python gdelt_grounding.py --countries USA CHN RUS UKR --days 7 \
      --out cameo-v3/problem-real.pddl

Status thresholds were calibrated on the week of 2026-06-23..07-06
(mean Goldstein / QuadClass-4 share, symmetric per pair):
  RUS-UKR -3.75/.42 and ISR-PSE -2.14/.35 -> in-conflict
  IND-PAK -1.34/.25                       -> hostile
  CHN-TWN +0.14 (q3 .22), RUS-USA +0.04   -> tense
  CAN-USA +1.87/.08                       -> cooperative
  CHN-USA +1.22/.10                       -> neutral
Relations are written symmetrically (both directions get the same status),
matching the behaviour space's symmetric-dyad assumption.
"""

import argparse
import csv
import io
import json
import sys
import urllib.request
import zipfile
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

GDELT_URL = "http://data.gdeltproject.org/events/{day}.export.CSV.zip"
CACHE_DIR = Path(__file__).resolve().parent / "gdelt-cache"

# GDELT 1.0 daily export, 0-based column indices
COL_SQLDATE, COL_A1_COUNTRY, COL_A2_COUNTRY = 1, 7, 17
COL_ROOT, COL_QUAD, COL_GOLDSTEIN = 28, 29, 30

MIN_DYAD_EVENTS = 25     # thinner dyads default to neutral
PROTEST_THRESHOLD = 50   # weekly root-14 events marking domestic discontent


def classify(mean_gold, q3_share, q4_share):
    if q4_share >= 0.30 and mean_gold <= -1.5:
        return "in-conflict"
    if mean_gold <= -0.5 or q4_share >= 0.20:
        return "hostile"
    if mean_gold <= 0.75 or q3_share >= 0.18:
        return "tense"
    if mean_gold >= 1.75 and q4_share < 0.10:
        return "cooperative"
    return "neutral"


def fetch_day(day):
    """Return the day's raw CSV bytes, downloading into the cache on miss.
    Returns None when GDELT has no file for that day (yet)."""
    CACHE_DIR.mkdir(exist_ok=True)
    cached = CACHE_DIR / f"{day}.export.CSV.zip"
    if not cached.exists():
        url = GDELT_URL.format(day=day)
        try:
            with urllib.request.urlopen(url, timeout=90) as resp:
                cached.write_bytes(resp.read())
        except Exception as e:
            print(f"  {day}: unavailable ({e})", file=sys.stderr)
            return None
    with zipfile.ZipFile(cached) as zf:
        return zf.read(zf.namelist()[0])


def aggregate(countries, days):
    """Per symmetric pair: event count, mean Goldstein, quad-3/4 shares.
    Per country: within-country protest (root 14) event count."""
    wanted = set(countries)
    today = date.today()
    publish_days = [(today - timedelta(days=i)).strftime("%Y%m%d")
                    for i in range(1, days + 1)]
    # daily files also carry re-mentions of older events; keep the window tight
    min_event_date = int((today - timedelta(days=2 * days)).strftime("%Y%m%d"))

    dyads = defaultdict(lambda: [0, 0.0, 0, 0])   # n, gold sum, q3, q4
    protests = defaultdict(int)

    for day in publish_days:
        raw = fetch_day(day)
        if raw is None:
            continue
        reader = csv.reader(io.TextIOWrapper(io.BytesIO(raw), encoding="latin-1"),
                            delimiter="\t")
        for row in reader:
            try:
                if int(row[COL_SQLDATE]) < min_event_date:
                    continue
                a, b = row[COL_A1_COUNTRY], row[COL_A2_COUNTRY]
                if a in wanted and row[COL_ROOT] == "14" and b in (a, ""):
                    protests[a] += 1
                if a not in wanted or b not in wanted or a == b:
                    continue
                stats = dyads[tuple(sorted((a, b)))]
                stats[0] += 1
                stats[1] += float(row[COL_GOLDSTEIN])
                quad = row[COL_QUAD]
                if quad == "3":
                    stats[2] += 1
                elif quad == "4":
                    stats[3] += 1
            except (IndexError, ValueError):
                continue
    return dyads, protests


def build_problem(countries, days, name="cameo-real"):
    dyads, protests = aggregate(countries, days)

    statuses, stats_out = {}, {}
    for i, a in enumerate(countries):
        for b in countries[i + 1:]:
            n, gold_sum, q3, q4 = dyads.get(tuple(sorted((a, b))), [0, 0.0, 0, 0])
            if n < MIN_DYAD_EVENTS:
                status = "neutral"
                stats_out[f"{a}-{b}"] = {"events": n, "status": status,
                                         "note": "below MIN_DYAD_EVENTS"}
            else:
                mean_gold = gold_sum / n
                status = classify(mean_gold, q3 / n, q4 / n)
                stats_out[f"{a}-{b}"] = {
                    "events": n, "mean_goldstein": round(mean_gold, 2),
                    "q3_share": round(q3 / n, 2), "q4_share": round(q4 / n, 2),
                    "status": status}
            statuses[(a, b)] = status

    unrest = sorted(c for c in countries
                    if protests.get(c, 0) * (7 / days) >= PROTEST_THRESHOLD)
    for c in countries:
        stats_out.setdefault("protests", {})[c] = protests.get(c, 0)

    objs = {c: c.lower() for c in countries}
    lines = [f";; generated by gdelt_grounding.py — window: last {days} days,",
             f";; countries: {' '.join(countries)}; see the .json sidecar for",
             ";; the per-dyad statistics behind each status.",
             "",
             f"(define (problem {name})",
             "  (:domain cameo-toy)",
             "  (:objects",
             f"    {' '.join(objs[c] for c in countries)} - country"]
    if unrest:
        lines.append(f"    {' '.join(objs[c] + '-pop' for c in unrest)} - group")
    lines += ["  )", "", "  (:init"]
    for (a, b), status in statuses.items():
        lines.append(f"    ({status} {objs[a]} {objs[b]}) "
                     f"({status} {objs[b]} {objs[a]})")
    for c in unrest:
        lines.append(f"    (population-of {objs[c]}-pop {objs[c]}) "
                     f"(discontent {objs[c]}-pop {objs[c]})")
    lines += ["  )", "", "  (:goal (and ))", ")", ""]
    return "\n".join(lines), stats_out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--countries", nargs="+", required=True,
                    help="CAMEO/ISO-3 country codes, e.g. USA CHN RUS UKR")
    ap.add_argument("--days", type=int, default=7, help="lookback window")
    ap.add_argument("--out", type=Path, required=True, help="problem PDDL path")
    args = ap.parse_args()

    countries = [c.upper() for c in args.countries]
    pddl, stats = build_problem(countries, args.days)

    args.out.write_text(pddl)
    sidecar = args.out.with_suffix(".json")
    sidecar.write_text(json.dumps(stats, indent=2))

    print(f"wrote {args.out} (stats: {sidecar})")
    for dyad, s in stats.items():
        if dyad != "protests":
            print(f"  {dyad}: {s['status']}  {s}")
    print(f"  protests: {stats.get('protests')}")


if __name__ == "__main__":
    main()
