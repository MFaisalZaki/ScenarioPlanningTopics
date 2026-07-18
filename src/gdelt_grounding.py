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
the encoding prices beats by) and, with include_utilities=True,
learns and attaches task.utility_record — UtilityEstimator (below)
infers each country's weights from its observed choices in the
grounding window itself (revealed preference, shrunk toward an
analyst prior), using the grounder's own classifier instruments;
everything feeds the solver directly, no file in between.

The classification judgment itself lives in encodings/grounding.lp,
as pure ASP rules over the window's raw integer aggregates
(task.dyad_record, attached here): the DYNAMIC opening state —
ladder levels, talks, cooperative partnerships, discontent, war
footings — is derived inside the main solve, and the driver copies
it back onto the UP task after grounding so validation and
narration see the same world; all thresholds, and the week they
were calibrated on, are documented there. Python only downloads,
aggregates, writes the curated traits and transcribes (plus the
thin-dyad re-read decision, which triggers I/O).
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
                         threshold (grounding.lp)
  one population group per country; (discontent ...) where protest events
                         (root 14) clear the protest share and floor
                         (grounding.lp) of the country's event volume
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

import clingo
from unified_planning.io import PDDLReader
from unified_planning.model import Object

# GDELT 1.0 daily export, 0-based column indices
COL_SQLDATE, COL_A1_COUNTRY, COL_A2_COUNTRY = 1, 7, 17
COL_ROOT, COL_QUAD, COL_GOLDSTEIN = 28, 29, 30


class GdeltGrounder:
    """One grounding request: countries and a lookback window in, a
    populated unified-planning task out. The curated trait tables are
    class attributes, so a variant analysis (say, a Taiwan-strait
    grounding that treats CHN as revisionist) is a subclass
    overriding a table, not a copy of the module; the classification
    thresholds are grounding.lp's rules."""

    GDELT_URL = "http://data.gdeltproject.org/events/{day}.export.CSV.zip"
    CACHE_DIR = Path(__file__).resolve().parent / "gdelt-cache"
    GROUNDING_LP = (Path(__file__).resolve().parent
                    / "encodings" / "grounding.lp")

    MIN_DYAD_EVENTS = 25     # thinner dyads re-read a longer window (the
                             # fetch trigger; rides task.dyad_record into
                             # grounding.lp as the classification gate, so
                             # one source of truth)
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

    def __init__(self, countries, days=7, as_of=None):
        """countries: CAMEO/ISO-3 codes or full names, either form.
        as_of: ISO date (or datetime.date) anchoring the lookback window
        (default: today) — makes calibration and regeneration runs
        reproducible from the cache."""
        self.countries = [self.to_code(c) for c in countries]
        self.days = days
        self.as_of = date.fromisoformat(as_of) if isinstance(as_of, str) else as_of
        self._aggregated = {}    # one parse per window width: ground()
                                 # and the estimator share the aggregates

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
        re-read). Memoized per width — the window is fixed, so one
        parse serves ground() and the utilities estimation alike."""
        days = self.days if days is None else days
        if days in self._aggregated:
            return self._aggregated[days]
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
        self._aggregated[days] = (dyads, protests, actor_events)
        return self._aggregated[days]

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

    # --- window classification (the same rules that ground tasks) ----------

    def dyad_relations(self):
        """Classify the window without building a task: (ladder levels
        per pair, talks pairs, partners pairs), ISO-keyed, levels
        dash-spelled — the same verdict rules (encodings/grounding.lp)
        that set a grounded task's opening state, run standalone over
        this window's aggregates, so estimates and grounded tasks
        agree by construction. Includes the thin-dyad re-read, and the
        curated trade table on the partners side (a grounded task gets
        those as task facts)."""
        dyads, _, _ = self._aggregate()
        pairs = [tuple(sorted((a, b))) for i, a in enumerate(self.countries)
                 for b in self.countries[i + 1:]]
        long_dyads = {}
        if self.THIN_LOOKBACK_FACTOR > 1 and any(
                dyads.get(p, [0])[0] < self.MIN_DYAD_EVENTS for p in pairs):
            long_dyads, _, _ = self._aggregate(
                days=self.days * self.THIN_LOOKBACK_FACTOR)

        lines = [f'country(constant("{c}")).' for c in self.countries]
        lines.append(f'minDyadEvents({self.MIN_DYAD_EVENTS}).')
        for pred, table in (('dyadStat', dyads), ('dyadStatLong', long_dyads)):
            lines += [f'{pred}(constant("{a}"), constant("{b}"), '
                      f'{n}, {round(g * 100)}, {q3}, {q4}, {c04}).'
                      for (a, b), (n, g, q3, q4, c04) in sorted(table.items())]

        ctl = clingo.Control(['--warn=no-atom-undefined'])
        ctl.load(str(self.GROUNDING_LP))
        ctl.add('base', [], '\n'.join(lines))
        ctl.ground([('base', [])])
        sa = ctl.symbolic_atoms
        code = lambda t: t.arguments[0].string
        ladder = {(code(s.symbol.arguments[0]), code(s.symbol.arguments[1])):
                  s.symbol.arguments[2].string.replace('_', '-')
                  for s in sa.by_signature('level', 3)}
        talks = sorted((code(s.symbol.arguments[0]),
                        code(s.symbol.arguments[1]))
                       for s in sa.by_signature('talksTie', 2))
        cset = set(self.countries)
        partners = sorted({tuple(sorted(p)) for p in self.TRADE_PARTNERS
                           if p <= cset}
                          | {(code(s.symbol.arguments[0]),
                              code(s.symbol.arguments[1]))
                             for s in sa.by_signature('coopPartner', 2)})
        return ladder, talks, partners

    # --- task assembly ----------------------------------------------------

    def ground(self, domain, include_utilities=False):
        """Parse the domain PDDL file into an empty task (named for
        the window: cameo-<as_of>), write the CURATED opening state
        (the trait tables plus economies and populations — what the
        event stream cannot see), and attach the raw records:
        task.event_record (observed event counts, from
        event_frequencies()) and task.dyad_record (the window's
        dyad/protest aggregates — grounding.lp derives the dynamic
        opening state from them inside the solve; the driver copies
        it back onto the task). include_utilities: learn each
        country's utility weights from its observed choices in this
        very window (UtilityEstimator, revealed preference) and
        attach them as task.utility_record, keyed by task object
        name and solver-ready; off by default. Returns the task."""
        countries = self.countries
        dyads, protests, actor_events = self._aggregate()

        # the thin-dyad re-read (kept in Python: it triggers I/O):
        # dyads too thin to classify this week get one longer look
        # before grounding.lp defaults them to neutral — a pair that
        # merely went quiet keeps its standing level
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
        # the curated trade table only: partnerships earned by a
        # 'cooperative' event verdict are grounding.lp's to derive
        for a, b in sorted(tuple(sorted(p)) for p in self.TRADE_PARTNERS
                           if p <= cset):
            hold("partners", a, b)
            hold("partners", b, a)
        for a, b in deps:
            hold("dependent", a, b)
        for s, t in sancs:
            hold("sanctions", s, t)
        for c in countries:
            task.set_initial_value(task.fluent("economy")(objs[c]), econ[c])
            task.set_initial_value(
                task.fluent("population-of")(pops[c], objs[c]), True)
        task.event_record = self.event_frequencies()
        # everything the dynamic opening state derives from, raw —
        # ladder levels, talks, cooperative partnerships, discontent
        # and war footings are grounding.lp rules over these
        task.dyad_record = {
            'min_events': self.MIN_DYAD_EVENTS,
            'stats': {p: (n, round(g * 100), q3, q4, c04)
                      for p, (n, g, q3, q4, c04) in sorted(dyads.items())},
            'long': {p: (n, round(g * 100), q3, q4, c04)
                     for p, (n, g, q3, q4, c04) in sorted(long_dyads.items())},
            'protests': dict(sorted(protests.items())),
            'volume': dict(sorted(actor_events.items()))}
        if include_utilities:
            record = UtilityEstimator(self).estimate(task)
            task.utility_record = {
                k if k == 'default' else self.pddl_name(self.to_code(k)): v
                for k, v in record.items()}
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
            menu['threaten'] = '13'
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
        the same grounding.lp instrument, reading the same memoized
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
