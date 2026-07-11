"""Ground a cameo-toy (v7) problem in real GDELT event data.

Downloads the GDELT 1.0 daily event exports for a lookback window, aggregates
the dyadic events between the chosen countries, maps each pair onto the
domain's escalation ladder, and writes a problem PDDL whose :init is the
world as currently reported — so the FBI planner generates diverse futures
from today's actual state.

Usage:
  python gdelt_grounding.py --countries USA CHN RUS UKR POL BLR --days 7 \
      --out cameo-v7/problem-real.pddl

or from code, stdlib-only (no imports from the rest of the pipeline):

  GdeltGrounder(countries, days=7, as_of="2026-07-09").ground(out_path)

Status thresholds were calibrated on the week of 2026-06-23..07-06
(mean Goldstein / QuadClass-4 share, symmetric per pair):
  RUS-UKR -3.75/.42 and ISR-PSE -2.14/.35 -> in-conflict
  IND-PAK -1.34/.25                       -> hostile
  CHN-TWN +0.14 (q3 .22), RUS-USA +0.04   -> tense
  CAN-USA +1.87/.08                       -> cooperative
  CHN-USA +1.22/.10                       -> neutral
Relations are written symmetrically (both directions get the same status),
matching the behaviour space's symmetric-dyad assumption. Under v6's
two-track relations a 'cooperative' verdict folds to neutral on the
security ladder and joins the (partners ...) tie instead.

On top of the data-derived relations, the grounding emits the cameo-v7
conventions from curated tables on the class (modelling knobs, not
measurements — edit them in place or override them in a subclass):
  major-power / adjacent / allied / revisionist   static traits
  (= (economy c) n)      max(2, round((log2(GDP$B) + 2*log2(milex$B)) / 3.5))
                         — a war-capability ladder: 2:1 milex:GDP log
                         blend (milex carries deterrence and endurance,
                         GDP keeps economic depth in view), floored at 2
                         so small states stay actors; tuned against
                         tests/test_calibration.py
  (sanctions s t)        standing sanctions regimes, from the curated
                         SANCTIONS table (directed)
  (partners a b)         standing trade ties (symmetric, the v6 economic
                         track): the curated TRADE_PARTNERS table plus
                         every dyad whose event signal reaches the
                         'cooperative' verdict
  (dependent a b)        dependence asymmetry (directed, the v7 refinement
                         of the track): "a needs b more", from the curated
                         DEPENDENT table — prices who gets hurt worse when
                         the tie is severed
  (talks s t)            open channels on tense-or-worse dyads where the
                         consult share (CAMEO root 04) clears TALKS_SHARE —
                         calibrated on 2026-07-03..09: live-channel dyads
                         (RUS-USA .32, CHN-USA .34) sit well above
                         channel-less ones (RUS-UKR .13, IND-PAK .10)
  one population group per country; (discontent ...) where protest events
                         (root 14) are at least PROTEST_SHARE of the
                         country's total event volume (median-volume bias
                         fix: absolute counts only ever flagged the USA)
                         and at least PROTEST_MIN events in the window
  (mobilized c)          for countries currently party to an in-conflict
                         dyad: whoever is at war is on a war footing

Country objects in the emitted problem are named by full country name
(USA -> united-states, see COUNTRY_NAMES), so timelines and briefs read
naturally; the .json sidecar and the GDELT plumbing keep the codes.
narrate.Narrator.pretty() renders these names for prose ("united-states"
-> "the United States"). --countries accepts either form.
"""

import argparse
import csv
import io
import json
import math
import sys
import urllib.request
import zipfile
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

# GDELT 1.0 daily export, 0-based column indices
COL_SQLDATE, COL_A1_COUNTRY, COL_A2_COUNTRY = 1, 7, 17
COL_ROOT, COL_QUAD, COL_GOLDSTEIN = 28, 29, 30


class GdeltGrounder:
    """One grounding request: countries and a lookback window in, problem
    PDDL and a statistics sidecar out. The thresholds and curated trait
    tables are class attributes, so a variant analysis (say, a Taiwan-strait
    grounding that treats CHN as revisionist) is a subclass overriding a
    table, not a copy of the module."""

    GDELT_URL = "http://data.gdeltproject.org/events/{day}.export.CSV.zip"
    CACHE_DIR = Path(__file__).resolve().parent / "gdelt-cache"

    MIN_DYAD_EVENTS = 25     # thinner dyads default to neutral
    PROTEST_SHARE = 0.008    # root-14 share of a country's events => discontent
    PROTEST_MIN = 10         # ...but never off fewer than this many protests
    TALKS_SHARE = 0.20       # root-04 share marking open channels on tense+ dyads

    # ISO-3/CAMEO code -> full name, kebab-cased for PDDL object names;
    # covers every code in the tables below, unlisted codes fall back to
    # the lowercase code
    COUNTRY_NAMES = {
        "USA": "united-states", "CHN": "china", "RUS": "russia",
        "GBR": "united-kingdom", "FRA": "france", "DEU": "germany",
        "JPN": "japan", "IND": "india", "CAN": "canada",
        "KOR": "south-korea", "PRK": "north-korea", "TUR": "turkey",
        "POL": "poland", "TWN": "taiwan", "ISR": "israel", "IRN": "iran",
        "PAK": "pakistan", "EGY": "egypt", "UKR": "ukraine", "BLR": "belarus",
        "FIN": "finland", "GEO": "georgia", "KAZ": "kazakhstan",
        "EST": "estonia", "LVA": "latvia", "LTU": "lithuania", "NOR": "norway",
        "ROU": "romania", "HUN": "hungary", "SVK": "slovakia", "MDA": "moldova",
        "CZE": "czechia", "MNG": "mongolia", "VNM": "vietnam", "MMR": "myanmar",
        "NPL": "nepal", "BGD": "bangladesh", "AFG": "afghanistan",
        "IRQ": "iraq", "AZE": "azerbaijan", "JOR": "jordan", "LBN": "lebanon",
        "SYR": "syria", "MEX": "mexico", "PHL": "philippines",
        "AUS": "australia",
    }

    # --- cameo-v7 trait tables (curated modelling knobs, CAMEO/ISO-3 codes) ---

    # long-range strike reach (P5-style power projection)
    MAJOR_POWERS = {"USA", "CHN", "RUS", "GBR", "FRA"}

    # willing to initiate disputes from neutral; deliberately editorial —
    # CHN is arguable (add it for Taiwan-strait analyses)
    REVISIONIST = {"RUS", "PRK", "IRN"}

    # land borders (plus militarily-equivalent straits), pairs unordered;
    # covers the usual scenario actors — extend as needed
    ADJACENT = {frozenset(p) for p in [
        ("RUS", "UKR"), ("RUS", "BLR"), ("RUS", "CHN"), ("RUS", "POL"),
        ("RUS", "FIN"), ("RUS", "GEO"), ("RUS", "KAZ"), ("RUS", "PRK"),
        ("RUS", "EST"), ("RUS", "LVA"), ("RUS", "LTU"), ("RUS", "NOR"),
        ("UKR", "BLR"), ("UKR", "POL"), ("UKR", "ROU"), ("UKR", "HUN"),
        ("UKR", "SVK"), ("UKR", "MDA"),
        ("BLR", "POL"), ("BLR", "LTU"), ("BLR", "LVA"),
        ("POL", "DEU"), ("POL", "CZE"), ("POL", "SVK"), ("POL", "LTU"),
        ("CHN", "IND"), ("CHN", "PAK"), ("CHN", "PRK"), ("CHN", "MNG"),
        ("CHN", "KAZ"), ("CHN", "VNM"), ("CHN", "MMR"), ("CHN", "TWN"),
        ("IND", "PAK"), ("IND", "NPL"), ("IND", "BGD"), ("IND", "MMR"),
        ("PAK", "AFG"), ("PAK", "IRN"),
        ("PRK", "KOR"),
        ("IRN", "IRQ"), ("IRN", "TUR"), ("IRN", "AFG"), ("IRN", "AZE"),
        ("ISR", "EGY"), ("ISR", "JOR"), ("ISR", "LBN"), ("ISR", "SYR"),
        ("USA", "CAN"), ("USA", "MEX"),
    ]}

    # mutual-defence-grade alignments (NATO abbreviated to common members)
    ALLIED = {frozenset(p) for p in [
        ("USA", "POL"), ("USA", "GBR"), ("USA", "FRA"), ("USA", "DEU"),
        ("USA", "CAN"), ("USA", "TUR"), ("USA", "JPN"), ("USA", "KOR"),
        ("USA", "PHL"), ("USA", "AUS"),
        ("GBR", "FRA"), ("GBR", "POL"), ("FRA", "DEU"), ("DEU", "POL"),
        ("RUS", "BLR"), ("RUS", "PRK"),
        ("CHN", "PRK"), ("CHN", "PAK"),
    ]}

    # standing trade partnerships (v6 economic track): top-tier bilateral
    # goods trade (~$100B+/yr scale) or dominant-partner ties among the
    # usual scenario actors — what the event stream cannot see. Dyads
    # whose event signal reaches the 'cooperative' verdict join this set
    # at emission, so data-visible friendships (CHN-RUS, CAN-USA) stay
    # data-derived.
    TRADE_PARTNERS = {frozenset(p) for p in [
        ("USA", "CHN"), ("USA", "CAN"), ("USA", "MEX"), ("USA", "JPN"),
        ("USA", "KOR"), ("USA", "DEU"), ("USA", "GBR"), ("USA", "IND"),
        ("USA", "TWN"),
        ("CHN", "JPN"), ("CHN", "KOR"), ("CHN", "TWN"), ("CHN", "DEU"),
        ("CHN", "RUS"), ("CHN", "IND"), ("CHN", "VNM"), ("CHN", "AUS"),
        ("CHN", "PRK"),
        ("DEU", "FRA"), ("DEU", "POL"), ("DEU", "GBR"), ("FRA", "GBR"),
        ("RUS", "BLR"), ("RUS", "IND"),
    ]}

    # dependence asymmetry (v7 economic track), directed (dependent,
    # provider): "who needs whom more", recorded only where the asymmetry
    # is stark — dominant-partner ties, not mere trade-share differences —
    # and STRICTLY one direction per pair. Entangled peers (USA-CHN: stark
    # dependence both ways) get no entry: mutual dependence is not
    # asymmetry, so severing them stays symmetric pain. Read by the
    # sanction-dependent / sanction-supplier severing variants.
    DEPENDENT = {
        ("BLR", "RUS"), ("PRK", "CHN"), ("RUS", "CHN"),
        ("CAN", "USA"), ("MEX", "USA"),
        ("AUS", "CHN"), ("KOR", "CHN"), ("TWN", "CHN"), ("VNM", "CHN"),
        ("POL", "DEU"),
    }

    # standing sanctions regimes, directed (imposer, target); major
    # long-running programmes only — the point is that the world does not
    # start sanctions-free, not completeness
    SANCTIONS = {
        ("USA", "RUS"), ("GBR", "RUS"), ("FRA", "RUS"), ("DEU", "RUS"),
        ("POL", "RUS"), ("CAN", "RUS"), ("JPN", "RUS"), ("AUS", "RUS"),
        ("UKR", "RUS"), ("RUS", "UKR"),
        ("USA", "BLR"), ("GBR", "BLR"), ("FRA", "BLR"), ("DEU", "BLR"),
        ("POL", "BLR"), ("CAN", "BLR"),
        ("USA", "PRK"), ("JPN", "PRK"), ("KOR", "PRK"), ("AUS", "PRK"),
        ("USA", "IRN"), ("GBR", "IRN"), ("FRA", "IRN"), ("DEU", "IRN"),
        ("CAN", "IRN"),
    }

    # nominal GDP, ~2025, billions USD (rough; the log scale forgives error)
    GDP_BILLIONS = {
        "USA": 29200, "CHN": 18700, "DEU": 4700, "JPN": 4100, "IND": 4100,
        "GBR": 3600, "FRA": 3200, "CAN": 2300, "RUS": 2200, "KOR": 1800,
        "TUR": 1300, "POL": 900, "TWN": 800, "ISR": 540, "IRN": 430,
        "PAK": 370, "EGY": 350, "UKR": 190, "BLR": 75, "PRK": 30,
    }
    DEFAULT_GDP_BILLIONS = 100   # unlisted countries: minor-economy default

    # military expenditure, ~2024 (SIPRI), billions USD (rough). UKR is the
    # domestically-funded share only: foreign-funded spending is patronage,
    # which the domain models explicitly (provide-aid) — counting it here
    # would double it. PRK is an estimate (SIPRI publishes none).
    MILEX_BILLIONS = {
        "USA": 997, "CHN": 314, "RUS": 149, "DEU": 88, "IND": 86,
        "GBR": 82, "FRA": 65, "JPN": 55, "KOR": 48, "ISR": 47,
        "POL": 38, "UKR": 30, "CAN": 29, "TUR": 25, "TWN": 17,
        "PAK": 10, "IRN": 8, "EGY": 6, "PRK": 5, "BLR": 1.5,
    }
    DEFAULT_MILEX_BILLIONS = 5   # unlisted countries: minor-military default

    def __init__(self, countries, days=7, as_of=None):
        """countries: CAMEO/ISO-3 codes or full names, either form.
        as_of: ISO date (or datetime.date) anchoring the lookback window
        (default: today) — makes calibration and regeneration runs
        reproducible from the cache."""
        self.countries = [self.to_code(c) for c in countries]
        self.days = days
        self.as_of = date.fromisoformat(as_of) if isinstance(as_of, str) else as_of

    # --- naming -----------------------------------------------------------

    @classmethod
    def to_code(cls, country):
        """Accept an ISO-3/CAMEO code or a full country name (either case,
        spaces or hyphens)."""
        names = {name: code for code, name in cls.COUNTRY_NAMES.items()}
        return names.get(country.strip().lower().replace(" ", "-"),
                         country.strip().upper())

    @classmethod
    def pddl_name(cls, code):
        """The emitted PDDL object name for a country code."""
        return cls.COUNTRY_NAMES.get(code, code.lower())

    # --- data-to-domain mappings -------------------------------------------

    @classmethod
    def economy(cls, country):
        """War-capability ladder: a 2:1 milex:GDP log blend. Military
        expenditure carries the deterrence/endurance meaning of the gates;
        GDP keeps economic depth (sanctions resilience, aid capacity) in
        view. On the log ladder a point reads as 'one more costly move
        affordable', not dollars. Tuned against tests/test_calibration.py
        — retune there, not by eye."""
        gdp = cls.GDP_BILLIONS.get(country, cls.DEFAULT_GDP_BILLIONS)
        milex = cls.MILEX_BILLIONS.get(country, cls.DEFAULT_MILEX_BILLIONS)
        return max(2, round((math.log2(gdp) + 2 * math.log2(milex)) / 3.5))

    @staticmethod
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

    # --- GDELT plumbing -----------------------------------------------------

    def _fetch_day(self, day):
        """Return the day's raw CSV bytes, downloading into the cache on
        miss. Returns None when GDELT has no file for that day (yet)."""
        self.CACHE_DIR.mkdir(exist_ok=True)
        cached = self.CACHE_DIR / f"{day}.export.CSV.zip"
        if not cached.exists():
            url = self.GDELT_URL.format(day=day)
            try:
                with urllib.request.urlopen(url, timeout=90) as resp:
                    cached.write_bytes(resp.read())
            except Exception as e:
                print(f"  {day}: unavailable ({e})", file=sys.stderr)
                return None
        with zipfile.ZipFile(cached) as zf:
            return zf.read(zf.namelist()[0])

    def _aggregate(self):
        """Per symmetric pair: event count, mean Goldstein, quad-3/4 shares,
        consult (root 04) count. Per country: within-country protest (root
        14) event count and total event volume as actor (for share
        normalization)."""
        wanted = set(self.countries)
        today = self.as_of or date.today()
        publish_days = [(today - timedelta(days=i)).strftime("%Y%m%d")
                        for i in range(1, self.days + 1)]
        # daily files also carry re-mentions of older events; keep the window tight
        min_event_date = int((today - timedelta(days=2 * self.days)).strftime("%Y%m%d"))

        dyads = defaultdict(lambda: [0, 0.0, 0, 0, 0])   # n, gold sum, q3, q4, c04
        protests = defaultdict(int)
        actor_events = defaultdict(int)

        for day in publish_days:
            raw = self._fetch_day(day)
            if raw is None:
                continue
            reader = csv.reader(io.TextIOWrapper(io.BytesIO(raw), encoding="latin-1"),
                                delimiter="\t")
            for row in reader:
                try:
                    if int(row[COL_SQLDATE]) < min_event_date:
                        continue
                    a, b = row[COL_A1_COUNTRY], row[COL_A2_COUNTRY]
                    if a in wanted:
                        actor_events[a] += 1
                        if row[COL_ROOT] == "14" and b in (a, ""):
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
                    if row[COL_ROOT] == "04":
                        stats[4] += 1
                except (IndexError, ValueError):
                    continue
        return dyads, protests, actor_events

    def observed_roots(self):
        """Observed event classes over this grounding window, for
        leading-indicator scoring (src/backtest.py): {(actor, target,
        root): [count, first event date as yyyymmdd int]}, ISO-3 codes.
        Domestic events (target = self or empty) key as (a, a, root).
        Unlike _aggregate's state estimation, this asks whether an event
        class OCCURRED in the interval, so the event-date filter is the
        window itself — re-mentions of older events do not count as
        fresh occurrences."""
        wanted = set(self.countries)
        today = self.as_of or date.today()
        publish_days = [(today - timedelta(days=i)).strftime("%Y%m%d")
                        for i in range(1, self.days + 1)]
        min_event_date = int((today - timedelta(days=self.days)).strftime("%Y%m%d"))

        roots = {}
        for day in publish_days:
            raw = self._fetch_day(day)
            if raw is None:
                continue
            reader = csv.reader(io.TextIOWrapper(io.BytesIO(raw), encoding="latin-1"),
                                delimiter="\t")
            for row in reader:
                try:
                    sqldate = int(row[COL_SQLDATE])
                    if sqldate < min_event_date:
                        continue
                    a, b = row[COL_A1_COUNTRY], row[COL_A2_COUNTRY]
                    if a not in wanted:
                        continue
                    if b in (a, ""):
                        key = (a, a, row[COL_ROOT])
                    elif b in wanted:
                        key = (a, b, row[COL_ROOT])
                    else:
                        continue
                    entry = roots.setdefault(key, [0, sqldate])
                    entry[0] += 1
                    entry[1] = min(entry[1], sqldate)
                except (IndexError, ValueError):
                    continue
        return roots

    # --- problem assembly ----------------------------------------------------

    def problem(self, name="cameo-real"):
        """(problem PDDL text, stats dict) for this grounding request."""
        countries = self.countries
        dyads, protests, actor_events = self._aggregate()

        statuses, talks, stats_out = {}, [], {}
        for i, a in enumerate(countries):
            for b in countries[i + 1:]:
                n, gold_sum, q3, q4, c04 = dyads.get(tuple(sorted((a, b))),
                                                     [0, 0.0, 0, 0, 0])
                if n < self.MIN_DYAD_EVENTS:
                    status = "neutral"
                    stats_out[f"{a}-{b}"] = {"events": n, "status": status,
                                             "note": "below MIN_DYAD_EVENTS"}
                else:
                    mean_gold = gold_sum / n
                    status = self.classify(mean_gold, q3 / n, q4 / n)
                    stats_out[f"{a}-{b}"] = {
                        "events": n, "mean_goldstein": round(mean_gold, 2),
                        "q3_share": round(q3 / n, 2), "q4_share": round(q4 / n, 2),
                        "q04_share": round(c04 / n, 2), "status": status}
                    # channels: only meaningful (and only read by the domain's
                    # de-escalation actions) on tense-or-worse dyads
                    if (status in ("tense", "hostile", "in-conflict")
                            and c04 / n >= self.TALKS_SHARE):
                        talks.append((a, b))
                statuses[(a, b)] = status

        unrest = sorted(c for c in countries
                        if protests.get(c, 0) >= self.PROTEST_MIN
                        and protests.get(c, 0) / max(actor_events.get(c, 0), 1)
                            >= self.PROTEST_SHARE)
        for c in countries:
            stats_out.setdefault("protests", {})[c] = {
                "count": protests.get(c, 0),
                "share": round(protests.get(c, 0) / max(actor_events.get(c, 0), 1), 4)}

        cset    = set(countries)
        majors  = sorted(cset & self.MAJOR_POWERS)
        revis   = sorted(cset & self.REVISIONIST)
        adj     = sorted(tuple(sorted(p)) for p in self.ADJACENT if p <= cset)
        allies  = sorted(tuple(sorted(p)) for p in self.ALLIED if p <= cset)
        sancs   = sorted((s, t) for s, t in self.SANCTIONS if s in cset and t in cset)
        econ    = {c: self.economy(c) for c in countries}
        at_war  = sorted({c for pair, s in statuses.items()
                          if s == "in-conflict" for c in pair})
        # two-track split (v6): a 'cooperative' event verdict is a
        # partnership signal, not a security level — it joins the curated
        # trade table on the partners tie and folds to neutral on the ladder
        partner_pairs = sorted({tuple(sorted(p)) for p in self.TRADE_PARTNERS
                                if p <= cset}
                               | {tuple(sorted(pair)) for pair, s in statuses.items()
                                  if s == "cooperative"})
        # dependence asymmetry (v7): directed, curated-only — the event
        # stream has no notion of who needs whom more
        deps = sorted((a, b) for a, b in self.DEPENDENT
                      if a in cset and b in cset)
        ladder = {pair: ("neutral" if s == "cooperative" else s)
                  for pair, s in statuses.items()}
        stats_out["traits"] = {
            "major-power": majors, "revisionist": revis,
            "adjacent": [list(p) for p in adj], "allied": [list(p) for p in allies],
            "partners": [list(p) for p in partner_pairs],
            "dependent": [list(p) for p in deps],
            "sanctions": [list(p) for p in sancs], "talks": [list(p) for p in talks],
            "economy": econ, "mobilized": at_war, "discontent": unrest}

        objs = {c: self.pddl_name(c) for c in countries}
        window = f"last {self.days} days" + (f" as of {self.as_of}" if self.as_of else "")
        lines = [f";; generated by gdelt_grounding.py (cameo-v7) — window: {window},",
                 f";; countries: {' '.join(countries)}; see the .json sidecar for",
                 ";; the per-dyad statistics behind each status and the traits.",
                 "",
                 f"(define (problem {name})",
                 "  (:domain cameo-toy)",
                 "  (:objects",
                 f"    {' '.join(objs[c] for c in countries)} - country",
                 f"    {' '.join(objs[c] + '-pop' for c in countries)} - group",
                 "  )", "", "  (:init"]
        for (a, b), status in ladder.items():
            lines.append(f"    ({status} {objs[a]} {objs[b]}) "
                         f"({status} {objs[b]} {objs[a]})")
        for c in majors:
            lines.append(f"    (major-power {objs[c]})")
        for c in revis:
            lines.append(f"    (revisionist {objs[c]})")
        for a, b in adj:
            lines.append(f"    (adjacent {objs[a]} {objs[b]}) (adjacent {objs[b]} {objs[a]})")
        for a, b in allies:
            lines.append(f"    (allied {objs[a]} {objs[b]}) (allied {objs[b]} {objs[a]})")
        for a, b in partner_pairs:
            lines.append(f"    (partners {objs[a]} {objs[b]}) (partners {objs[b]} {objs[a]})")
        for a, b in deps:
            lines.append(f"    (dependent {objs[a]} {objs[b]})")
        for s, t in sancs:
            lines.append(f"    (sanctions {objs[s]} {objs[t]})")
        for a, b in talks:
            lines.append(f"    (talks {objs[a]} {objs[b]}) (talks {objs[b]} {objs[a]})")
        for c in at_war:
            lines.append(f"    (mobilized {objs[c]})")
        for c in countries:
            lines.append(f"    (= (economy {objs[c]}) {econ[c]})")
        for c in countries:
            lines.append(f"    (population-of {objs[c]}-pop {objs[c]})")
        for c in unrest:
            lines.append(f"    (discontent {objs[c]}-pop {objs[c]})")
        lines += ["  )", "", "  (:goal (and ))", ")", ""]
        return "\n".join(lines), stats_out

    def ground(self, out):
        """Build the problem from GDELT and write it (plus the .json
        sidecar). Returns the stats dict."""
        pddl, stats = self.problem()
        out = Path(out)
        out.write_text(pddl)
        out.with_suffix(".json").write_text(json.dumps(stats, indent=2))
        return stats


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--countries", nargs="+", required=True,
                    help="CAMEO/ISO-3 codes or full names, "
                         "e.g. USA china russia ukraine")
    ap.add_argument("--days", type=int, default=7, help="lookback window")
    ap.add_argument("--as-of", default=None, metavar="YYYY-MM-DD",
                    help="anchor the lookback window at this date instead of "
                         "today (reproducible regeneration from cache)")
    ap.add_argument("--out", type=Path, required=True, help="problem PDDL path")
    args = ap.parse_args()

    stats = GdeltGrounder(args.countries, days=args.days, as_of=args.as_of).ground(args.out)

    print(f"wrote {args.out} (stats: {args.out.with_suffix('.json')})")
    for dyad, s in stats.items():
        if dyad not in ("protests", "traits"):
            print(f"  {dyad}: {s['status']}  {s}")
    print(f"  protests: {stats.get('protests')}")
    print(f"  traits:   {stats.get('traits')}")


if __name__ == "__main__":
    main()
