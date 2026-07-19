"""Ground a cameo world in real GDELT event data.

Downloads the GDELT 1.0 daily event exports for a lookback window,
aggregates the dyadic events between the chosen countries, maps each pair
onto the domain's escalation ladder, and populates the init state of an
empty task parsed from the domain PDDL text — so the planner generates
diverse futures from the world as currently reported.

Usage, from code:

  task = GdeltGrounder(countries, days=7,
                       as_of="2026-07-09").ground(domain_path)

ground() also attaches task.event_record (the observed event counts
the encoding's realism envelope gates beats by); with
history_weeks=N it walks N past windows and attaches
task.prior_record + task.transition_record — HistoryEstimator
(below) counts the archive's per-level root base rates, quiet share
and week-over-week ladder/tie transitions (the priors condition the
admissibility floor; the quiet share and transitions ride along
unread since the engine stopped pricing probability, kept for
analysis); and with include_utilities=True
it learns and attaches task.utility_record — UtilityEstimator
(below) infers each country's weights from its observed choices in
the grounding window itself (revealed preference, shrunk toward an
analyst prior), using the grounder's own classifier instruments;
everything feeds the solver directly, no file in between. A per-day
aggregates cache (agg*.json beside the zips) means each daily export
is parsed once ever — the walks and the backtest are I/O-free once
warm.

The classification judgment lives in the class itself — pure
integer-comparison rules over the window's raw aggregates
(_verdict / _relations_for / _discontent_for): the DYNAMIC opening
state — ladder levels, talks, cooperative partnerships, discontent,
war footings, the aggressor of record — is inferred here and
written STRAIGHT into the task's initial state, so the solver
starts from a finished board and validation and narration see the
same world by construction. All thresholds, and the week they were
calibrated on, are documented at the classifier. One classification
path serves everything: ground(), window_relations (the estimates)
and the backtest judge a window with the same rules.
Relations are set symmetrically (both directions get the same status),
matching the behaviour space's symmetric-dyad assumption. A 'cooperative'
verdict folds to neutral on the security ladder and joins the
(partners ...) tie instead.

On top of the data-derived relations, the grounding sets the cameo
conventions from curated tables on the class (modelling knobs, not
measurements — edit them in place or override them in a subclass):
  major-power / adjacent / allied / revisionist   static traits
  (= (economy c) n)      max(2, round((log2(GDP$B) + 2*log2(milex$B)) / 3.5))
                         — a war-capability ladder: 2:1 milex:GDP log blend
  (sanctions s t)        standing sanctions regimes (directed)
  (partners a b)         standing trade ties (symmetric): the curated
                         table plus every dyad whose event signal reaches
                         the 'cooperative' verdict
  (dependent a b)        dependence asymmetry (directed): "a needs b more"
  (talks s t)            open channels on tense-or-worse dyads where the
                         consult share (CAMEO root 04) clears the talks
                         threshold (_relations_for)
  one population group per country; (discontent ...) where protest events
                         (root 14) clear the protest share and floor
                         (_discontent_for) of the country's event volume
  (mobilized c)          for countries currently party to an in-conflict
                         dyad: whoever is at war is on a war footing

Country objects are named by full country name (USA -> united-states,
see COUNTRY_NAMES), so timelines and briefs read naturally.
"""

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

from unified_planning.io import PDDLReader
from unified_planning.model import Object

# GDELT 1.0 daily export, 0-based column indices
COL_SQLDATE, COL_A1_COUNTRY, COL_A2_COUNTRY = 1, 7, 17
COL_CODE, COL_ROOT, COL_QUAD, COL_GOLDSTEIN = 26, 28, 29, 30
COL_ARTICLES = 33


class GdeltGrounder:
    """One grounding request: countries and a lookback window in, a
    populated unified-planning task out. The curated trait tables are
    class attributes, so a variant analysis (say, a Taiwan-strait
    grounding that treats CHN as revisionist) is a subclass
    overriding a table, not a copy of the module; the classification
    thresholds are the class's own rules (_verdict, with the
    calibration table beside it)."""

    GDELT_URL = "http://data.gdeltproject.org/events/{day}.export.CSV.zip"
    GKG_URL = "http://data.gdeltproject.org/gkg/{day}.gkg.csv.zip"
    CACHE_DIR = Path(__file__).resolve().parent / "gdelt-cache"

    MIN_DYAD_EVENTS = 25     # thinner dyads re-read a longer window (the
                             # fetch trigger and the classification gate
                             # in _relations_for — one source of truth)
    THIN_LOOKBACK_FACTOR = 4  # ...this many times the days window; only
                              # dyads still thin THERE default to neutral.
                              # A pair that merely went quiet this week
                              # keeps its standing level instead of
                              # flapping to neutral and back (1 = off)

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

    # --- curated trait tables (modelling knobs, CAMEO/ISO-3 codes) ---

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

    # aggressor of record for STANDING wars, directed (initiator,
    # victim): a war already running when the window opens carries no
    # in-window attack to set the domain's (initiated ...) mark, so
    # ground() seeds it from this table wherever the verdict still
    # reads in-conflict — the on-record victim of a standing war is
    # then not condemnable (cameo-v15's condemn-aggression guard).
    # Standing wars among the usual scenario actors only; extend as
    # needed
    WAR_AGGRESSORS = {("RUS", "UKR")}

    # standing trade partnerships: top-tier bilateral goods trade
    # (~$100B+/yr scale) or dominant-partner ties among the usual scenario
    # actors — what the event stream cannot see. Dyads whose event signal
    # reaches the 'cooperative' verdict join this set at grounding, so
    # data-visible friendships (CHN-RUS, CAN-USA) stay data-derived.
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

    # dependence asymmetry, directed (dependent, provider): "who needs
    # whom more", recorded only where the asymmetry is stark —
    # dominant-partner ties, not mere trade-share differences — and
    # STRICTLY one direction per pair. Entangled peers (USA-CHN: stark
    # dependence both ways) get no entry: mutual dependence is not
    # asymmetry, so severing them stays symmetric pain.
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

    # ISO-3 -> FIPS 10-4, the GKG's location coding; covers
    # COUNTRY_NAMES
    FIPS = {
        "USA": "US", "CHN": "CH", "RUS": "RS", "GBR": "UK", "FRA": "FR",
        "DEU": "GM", "JPN": "JA", "IND": "IN", "CAN": "CA", "KOR": "KS",
        "PRK": "KN", "TUR": "TU", "POL": "PL", "TWN": "TW", "ISR": "IS",
        "IRN": "IR", "PAK": "PK", "EGY": "EG", "UKR": "UP", "BLR": "BO",
        "FIN": "FI", "GEO": "GG", "KAZ": "KZ", "EST": "EN", "LVA": "LG",
        "LTU": "LH", "NOR": "NO", "ROU": "RO", "HUN": "HU", "SVK": "LO",
        "MDA": "MD", "CZE": "EZ", "MNG": "MG", "VNM": "VM", "MMR": "BM",
        "NPL": "NP", "BGD": "BG", "AFG": "AF", "IRQ": "IZ", "AZE": "AJ",
        "JOR": "JO", "LBN": "LE", "SYR": "SY", "MEX": "MX", "PHL": "RP",
        "AUS": "AS",
    }

    # what a dyad's news being ABOUT something implies each side plays
    # for (_theme_motives): economy-themed coverage clearing this share
    # of the dyad's articles mints a mutual partnership stake;
    # sanctions-themed coverage deepens the standing regime's relief
    # stake (themes carry no direction — the board's SANCTIONS table
    # supplies it). Thin dyads mint nothing
    GKG_THEME_SHARE = 4    # theme >= 1/this of the dyad's articles
    GKG_MIN_ARTS = 200     # ...and the dyad at least this many

    # directed end-state MOTIVES the data cannot see, (country, fluent,
    # args, weight), ISO codes, weights in the estimator's surprise
    # units (war_dyad = -40 scale): what each capital is actually
    # playing for this era, beyond what the board itself implies
    # (standing wars and sanctions derive their own motives in
    # _motives — don't duplicate them here; curated entries win on
    # collision). Editorial, like WAR_AGGRESSORS — edit in place
    MOTIVES = [
        ("RUS", "allied",   ("UKR", "USA"), -20),  # keep Kyiv out of the west
        ("CHN", "partners", ("CHN", "RUS"), 10),   # keep the Moscow tie
        ("IRN", "partners", ("IRN", "RUS"), 10),   # ...and Tehran's: the
                                                   # arms-and-sanctions
                                                   # partnership the event
                                                   # stream undercounts
    ]

    # stated objectives of standing sanctions regimes (GSDB-style
    # coding), (imposer, target); only "policy-change" maps onto the
    # domain — the imposer wants the target's polity reformed
    # ((reformed ?t)) — territorial regimes already carry their
    # stakes through the war motives
    SANCTION_OBJECTIVES = {
        ("USA", "IRN"): "policy-change", ("GBR", "IRN"): "policy-change",
        ("FRA", "IRN"): "policy-change", ("DEU", "IRN"): "policy-change",
        ("CAN", "IRN"): "policy-change",
        ("USA", "PRK"): "policy-change", ("JPN", "PRK"): "policy-change",
        ("KOR", "PRK"): "policy-change", ("AUS", "PRK"): "policy-change",
        ("USA", "BLR"): "policy-change", ("GBR", "BLR"): "policy-change",
        ("FRA", "BLR"): "policy-change", ("DEU", "BLR"): "policy-change",
        ("POL", "BLR"): "policy-change", ("CAN", "BLR"): "policy-change",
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
        self._aggregated = {}    # one pass per window width: ground()
                                 # and the estimators share the aggregates
        self._day_cache = {}     # per-publish-day buckets (_day_buckets)

    # --- naming -----------------------------------------------------------

    def to_code(self, country):
        """Accept an ISO-3/CAMEO code or a full country name (either case,
        spaces or hyphens)."""
        names = {name: code for code, name in self.COUNTRY_NAMES.items()}
        return names.get(country.strip().lower().replace(" ", "-"),
                         country.strip().upper())

    def pddl_name(self, code):
        """The task object name for a country code."""
        return self.COUNTRY_NAMES.get(code, code.lower())

    # --- data-to-domain mappings -------------------------------------------

    def economy(self, country):
        """War-capability ladder: a 2:1 milex:GDP log blend. Military
        expenditure carries the deterrence/endurance meaning of the gates;
        GDP keeps economic depth (sanctions resilience, aid capacity) in
        view. On the log ladder a point reads as 'one more costly move
        affordable', not dollars. Tuned against the calibration suite in
        the sibling fbi-approach project (tests/test_calibration.py
        there) — retune there, not by eye."""
        gdp = self.GDP_BILLIONS.get(country, self.DEFAULT_GDP_BILLIONS)
        milex = self.MILEX_BILLIONS.get(country, self.DEFAULT_MILEX_BILLIONS)
        return max(2, round((math.log2(gdp) + 2 * math.log2(milex)) / 3.5))

    # --- GDELT plumbing -----------------------------------------------------

    def _fetch(self, url, name):
        """Return a GDELT file's raw CSV bytes, downloading into the
        cache on miss. Returns None when GDELT has no such file (yet)."""
        self.CACHE_DIR.mkdir(exist_ok=True)
        cached = self.CACHE_DIR / name
        if not cached.exists():
            try:
                with urllib.request.urlopen(url, timeout=90) as resp:
                    cached.write_bytes(resp.read())
            except Exception as e:
                print(f"  {name}: unavailable ({e})", file=sys.stderr)
                return None
        with zipfile.ZipFile(cached) as zf:
            return zf.read(zf.namelist()[0])

    def _fetch_day(self, day):
        return self._fetch(self.GDELT_URL.format(day=day),
                           f"{day}.export.CSV.zip")

    # one parse per daily file, ever: each publish day's rows for this
    # panel, bucketed by EVENT date (daily files carry re-mentions of
    # older events, and different consumers cut the tail differently),
    # persisted as a small JSON beside the zips. Any window of any
    # width is then a sum over buckets — ground(), the utilities
    # estimation, the history estimator and the backtest all read the
    # same numbers by construction.
    AGG_CACHE_VERSION = 2   # v2: + 'codes' (full CAMEO code, article
                            # salience) — the motive layer's raw material

    def _day_buckets(self, day):
        """{event_date(int): {'dyads': {(a,b): [n, gsum, q3, q4, c04]},
        'roots': {(a, b, root): n} (domestic folds to (a, a, root)),
        'codes': {(a, b, code): [n, articles]} (full CAMEO code, same
        keying), 'volume': {a: n}}} for one publish day, this panel;
        None when GDELT has no file for the day. Disk-cached per
        panel."""
        if day in self._day_cache:
            return self._day_cache[day]
        panel = '-'.join(sorted(self.countries))
        cached = (self.CACHE_DIR /
                  f"agg{self.AGG_CACHE_VERSION}-{panel}-{day}.json")
        if cached.exists():
            with open(cached) as f:
                stored = json.load(f)
            buckets = {int(ed): {
                'dyads': {tuple(k.split('|')): v
                          for k, v in b['dyads'].items()},
                'roots': {tuple(k.split('|')): v
                          for k, v in b['roots'].items()},
                'codes': {tuple(k.split('|')): v
                          for k, v in b['codes'].items()},
                'volume': b['volume']} for ed, b in stored.items()}
        else:
            raw = self._fetch_day(day)
            if raw is None:
                self._day_cache[day] = None
                return None
            buckets = self._parse_day(raw)
            self.CACHE_DIR.mkdir(exist_ok=True)
            with open(cached, 'w') as f:
                json.dump({str(ed): {
                    'dyads': {'|'.join(k): v for k, v in b['dyads'].items()},
                    'roots': {'|'.join(k): v for k, v in b['roots'].items()},
                    'codes': {'|'.join(k): v for k, v in b['codes'].items()},
                    'volume': b['volume']} for ed, b in buckets.items()}, f)
        self._day_cache[day] = buckets
        return buckets

    def _parse_day(self, raw):
        """One pass over a daily export: the panel's rows, bucketed by
        event date. Mirrors the historical row treatment exactly —
        volume counts every row the panel actors initiate, dyad stats
        need both ends on the panel, domestic events fold onto the
        actor."""
        wanted = set(self.countries)
        buckets = {}
        reader = csv.reader(io.TextIOWrapper(io.BytesIO(raw), encoding="latin-1"),
                            delimiter="\t")

        def bump_code(bkt, a, b, row):
            key = (a, b, row[COL_CODE])
            cell = bkt['codes'].setdefault(key, [0, 0])
            cell[0] += 1
            cell[1] += int(row[COL_ARTICLES])

        for row in reader:
            try:
                a, b = row[COL_A1_COUNTRY], row[COL_A2_COUNTRY]
                if a not in wanted:
                    continue
                ed = int(row[COL_SQLDATE])
                root = row[COL_ROOT]
                bkt = buckets.setdefault(
                    ed, {'dyads': {}, 'roots': {}, 'codes': {}, 'volume': {}})
                bkt['volume'][a] = bkt['volume'].get(a, 0) + 1
                if b in (a, ""):
                    key = (a, a, root)
                    bkt['roots'][key] = bkt['roots'].get(key, 0) + 1
                    bump_code(bkt, a, a, row)
                    continue
                if b not in wanted:
                    continue
                key = (a, b, root)
                bkt['roots'][key] = bkt['roots'].get(key, 0) + 1
                bump_code(bkt, a, b, row)
                stats = bkt['dyads'].setdefault(
                    tuple(sorted((a, b))), [0, 0.0, 0, 0, 0])
                stats[0] += 1
                stats[1] += float(row[COL_GOLDSTEIN])
                quad = row[COL_QUAD]
                if quad == "3":
                    stats[2] += 1
                elif quad == "4":
                    stats[3] += 1
                if root == "04":
                    stats[4] += 1
            except (IndexError, ValueError):
                continue
        return buckets

    def window_aggregate(self, anchor, days):
        """State-estimation aggregates for the window of `days` ending
        at `anchor` (exclusive): per symmetric pair — event count, Goldstein
        sum, quad-3/4 counts, consult (root 04) count; per country —
        within-country protest (root 14) count and total event volume
        as actor. The event-date filter keeps twice the window (daily
        files re-mention older events; state estimation tolerates the
        recent tail)."""
        publish_days = [(anchor - timedelta(days=i)).strftime("%Y%m%d")
                        for i in range(1, days + 1)]
        min_event_date = int((anchor - timedelta(days=2 * days)).strftime("%Y%m%d"))

        dyads = defaultdict(lambda: [0, 0.0, 0, 0, 0])   # n, gold sum, q3, q4, c04
        protests = defaultdict(int)
        actor_events = defaultdict(int)
        for day in publish_days:
            buckets = self._day_buckets(day)
            if buckets is None:
                continue
            for ed, bkt in buckets.items():
                if ed < min_event_date:
                    continue
                for pair, (n, g, q3, q4, c04) in bkt['dyads'].items():
                    stats = dyads[pair]
                    stats[0] += n
                    stats[1] += g
                    stats[2] += q3
                    stats[3] += q4
                    stats[4] += c04
                for c, n in bkt['volume'].items():
                    actor_events[c] += n
                for (a, b, root), n in bkt['roots'].items():
                    if root == "14" and b == a:
                        protests[a] += n
        return dyads, protests, actor_events

    # the severity split: GDELT's root 13 pools diplomatic warnings
    # with threats of force, so 11 warnings in a pair's archive
    # licensed story threats the pair has never actually made
    # (Israel threatening China). Threats of force (CAMEO 138x/139)
    # score as their own class '13f' — the class the domain's
    # `threaten` action reads in the news feed (OBSERVABLE) — and
    # everything downstream (the realism envelope, the priors walk,
    # the pair-history gate, the estimator's menus, the backtest)
    # speaks the split vocabulary by construction, because they all
    # read these frequencies
    @staticmethod
    def _root_of(code):
        return '13f' if code.startswith(('138', '139')) else code[:2]

    def window_frequencies(self, anchor, days):
        """Observed event counts for the window of `days` ending at
        `anchor`: {(actor, target, cameo_root): count}, ISO-3 codes,
        domestic events keyed (a, a, root), roots severity-split
        (_root_of). Unlike window_aggregate's state estimation this
        asks how often an event class OCCURRED, so the event-date
        filter is the window itself — re-mentions of older events do
        not count."""
        publish_days = [(anchor - timedelta(days=i)).strftime("%Y%m%d")
                        for i in range(1, days + 1)]
        min_event_date = int((anchor - timedelta(days=days)).strftime("%Y%m%d"))

        counts = defaultdict(int)
        for day in publish_days:
            buckets = self._day_buckets(day)
            if buckets is None:
                continue
            for ed, bkt in buckets.items():
                if ed < min_event_date:
                    continue
                for (a, b, code), (n, _) in bkt['codes'].items():
                    counts[(a, b, self._root_of(code))] += n
        return dict(counts)

    def window_codes(self, anchor, days):
        """Observed FULL-code counts with article salience for the
        window of `days` ending at `anchor`: {(actor, target,
        cameo_code): [n, articles]}, keyed like window_frequencies
        (domestic events on (a, a)), same event-date filter. The
        motive layer's raw material: the 10xx/13xx subtypes carry the
        content of demands and threats, the article counts carry how
        loudly the world reported them."""
        publish_days = [(anchor - timedelta(days=i)).strftime("%Y%m%d")
                        for i in range(1, days + 1)]
        min_event_date = int((anchor - timedelta(days=days)).strftime("%Y%m%d"))

        counts = {}
        for day in publish_days:
            buckets = self._day_buckets(day)
            if buckets is None:
                continue
            for ed, bkt in buckets.items():
                if ed < min_event_date:
                    continue
                for key, (n, arts) in bkt['codes'].items():
                    cell = counts.setdefault(key, [0, 0])
                    cell[0] += n
                    cell[1] += arts
        return counts

    GKG_CACHE_VERSION = 2   # v2: sanctions-themed articles no longer
                            # count as economy coverage

    def _gkg_day(self, day):
        """One GKG daily file's theme salience for this panel:
        {(a, b): [articles, econ_articles, sanctions_articles]} —
        (a, b) the sorted pair when the row's locations name exactly
        two panel countries, (c, c) when one. Only the mapped theme
        families are kept (the zips stay cached, so widening the map
        later just reparses). None when GDELT has no file for the
        day. Disk-cached per panel."""
        panel = '-'.join(sorted(self.countries))
        cached = (self.CACHE_DIR /
                  f"gkg{self.GKG_CACHE_VERSION}-{panel}-{day}.json")
        if cached.exists():
            with open(cached) as f:
                return {tuple(k.split('|')): v
                        for k, v in json.load(f).items()}
        raw = self._fetch(self.GKG_URL.format(day=day),
                          f"{day}.gkg.csv.zip")
        if raw is None:
            return None
        of_fips = {self.FIPS[c]: c for c in self.countries
                   if c in self.FIPS}
        out = {}
        reader = csv.reader(io.TextIOWrapper(io.BytesIO(raw), encoding="latin-1"),
                            delimiter="\t")
        for row in reader:
            try:
                located = {of_fips[block.split('#')[2]]
                           for block in row[4].split(';')
                           if block.split('#')[2:3] and
                           block.split('#')[2] in of_fips}
                if not 1 <= len(located) <= 2:
                    continue
                key = (tuple(sorted(located)) if len(located) == 2
                       else (min(located), min(located)))
                arts = int(row[1])
                themes = row[3]
                cell = out.setdefault(key, [0, 0, 0])
                cell[0] += arts
                if 'SANCTION' in themes:
                    cell[2] += arts
                elif 'ECON_' in themes:   # sanctions coverage is
                    cell[1] += arts       # economy-themed too — count
                                          # it as sanctions, not trade
            except (IndexError, ValueError):
                continue
        self.CACHE_DIR.mkdir(exist_ok=True)
        with open(cached, 'w') as f:
            json.dump({'|'.join(k): v for k, v in out.items()}, f)
        return out

    def _theme_motives(self, ladder):
        """Motive rows the window's NEWS argues for, [(country, fluent,
        args, weight)] in ISO codes: per dyad over the instance
        window's GKG, economy-themed coverage clearing GKG_THEME_SHARE
        mints a mutual partnership stake — on dyads the board reads
        below hostile only; belligerents' war economies dominate their
        coverage without anyone wanting the trade — and
        sanctions-themed coverage deepens the standing regime's relief
        stake. Empty whenever the GKG is unavailable — motives degrade
        to the board and the curated table."""
        anchor = self.as_of or date.today()
        totals = defaultdict(lambda: [0, 0, 0])
        for i in range(1, self.days + 1):
            data = self._gkg_day((anchor - timedelta(days=i)).strftime("%Y%m%d"))
            for key, (arts, econ, sanc) in (data or {}).items():
                cell = totals[key]
                cell[0] += arts
                cell[1] += econ
                cell[2] += sanc
        rows = []
        for (a, b), (arts, econ, sanc) in sorted(totals.items()):
            if a == b or arts < self.GKG_MIN_ARTS:
                continue
            if (econ * self.GKG_THEME_SHARE >= arts
                    and ladder.get((a, b), 'neutral')
                    not in ('hostile', 'in-conflict')):
                rows += [(a, "partners", (a, b), 10),
                         (b, "partners", (a, b), 10)]
            if sanc * self.GKG_THEME_SHARE >= arts:
                rows += [(t, "sanctions", (s, t), -25)
                         for s, t in ((a, b), (b, a))
                         if (s, t) in self.SANCTIONS]
        return rows

    def _aggregate(self, days=None):
        """window_aggregate for the instance window, memoized per width
        — the window is fixed, so one pass serves ground() and the
        utilities estimation alike."""
        days = self.days if days is None else days
        if days not in self._aggregated:
            self._aggregated[days] = self.window_aggregate(
                self.as_of or date.today(), days)
        return self._aggregated[days]

    def event_frequencies(self):
        """window_frequencies for the instance window — the realism
        envelope's raw material (realism.lp's observed/4 record)."""
        return self.window_frequencies(self.as_of or date.today(), self.days)

    def freq_weights(self, prior=None):
        """Per-root rarity weights for the plausibility encoding's
        frequency family, {root: weight}: the commonest root in the
        record costs 1 and every halving of a root's observed volume
        costs one more, capped at 8. Counted from the walked history
        (prior_record) when one was estimated, else from the instance
        week alone. Roots the record never shows are absent — the
        driver completes the table over the domain's own vocabulary
        at the cap."""
        counts = defaultdict(int)
        if prior:
            for (root, _level), k in prior['roots'].items():
                counts[root] += k
        else:
            for (_a, _b, root), n in self.event_frequencies().items():
                counts[root] += n
        top = max(counts.values(), default=0)
        return {root: min(8, 1 + round(math.log2(top / k)))
                for root, k in counts.items() if k > 0}

    # --- window classification (the same rules that ground tasks) ----------

    # Status thresholds, calibrated on the week of 2026-06-23..07-06
    # (mean Goldstein / QuadClass-4 share, symmetric per pair):
    #   RUS-UKR -3.75/.42 and ISR-PSE -2.14/.35 -> in-conflict
    #   IND-PAK -1.34/.25                       -> hostile
    #   CHN-TWN +0.14 (q3 .22), RUS-USA +0.04   -> tense
    #   CAN-USA +1.87/.08                       -> cooperative
    #   CHN-USA +1.22/.10                       -> neutral
    #   POL-USA +0.08/.25 (wk of 07-09)         -> tense, NOT hostile:
    #                                              the q4 route needs
    #                                              non-positive tone
    # Every threshold is a rational comparison cross-multiplied onto
    # raw integer counts (the Goldstein sum enters x100) — the exact
    # integer semantics the verdicts have always had.

    @staticmethod
    def _verdict(n, g100, q3, q4):
        """One classifiable stats row -> its verdict tier. A q4 burst
        on an otherwise positive dyad is a news artifact, not
        hostility (POL-USA above), so the q4 routes into in-conflict
        and hostile both need the tone to agree — tone alone still
        suffices for hostile."""
        if 10 * q4 >= 3 * n and g100 <= -150 * n:
            return 'in-conflict'
        if g100 <= -50 * n or (5 * q4 >= n and g100 <= 0):
            return 'hostile'
        if g100 <= 75 * n or 50 * q3 >= 9 * n:
            return 'tense'
        if g100 >= 175 * n and 10 * q4 < n:
            return 'cooperative'
        return 'neutral'

    def _relations_for(self, dyads, long_dyads):
        """One window's aggregates through the verdict rules:
        (ladder levels per pair, talks pairs, partners pairs),
        ISO-keyed on canonical sorted pairs, levels dash-spelled,
        the curated trade table merged into the partners side. The
        single classification path — grounded tasks, the estimates
        and the backtest all judge a window with these rules. A pair
        thin in the short window classifies off the long re-read
        where the driver fetched one; thin in both reads neutral
        (the thin-dyad re-read itself stays in ground()/
        window_relations: it triggers I/O). A 'cooperative' verdict
        is a partnership signal, not a security level: it joins the
        partners side and folds to neutral on the ladder. Channels
        (talks) are only meaningful on tense-or-worse dyads —
        consult share (CAMEO root 04) at least .20 of the pair's
        classified window."""
        pairs = [tuple(sorted((a, b))) for i, a in enumerate(self.countries)
                 for b in self.countries[i + 1:]]
        ladder, talks, coop = {}, [], set()
        for p in pairs:
            row = dyads.get(p)
            if not (row and row[0] >= self.MIN_DYAD_EVENTS):
                row = long_dyads.get(p)
            if not (row and row[0] >= self.MIN_DYAD_EVENTS):
                ladder[p] = 'neutral'
                continue
            n, g, q3, q4, c04 = row
            verdict = self._verdict(n, round(g * 100), q3, q4)
            if verdict == 'cooperative':
                coop.add(p)
                verdict = 'neutral'
            ladder[p] = verdict
            if verdict != 'neutral' and 5 * c04 >= n:
                talks.append(p)
        cset = set(self.countries)
        partners = sorted({tuple(sorted(pr)) for pr in self.TRADE_PARTNERS
                           if pr <= cset} | coop)
        return ladder, sorted(talks), partners

    def _discontent_for(self, protests, actor_events):
        """Popular discontent per country: protest events (CAMEO
        root 14) reach 8 per 1000 of the country's event volume, and
        never off fewer than 10 protest events."""
        return sorted(c for c in self.countries
                      if protests.get(c, 0) >= 10
                      and 1000 * protests.get(c, 0)
                      >= 8 * actor_events.get(c, 0))

    def _motives(self, ladder):
        """The window's motive table, [(country, fluent, args, weight)]
        in ISO codes — the rational-actor layer's directed stakes
        (utility.lp prices them at the window's close). Three sources,
        curated winning on collision: the BOARD — a standing war
        carries occupation stakes both ways (the aggressor of record
        plays for (occupies s t), the defender against it), a standing
        sanctions regime a relief motive for its target and, where its
        stated objective is policy change (SANCTION_OBJECTIVES), a
        reform motive for the imposer; the window's NEWS — GKG theme
        motives (_theme_motives), when the GKG is fetched, overriding
        the board (the news deepens a standing stake); and the curated
        MOTIVES table for what neither can see, overriding both."""
        cset = set(self.countries)
        rows = {}
        for s, t in sorted(self.WAR_AGGRESSORS):
            if (s in cset and t in cset
                    and ladder.get(tuple(sorted((s, t)))) == 'in-conflict'):
                rows[(s, "occupies", (s, t))] = 30
                rows[(t, "occupies", (s, t))] = -40
        for s, t in sorted(self.SANCTIONS):
            if s in cset and t in cset:
                rows[(t, "sanctions", (s, t))] = -15
                if self.SANCTION_OBJECTIVES.get((s, t)) == "policy-change":
                    rows[(s, "reformed", (t,))] = 10
        for c, fluent, args, w in self._theme_motives(ladder):
            rows[(c, fluent, args)] = w
        for c, fluent, args, w in self.MOTIVES:
            if c in cset and all(a in cset for a in args):
                rows[(c, fluent, args)] = w
        return [(c, f, a, w) for (c, f, a), w in sorted(rows.items())]

    def window_relations(self, anchor, days=None):
        """Classify the window of `days` ending at `anchor` without
        building a task — the thin-dyad re-read included. anchor=None
        means the instance window."""
        days = self.days if days is None else days
        anchor = anchor or self.as_of or date.today()
        dyads, _, _ = self.window_aggregate(anchor, days)
        pairs = [tuple(sorted((a, b))) for i, a in enumerate(self.countries)
                 for b in self.countries[i + 1:]]
        long_dyads = {}
        if self.THIN_LOOKBACK_FACTOR > 1 and any(
                dyads.get(p, [0])[0] < self.MIN_DYAD_EVENTS for p in pairs):
            long_dyads, _, _ = self.window_aggregate(
                anchor, days * self.THIN_LOOKBACK_FACTOR)
        return self._relations_for(dyads, long_dyads)

    def dyad_relations(self):
        """window_relations for the instance window: (ladder levels
        per pair, talks pairs, partners pairs) — the same verdict
        rules (_relations_for) that set a grounded task's opening
        state, so estimates and grounded tasks agree by
        construction."""
        return self.window_relations(None)

    # --- task assembly ----------------------------------------------------

    def ground(self, domain, include_utilities=False, history_weeks=0):
        """Parse the domain PDDL file into an empty task (named for
        the window: cameo-<as_of>) and write the COMPLETE opening
        state: the curated traits (the tables plus economies and
        populations — what the event stream cannot see) and the
        DYNAMIC relations the class infers itself from the window's
        aggregates (_relations_for / _discontent_for — the same
        rules window_relations serves the estimates and the backtest
        with): ladder levels, channels, earned partnerships,
        discontent, war footings and the aggressor of record. The
        solver starts from a finished board; nothing is derived
        in-program. Also attaches task.event_record (observed event
        counts, from event_frequencies() — the realism envelope's
        raw material). include_utilities: learn each
        country's utility weights from its observed choices in this
        very window (UtilityEstimator, revealed preference) and
        attach them as task.utility_record, keyed by task object
        name and solver-ready; off by default. history_weeks: walk
        that many past windows (HistoryEstimator) and attach
        task.prior_record (per-level root base rates, for
        realism.lp's prior blending — the conditional admissibility
        floor — plus each directed pair's own class record, for the
        pair-history gate) and task.transition_record (pooled
        week-over-week ladder/tie transition counts; rides unread,
        kept for analysis); 0 skips the walk. Returns the task."""
        countries = self.countries
        dyads, protests, actor_events = self._aggregate()

        # the thin-dyad re-read: dyads too thin to classify this week
        # get one longer look before defaulting to neutral — a pair
        # that merely went quiet keeps its standing level
        pairs = [tuple(sorted((a, b))) for i, a in enumerate(countries)
                 for b in countries[i + 1:]]
        long_dyads = {}
        if self.THIN_LOOKBACK_FACTOR > 1 and any(
                dyads.get(p, [0])[0] < self.MIN_DYAD_EVENTS for p in pairs):
            long_dyads, _, _ = self._aggregate(
                days=self.days * self.THIN_LOOKBACK_FACTOR)

        cset    = set(countries)
        majors  = sorted(cset & self.MAJOR_POWERS)
        revis   = sorted(cset & self.REVISIONIST)
        adj     = sorted(tuple(sorted(p)) for p in self.ADJACENT if p <= cset)
        allies  = sorted(tuple(sorted(p)) for p in self.ALLIED if p <= cset)
        sancs   = sorted((s, t) for s, t in self.SANCTIONS if s in cset and t in cset)
        econ    = {c: self.economy(c) for c in countries}
        # dependence asymmetry: directed, curated-only — the event stream
        # has no notion of who needs whom more
        deps = sorted((a, b) for a, b in self.DEPENDENT
                      if a in cset and b in cset)

        task = PDDLReader().parse_problem_string(open(domain, 'r').read(), None)
        task.name = f'cameo-{(self.as_of or date.today()).isoformat()}'
        country_t, group_t = task.user_type("country"), task.user_type("group")
        objs = {c: Object(self.pddl_name(c), country_t) for c in countries}
        pops = {c: Object(self.pddl_name(c) + "-pop", group_t) for c in countries}
        task.add_objects(list(objs.values()) + list(pops.values()))

        def hold(fluent, *cs):
            task.set_initial_value(task.fluent(fluent)(*(objs[c] for c in cs)), True)

        for c in majors:
            hold("major-power", c)
        for c in revis:
            hold("revisionist", c)
        for a, b in adj:
            hold("adjacent", a, b)
            hold("adjacent", b, a)
        for a, b in allies:
            hold("allied", a, b)
            hold("allied", b, a)
        for a, b in deps:
            hold("dependent", a, b)
        for s, t in sancs:
            hold("sanctions", s, t)
        for c in countries:
            task.set_initial_value(task.fluent("economy")(objs[c]), econ[c])
            task.set_initial_value(
                task.fluent("population-of")(pops[c], objs[c]), True)
        # --- the DYNAMIC opening state, inferred right here ---------------
        # the same verdict rules the estimates and the backtest use
        # (window_relations), applied straight to the task init
        ladder, talks, partners = self._relations_for(dyads, long_dyads)
        for (a, b), level in sorted(ladder.items()):
            hold(level, a, b)
            hold(level, b, a)
        for a, b in talks:
            hold("talks", a, b)
            hold("talks", b, a)
        # the curated trade table plus the partnerships earned by a
        # 'cooperative' event verdict — _relations_for merges them
        for a, b in partners:
            hold("partners", a, b)
            hold("partners", b, a)
        for c in self._discontent_for(protests, actor_events):
            task.set_initial_value(
                task.fluent("discontent")(pops[c], objs[c]), True)
        # whoever is at war is on a war footing — directed fronts on
        # cameo-v10+, a unary posture on older domains
        at_war = sorted(tuple(sorted(p)) for p, l in ladder.items()
                        if l == 'in-conflict')
        if len(task.fluent("mobilized").signature) == 2:
            for a, b in at_war:
                hold("mobilized", a, b)
                hold("mobilized", b, a)
        else:
            for c in sorted({c for p in at_war for c in p}):
                hold("mobilized", c)
        # the aggressor of record: a war already standing when the
        # window opens carries no in-window attack to set the
        # (initiated ...) mark, so the curated table seeds it
        # wherever the verdict still reads in-conflict (the fluent
        # exists on cameo-v15+; older domains skip the seeding)
        if any(f.name == 'initiated' for f in task.fluents):
            for s, t in sorted(self.WAR_AGGRESSORS):
                if (s in cset and t in cset
                        and ladder.get(tuple(sorted((s, t)))) == 'in-conflict'):
                    hold("initiated", s, t)

        task.event_record = self.event_frequencies()
        # the motive table (curated + board-derived + GKG themes),
        # translated to task object names — the driver dumps it as
        # motive/3 facts for utility.lp's campaign judgment
        task.motive_record = [
            (self.pddl_name(c), fluent,
             tuple(self.pddl_name(a) for a in args), w)
            for c, fluent, args, w in self._motives(ladder)]
        if include_utilities:
            record = UtilityEstimator(self).estimate(task)
            task.utility_record = {
                k if k == 'default' else self.pddl_name(self.to_code(k)): v
                for k, v in record.items()}
        if history_weeks:
            estimator = HistoryEstimator(self, history_weeks)
            task.prior_record, task.transition_record = estimator.estimate()
        # per-root rarity of the record — the driver dumps it as
        # rootRate/2, the frequency family's data-derived base rates
        task.freq_record = self.freq_weights(
            getattr(task, 'prior_record', None))
        return task


class UtilityEstimator:
    """Country utility weights inferred from GDELT behavior — revealed
    preference: given the state each country was in and the menu of
    moves it could have made, the moves it made reveal what it
    values. Built on a grounder's own instruments (dyad_relations,
    the curated tables, and the grounder's own window — the very
    period and cast that ground the task), so estimates and grounded
    tasks agree by construction — hand it a subclassed grounder and
    the estimation follows its overrides.
    Always driven from inside the grounder: ground(
    include_utilities=True) constructs one and passes estimate() the
    very UP task it is grounding."""

    # the utility feature vocabulary — must mirror utility.lp
    FEATURES = ('economy', 'partners', 'allied', 'tense_dyad',
                'hostile_dyad', 'war_dyad', 'sanctioned', 'threatened',
                'unrest', 'rival_economy')
    LADDER_FEATURE = {'tense': 'tense_dyad', 'hostile': 'hostile_dyad',
                      'in-conflict': 'war_dyad'}
    UNREST = ('discontent', 'protesting', 'uprising')

    SCALE = 100 * math.log10(math.e)   # ln-odds -> surprise units (~43.4)

    # the analyst prior, in surprise units: the fit is L2-shrunk
    # toward this profile, so one thin week of choices moves each
    # weight only where it carries evidence — everything else keeps
    # the belief (features absent here shrink toward 0)
    PRIOR = {'economy': 10, 'partners': 15, 'allied': 15,
             'tense_dyad': -5, 'hostile_dyad': -15, 'war_dyad': -40,
             'sanctioned': -10, 'threatened': -10, 'unrest': -15}

    # fit hyper-parameters (the shrink is the prior's stickiness)
    SHRINK = 1.0
    LEARNING_RATE = 0.5
    ITERATIONS = 300

    def __init__(self, grounder):
        self.grounder = grounder

    def _rival_params(self, action):
        """Parameters the preconditions prove hostile-or-worse with
        the actor (positive hostile/in-conflict literals, actor-first)."""
        actor = action.parameters[0].name
        rivals = set()

        def walk(node):
            if node.is_fluent_exp():
                if node.fluent().name in ('hostile', 'in-conflict'):
                    args = node.args
                    if (args[0].is_parameter_exp()
                            and args[0].parameter().name == actor
                            and args[1].is_parameter_exp()):
                        rivals.add(args[1].parameter().name)
                return
            if node.is_not():
                return
            for child in node.args:
                walk(child)

        for pre in action.preconditions:
            walk(pre)
        return rivals

    def action_profiles(self, task):
        """Per lifted action of a parsed domain: the INITIATOR's
        feature-delta vector, {action name: {feature: int delta}} —
        extracted from the PDDL effects so it stays in sync with the
        domain. Conventions: the actor is the first parameter (the
        same convention the news pricing and utility.lp use — actions
        with a group-typed first parameter are population moves and
        are skipped); symmetric fluents are counted actor-first only;
        zero-delta features are omitted. The rival_economy delta
        counts economy losses of parameters the preconditions prove
        hostile-or-worse with the actor."""
        profiles = {}
        for a in task.actions:
            if not a.parameters or a.parameters[0].type.name != 'country':
                continue
            actor = a.parameters[0].name
            rivals = self._rival_params(a)
            delta = {}

            def bump(feature, d):
                if d:
                    delta[feature] = delta.get(feature, 0) + d

            for eff in a.effects:
                name = eff.fluent.fluent().name
                args = [arg.parameter().name if arg.is_parameter_exp() else None
                        for arg in eff.fluent.args]
                if eff.kind.name in ('INCREASE', 'DECREASE'):
                    d = int(eff.value.constant_value()) * (
                        1 if eff.kind.name == 'INCREASE' else -1)
                    if name == 'economy':
                        if args[0] == actor:
                            bump('economy', d)
                        elif args[0] in rivals:
                            bump('rival_economy', d)
                    continue
                sign = 1 if eff.value.is_true() else -1
                if name in ('partners', 'allied') and args[0] == actor:
                    bump(name, sign)
                elif name in self.LADDER_FEATURE and args[0] == actor:
                    bump(self.LADDER_FEATURE[name], sign)
                elif name == 'sanctions' and len(args) > 1 and args[1] == actor:
                    bump('sanctioned', sign)
                elif name == 'mobilized' and len(args) > 1 and args[1] == actor:
                    bump('threatened', sign)
                elif name in self.UNREST and len(args) > 1 and args[1] == actor:
                    bump('unrest', sign)
            profiles[a.name] = delta
        return profiles

    def menu_for(self, level, has_talks, has_partners, adjacent):
        """The decodable dyadic moves available at a state, {action:
        CAMEO root}. State-level guards only — static gates
        (revisionist, major-power, mobilized) are deliberately
        ignored: observed behavior outruns the toy gates, and the menu
        should reflect what the actor visibly chose among. The
        subclass override point for a different decoding policy."""
        menu = {}
        if level == 'neutral':
            menu['demand'] = '10'
            if not has_partners:
                menu['forge-ties'] = '06'
                menu['provide-aid'] = '07'
        elif level == 'tense':
            menu['threaten'] = '13f'
            menu['consult'] = '04'
            if has_talks:
                menu['negotiate'] = '05'
                menu['expel-diplomats'] = '16'
        elif level == 'hostile':
            menu['impose-sanctions'] = '17'
            if adjacent:
                menu['skirmish'] = '19'
            if has_talks:
                menu['deescalate'] = '08'
        elif level == 'in-conflict':
            menu['offensive'] = '19'
            if has_talks:
                menu['ceasefire'] = '08'
        return menu

    def decode_week(self, state, counts):
        """One window's dyadic events as choice observations:
        [(actor, chosen action, [menu actions], weight)]. state is
        dyad_relations' output — (ladder per pair, talks pairs,
        partners pairs), keys canonicalized here; counts is
        event_frequencies' {(a, b, root): n}. The CAMEO root names
        the family, the classified state disambiguates it; events the
        state-guarded menu cannot explain are skipped and counted.
        Weights are the decodable count shares per (actor, target) —
        coverage-normalized, so volume does not impersonate
        preference. Returns (observations, skipped events)."""
        ladder, talks, partners = state
        ladder = {tuple(sorted(p)): level for p, level in ladder.items()}
        talks = {tuple(sorted(p)) for p in talks}
        partners = {tuple(sorted(p)) for p in partners}

        by_pair = {}
        for (a, b, root), n in counts.items():
            if a != b:
                by_pair.setdefault((a, b), {})[root] = n

        observations, skipped = [], 0
        for (a, b), roots in sorted(by_pair.items()):
            pair = tuple(sorted((a, b)))
            level = ladder.get(pair)
            if level is None:
                skipped += sum(roots.values())
                continue
            menu = self.menu_for(level, pair in talks, pair in partners,
                                 frozenset(pair) in self.grounder.ADJACENT)
            action_of = {root: act for act, root in menu.items()}
            matched = {root: n for root, n in roots.items()
                       if root in action_of}
            skipped += sum(roots.values()) - sum(matched.values())
            total = sum(matched.values())
            if not total or len(menu) < 2:
                continue
            for root, n in sorted(matched.items()):
                observations.append((a, action_of[root],
                                     sorted(menu), n / total))
        return observations, skipped

    def fit(self, observations, profiles, prior):
        """Multinomial logit by gradient ascent, P(action) ~
        exp(W_c . delta) with W_c = global + offset_c: the global
        L2-shrunk toward the prior (ln-odds), the offsets toward
        zero — the prior is the belief, data moves each weight only
        where it has evidence, and countries with little data keep
        the prior. Returns ({country: {feature: ln-odds}}, pooled
        {feature: ln-odds})."""
        delta = lambda name, f: profiles.get(name, {}).get(f, 0)
        prior = {f: prior.get(f, 0.0) for f in self.FEATURES}
        countries = sorted({c for c, _, _, _ in observations})
        g = dict(prior)
        offsets = {c: dict.fromkeys(self.FEATURES, 0.0) for c in countries}
        volume = {c: max(sum(w for cc, _, _, w in observations if cc == c),
                         1.0) for c in countries}
        total = max(sum(w for _, _, _, w in observations), 1.0)

        for _ in range(self.ITERATIONS):
            grad_g = dict.fromkeys(self.FEATURES, 0.0)
            grad_o = {c: dict.fromkeys(self.FEATURES, 0.0) for c in countries}
            for c, chosen, menu, weight in observations:
                w = {f: g[f] + offsets[c][f] for f in self.FEATURES}
                score = [sum(w[f] * d for f, d in
                             profiles.get(m, {}).items())
                         for m in menu]
                top = max(score)         # softmax stability shift
                exps = [math.exp(s - top) for s in score]
                z = sum(exps)
                for f in self.FEATURES:
                    expected = sum(e * delta(m, f)
                                   for e, m in zip(exps, menu)) / z
                    push = weight * (delta(chosen, f) - expected)
                    grad_g[f] += push
                    grad_o[c][f] += push
            for f in self.FEATURES:
                g[f] += self.LEARNING_RATE * (
                    grad_g[f] / total - self.SHRINK * (g[f] - prior[f]))
            for c in countries:
                for f in self.FEATURES:
                    offsets[c][f] += self.LEARNING_RATE * (
                        grad_o[c][f] / volume[c]
                        - self.SHRINK * offsets[c][f])

        return ({c: {f: g[f] + o for f, o in offsets[c].items()}
                 for c in countries}, g)

    def estimate(self, task):
        """The estimation, on exactly the period and cast that ground
        the task: decode the grounding window's events
        (task.event_record, attached by ground()) against the
        window's classified state (the grounder's dyad_relations —
        the same verdict instrument, reading the same memoized
        aggregates) into model choices, and fit the logit shrunk
        toward PRIOR. The fitted ln-odds convert to surprise units
        (x SCALE), so the returned weights ({'default': the pooled
        profile, plus one entry per observed country}) attach
        straight to task.utility_record. task: the parsed UP problem
        whose lifted actions define the feature deltas — ground()
        hands over the very task it is grounding, so the choices are
        priced in the same domain that tells the story, from the
        very week it tells."""
        profiles = self.action_profiles(task)
        prior_ln = {f: w / self.SCALE for f, w in self.PRIOR.items()}
        observations, _ = self.decode_week(self.grounder.dyad_relations(),
                                           task.event_record)
        fitted, pooled = self.fit(observations, profiles, prior_ln)
        surprise = lambda ws: {f: round(w * self.SCALE) for f, w in ws.items()
                               if round(w * self.SCALE)}
        return {'default': surprise(pooled),
                **{c: surprise(ws) for c, ws in sorted(fitted.items())}}


class HistoryEstimator:
    """The archive as raw counts: base rates for the realism pricing,
    estimated from the panel's own history — everything downstream of
    these counts (smoothing, blending, the surprise weights) is the
    encodings' business, so this class only walks, classifies and
    counts.

    Walks N consecutive beat-windows (the grounder's `days` wide)
    ending at the grounding anchor, classifies each with the same
    verdict rules that set a task's opening state
    (window_relations — one classification path by construction), and
    counts each window FORWARD-conditionally against the next:

    - root base rates, {(root, level): k} with per-level totals
      {level: m}: on dyads standing at `level`, how often each CAMEO
      root was reported the FOLLOWING window — P(root next window |
      ladder level now), the prior realism.lp blends this week's
      record toward: the conditional admissibility floor.
      Domestic/solo events (which carry no dyad level) pool under
      the distinguished level 'any'.
    - the pair's own class record, {(a, b, root): k} DIRECTED with
      per-pair totals {(a, b): m} ((c, c) rows are the domestic
      pool), pooled across the walk WITH the anchor window included:
      how often this pair has ever been reported doing this kind of
      thing — realism.lp's pair-history gate, which prunes classes a
      well-reported pair's own record argues against (a directional
      realism the level rows cannot see).
    - the quiet share (q, w): of w dyad-windows, q saw no reported
      event the following window.
    - transition counts (task.transition_record's exact shape): each
      dyad's week-over-week ladder move, persistence included, pooled
      across dyads per from-level, plus the kept/lost/gained/none
      outcome of the verdict-visible symmetric ties (talks, partners).
      The quiet share and the transitions ride the task unread since
      the engine stopped pricing probability — kept for analysis.

    First walk fetches the archive into the day cache (network); the
    per-day aggregate cache makes every later walk instant."""

    TIES = ('talks', 'partners')

    def __init__(self, grounder, weeks=26):
        self.grounder = grounder
        self.weeks = weeks

    def windows(self):
        """(state, frequencies) per window, newest first — state is
        window_relations' verdict triple, frequencies the window's
        observed event counts."""
        g = self.grounder
        anchor0 = g.as_of or date.today()
        out = []
        for k in range(self.weeks):
            anchor = anchor0 - timedelta(days=g.days * k)
            out.append((g.window_relations(anchor),
                        g.window_frequencies(anchor, g.days)))
        return out

    def estimate(self):
        """(prior_record, transition_record) for the walk — raw
        integer counts; the prior_record roots/levels become the
        driver's dense rootPrior facts (the rest rides unread)."""
        g = self.grounder
        print(f'  estimating base rates from {self.weeks} windows '
              f'of {g.days} days...', file=sys.stderr)
        pairs = [tuple(sorted((a, b))) for i, a in enumerate(g.countries)
                 for b in g.countries[i + 1:]]
        windows = self.windows()

        roots = defaultdict(int)          # (root, level) -> k
        levels = defaultdict(int)         # level -> m (all-root volume)
        pair_roots = defaultdict(int)     # (a, b, root) -> k, DIRECTED —
        pair_vol = defaultdict(int)       # (a, b) -> m    the pair's own
                                          # class record ((c, c) rows are
                                          # the domestic pool)
        ladder = defaultdict(lambda: defaultdict(int))   # from -> to -> n
        ties = {rel: {'kept': 0, 'lost': 0, 'gained': 0, 'none': 0}
                for rel in self.TIES}
        quiet, total = 0, 0

        for later, earlier in zip(windows, windows[1:]):
            (ladder_l, talks_l, partners_l), freq = later
            ladder_e, talks_e, partners_e = earlier[0]
            tie_now = {'talks': set(map(tuple, talks_e)),
                       'partners': set(map(tuple, partners_e))}
            tie_next = {'talks': set(map(tuple, talks_l)),
                        'partners': set(map(tuple, partners_l))}
            by_pair = defaultdict(dict)
            domestic = defaultdict(dict)
            for (a, b, root), n in freq.items():
                pair_roots[(a, b, root)] += n     # directed, current
                pair_vol[(a, b)] += n             # window included
                if a == b:
                    domestic[a][root] = domestic[a].get(root, 0) + n
                else:
                    p = tuple(sorted((a, b)))
                    by_pair[p][root] = by_pair[p].get(root, 0) + n

            for p in pairs:
                level = ladder_e.get(p, 'neutral')
                reported = by_pair.get(p, {})
                for root, n in reported.items():
                    roots[(root, level)] += n
                    levels[level] += n
                total += 1
                if not reported:
                    quiet += 1
                ladder[level][ladder_l.get(p, 'neutral')] += 1
                for rel in self.TIES:
                    now, nxt = p in tie_now[rel], p in tie_next[rel]
                    outcome = ('kept' if now and nxt else 'lost' if now
                               else 'gained' if nxt else 'none')
                    ties[rel][outcome] += 1
            for c in g.countries:
                for root, n in domestic.get(c, {}).items():
                    roots[(root, 'any')] += n
                    levels['any'] += n

        prior_record = {'roots': dict(roots), 'levels': dict(levels),
                        'pair_roots': dict(pair_roots),
                        'pair_volume': dict(pair_vol),
                        'quiet': (quiet, total)}
        transition_record = {
            'ladder': {frm: dict(row) for frm, row in sorted(ladder.items())},
            'ties': ties}
        return prior_record, transition_record
