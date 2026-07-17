"""Ground a cameo world in real GDELT event data.

Downloads the GDELT 1.0 daily event exports for a lookback window,
aggregates the dyadic events between the chosen countries, maps each pair
onto the domain's escalation ladder, and populates the init state of an
empty task parsed from the domain PDDL text — so the planner generates
diverse futures from the world as currently reported.

Usage, from code:

  task = GdeltGrounder(countries, days=7,
                       as_of="2026-07-09").ground(domain_path)

Status thresholds were calibrated on the week of 2026-06-23..07-06
(mean Goldstein / QuadClass-4 share, symmetric per pair):
  RUS-UKR -3.75/.42 and ISR-PSE -2.14/.35 -> in-conflict
  IND-PAK -1.34/.25                       -> hostile
  CHN-TWN +0.14 (q3 .22), RUS-USA +0.04   -> tense
  CAN-USA +1.87/.08                       -> cooperative
  CHN-USA +1.22/.10                       -> neutral
  POL-USA +0.08/.25 (wk of 07-09)         -> tense, NOT hostile: the q4
                                             route needs non-positive tone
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
                         consult share (CAMEO root 04) clears TALKS_SHARE
  one population group per country; (discontent ...) where protest events
                         (root 14) reach PROTEST_SHARE of the country's
                         event volume and at least PROTEST_MIN events
  (mobilized c)          for countries currently party to an in-conflict
                         dyad: whoever is at war is on a war footing

Country objects are named by full country name (USA -> united-states,
see COUNTRY_NAMES), so timelines and briefs read naturally.
"""

import csv
import io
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
COL_ROOT, COL_QUAD, COL_GOLDSTEIN = 28, 29, 30


class GdeltGrounder:
    """One grounding request: countries and a lookback window in, a
    populated unified-planning task out. The thresholds and curated
    trait tables are class attributes, so a variant analysis (say, a
    Taiwan-strait grounding that treats CHN as revisionist) is a
    subclass overriding a table, not a copy of the module."""

    GDELT_URL = "http://data.gdeltproject.org/events/{day}.export.CSV.zip"
    CACHE_DIR = Path(__file__).resolve().parent / "gdelt-cache"

    MIN_DYAD_EVENTS = 25     # thinner dyads re-read a longer window
    THIN_LOOKBACK_FACTOR = 4  # ...this many times the days window; only
                              # dyads still thin THERE default to neutral.
                              # A pair that merely went quiet this week
                              # keeps its standing level instead of
                              # flapping to neutral and back (1 = off)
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
    
    EMPTY_TASK_STR = "(define (problem cameo-real)\n (:domain cameo-toy)\n (:objects )\n (:init )\n (:goal (and ))\n)"

    def __init__(self, countries, days=7, as_of=None):
        """countries: CAMEO/ISO-3 codes or full names, either form.
        as_of: ISO date (or datetime.date) anchoring the lookback window
        (default: today) — makes calibration and regeneration runs
        reproducible from the cache."""
        self.countries = [self.to_code(c) for c in countries]
        self.days = days
        self.as_of = date.fromisoformat(as_of) if isinstance(as_of, str) else as_of

    @classmethod
    def windows(cls, countries, weeks, days=7, as_of=None):
        """Yield (window_end, grounder) for `weeks` consecutive windows
        tiling back from as_of (default: today), oldest first — the
        shared walking loop of every multi-window consumer (the
        transition and utility estimators; the backtest walks
        anchor/holdout pairs of its own). Each grounder is one
        window's instrument; nothing downloads until it is read."""
        end = (date.fromisoformat(as_of) if isinstance(as_of, str)
               else (as_of or date.today()))
        for k in range(weeks, 0, -1):
            day = end - timedelta(days=days * (k - 1))
            yield day, cls(countries, days=days, as_of=day)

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
        """The task object name for a country code."""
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
        """The q4 route into 'hostile' needs the tone to agree (non-positive
        mean Goldstein): a burst of material-conflict codes on an otherwise
        positive dyad is a news artifact, not hostility (POL-USA hit
        +0.08/q4 .25 on the week of 2026-07-09 and must read tense, not
        hostile). Tone alone still suffices — verbal-conflict-heavy dyads
        with negative tone are hostile even with few quad-4 events."""
        if q4_share >= 0.30 and mean_gold <= -1.5:
            return "in-conflict"
        if mean_gold <= -0.5 or (q4_share >= 0.20 and mean_gold <= 0):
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

    def _aggregate(self, days=None):
        """Per symmetric pair: event count, mean Goldstein, quad-3/4 shares,
        consult (root 04) count. Per country: within-country protest (root
        14) event count and total event volume as actor (for share
        normalization). days overrides the instance window (the thin-dyad
        re-read)."""
        days = self.days if days is None else days
        wanted = set(self.countries)
        today = self.as_of or date.today()
        publish_days = [(today - timedelta(days=i)).strftime("%Y%m%d")
                        for i in range(1, days + 1)]
        # daily files also carry re-mentions of older events; keep the window tight
        min_event_date = int((today - timedelta(days=2 * days)).strftime("%Y%m%d"))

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

    def event_frequencies(self):
        """Observed event counts over the grounding window, for scenario
        probability scoring (Scenario.probability):
        {(actor, target, cameo_root): count}, ISO-3 codes. Domestic
        events (target = self or empty) key as (a, a, root). Unlike
        _aggregate's state estimation this asks how often an event class
        OCCURRED, so the event-date filter is the window itself —
        re-mentions of older events do not count."""
        wanted = set(self.countries)
        today = self.as_of or date.today()
        publish_days = [(today - timedelta(days=i)).strftime("%Y%m%d")
                        for i in range(1, self.days + 1)]
        min_event_date = int((today - timedelta(days=self.days)).strftime("%Y%m%d"))

        counts = defaultdict(int)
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
                    if a not in wanted:
                        continue
                    if b in (a, ""):
                        b = a
                    elif b not in wanted:
                        continue
                    counts[(a, b, row[COL_ROOT])] += 1
                except (IndexError, ValueError):
                    continue
        return dict(counts)

    # --- task assembly ----------------------------------------------------

    def _classify_dyads(self, dyads):
        """The window's dyadic verdicts from aggregated stats: the
        security-ladder level per pair ('cooperative' folds to
        neutral), the talks pairs, and the partners pairs (the curated
        trade table plus every 'cooperative' verdict)."""
        countries = self.countries

        # the thin-dyad re-read: dyads too thin to classify this week
        # get one longer look before defaulting to neutral — a pair
        # that merely went quiet keeps its standing level
        pairs = [tuple(sorted((a, b))) for i, a in enumerate(countries)
                 for b in countries[i + 1:]]
        long_dyads = None
        if self.THIN_LOOKBACK_FACTOR > 1 and any(
                dyads.get(p, [0])[0] < self.MIN_DYAD_EVENTS for p in pairs):
            long_dyads, _, _ = self._aggregate(
                days=self.days * self.THIN_LOOKBACK_FACTOR)

        statuses, talks = {}, []
        for i, a in enumerate(countries):
            for b in countries[i + 1:]:
                stats = dyads.get(tuple(sorted((a, b))), [0, 0.0, 0, 0, 0])
                if stats[0] < self.MIN_DYAD_EVENTS and long_dyads is not None:
                    stats = long_dyads.get(tuple(sorted((a, b))), stats)
                n, gold_sum, q3, q4, c04 = stats
                if n < self.MIN_DYAD_EVENTS:
                    statuses[(a, b)] = "neutral"
                    continue
                status = self.classify(gold_sum / n, q3 / n, q4 / n)
                statuses[(a, b)] = status
                # channels: only meaningful (and only read by the domain's
                # de-escalation actions) on tense-or-worse dyads
                if (status in ("tense", "hostile", "in-conflict")
                        and c04 / n >= self.TALKS_SHARE):
                    talks.append((a, b))

        # two-track split: a 'cooperative' event verdict is a partnership
        # signal, not a security level — it joins the curated trade table
        # on the partners tie and folds to neutral on the ladder
        cset = set(countries)
        partner_pairs = sorted({tuple(sorted(p)) for p in self.TRADE_PARTNERS
                                if p <= cset}
                               | {tuple(sorted(pair)) for pair, s in statuses.items()
                                  if s == "cooperative"})
        ladder = {pair: ("neutral" if s == "cooperative" else s)
                  for pair, s in statuses.items()}
        return ladder, talks, partner_pairs

    def dyad_relations(self):
        """Classify the window without building a task: (ladder levels
        per pair, talks pairs, partners pairs) — the same dyadic state
        ground() writes into a task's opening state. This is the
        transition estimator's instrument (transition_stats.py), so
        estimated frequencies and grounded tasks agree by
        construction."""
        dyads, _, _ = self._aggregate()
        return self._classify_dyads(dyads)

    def ground(self, domain, name="cameo-real"):
        """Parse the domain PDDL file into an empty task, populate its
        init state from the GDELT window and the trait tables, and
        attach task.event_record (the observed event counts, from
        event_frequencies()) — the surprise weights the generator's
        objective and floor are compiled from. Returns the task."""
        countries = self.countries
        dyads, protests, actor_events = self._aggregate()
        ladder, talks, partner_pairs = self._classify_dyads(dyads)

        unrest = sorted(c for c in countries
                        if protests.get(c, 0) >= self.PROTEST_MIN
                        and protests.get(c, 0) / max(actor_events.get(c, 0), 1)
                            >= self.PROTEST_SHARE)

        cset    = set(countries)
        majors  = sorted(cset & self.MAJOR_POWERS)
        revis   = sorted(cset & self.REVISIONIST)
        adj     = sorted(tuple(sorted(p)) for p in self.ADJACENT if p <= cset)
        allies  = sorted(tuple(sorted(p)) for p in self.ALLIED if p <= cset)
        sancs   = sorted((s, t) for s, t in self.SANCTIONS if s in cset and t in cset)
        econ    = {c: self.economy(c) for c in countries}
        at_war  = sorted({c for pair, s in ladder.items()
                          if s == "in-conflict" for c in pair})
        # dependence asymmetry: directed, curated-only — the event stream
        # has no notion of who needs whom more
        deps = sorted((a, b) for a, b in self.DEPENDENT
                      if a in cset and b in cset)

        task = PDDLReader().parse_problem_string(open(domain, 'r').read(), None)
        task.name = name
        country_t, group_t = task.user_type("country"), task.user_type("group")
        objs = {c: Object(self.pddl_name(c), country_t) for c in countries}
        pops = {c: Object(self.pddl_name(c) + "-pop", group_t) for c in countries}
        task.add_objects(list(objs.values()) + list(pops.values()))

        def hold(fluent, *cs):
            task.set_initial_value(task.fluent(fluent)(*(objs[c] for c in cs)), True)

        for (a, b), status in ladder.items():
            hold(status, a, b)
            hold(status, b, a)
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
        for a, b in partner_pairs:
            hold("partners", a, b)
            hold("partners", b, a)
        for a, b in deps:
            hold("dependent", a, b)
        for s, t in sancs:
            hold("sanctions", s, t)
        for a, b in talks:
            hold("talks", a, b)
            hold("talks", b, a)
        # whoever is at war has forces massed: nationally (unary
        # mobilized, v9 and earlier) or per in-conflict front (directed,
        # v10) — branch on the parsed domain's fluent arity
        if len(task.fluent("mobilized").signature) == 1:
            for c in at_war:
                hold("mobilized", c)
        else:
            for (a, b), s in ladder.items():
                if s == "in-conflict":
                    hold("mobilized", a, b)
                    hold("mobilized", b, a)
        for c in countries:
            task.set_initial_value(task.fluent("economy")(objs[c]), econ[c])
            task.set_initial_value(
                task.fluent("population-of")(pops[c], objs[c]), True)
        for c in unrest:
            task.set_initial_value(
                task.fluent("discontent")(pops[c], objs[c]), True)
        task.event_record = self.event_frequencies()
        return task
