"""Ground an outbreak world in real OxCGRT, case-series and WHO data.

Downloads the Oxford COVID-19 Government Response Tracker's national
policy panel, a JHU-style confirmed-case series and WHO's Disease
Outbreak News for a panel of countries as of a chosen date, classifies
each country onto the domain's three ladders and each pair onto the
corridor graph, and writes all of it into the init state of a task parsed
from the domain PDDL — so the solver starts from a finished board and
validation and narration see the same world by construction.

Usage, from code:

    task = OutbreakGrounder(['VN', 'TH', 'SG', 'GB'],
                            as_of='2020-03-15').ground(domain_path, DOCTRINE)

THE CLOCK. A case series is daily and OxCGRT is daily, so unlike
macrofin's quarters this grounder's parameter is a DATE. It is still not
"now": the policy tracker's national series runs 2020-01-01 to
2022-12-31, and both it and the case series are revised in place. So
`as_of='2020-03-15'` reads the panel as it stood then, and that is what
makes the topic backtestable — build the board from data through T,
generate, then ask whether what actually happened after T was admissible
under the same family gates. A live feed would not help with that; a
vintage-correct one is what the experiment requires.

WHAT IS FETCHED, AND WHAT MUST BE VENDORED

Three sources are fetched over plain HTTP and cached (`data-cache/`), so
a re-run is network-free:

    OxCGRT compact national panel      the standing measures, the border
    (~44 MB, one download)             ladder, and the novelty family's
                                       base rates
    JHU CSSE confirmed cases,          the epidemic ladder, the capacity
    global time series (~2 MB)         ladder, the burden score
    WHO Disease Outbreak News          which pathogen, and where it came
    (the who.int news API)             from

...plus four World Bank indicators (population, hospital beds, health
expenditure per capita) for the per-capita denominators.

ONE SOURCE CANNOT BE FETCHED, and this is a property of the source rather
than of this code. ProMED-mail and HealthMap were the obvious event-signal
feeds for this topic and both have closed their public interfaces:
ProMED's RSS now returns the site's front end and its posts sit behind a
subscription, and HealthMap's API is no longer open. They are read from
`data/promed.csv` if someone has put them there, in the small CSV schema
documented in `data/README.md`, and the grounder says plainly what it
lost when they are absent:

    without ProMED/HealthMap   the only event signal is WHO's own DON
                               feed, which is slower and names fewer
                               countries, so a board may open `clear`
                               where an informal source already knew
                               otherwise

THE CLASSIFICATION JUDGMENT LIVES IN THIS CLASS — pure comparisons on
published levels, every threshold named, sourced where it has a source,
and marked as a first guess where it does not. WHO's transmission
classification is a JUDGEMENT rather than a set of cut-offs, so the
numbers that stand in for it here are first guesses by construction, and
saying so is more useful than dressing them up.

ON TOP OF THE DATA, curated tables supply what no series states in
machine-readable form (modelling knobs, not measurements — edit them in
place or override them in a subclass):

    SUPPLIERS    who manufactures countermeasures at scale
    REGION       the WHO region, which stands in for a health partnership
    CORRIDORS    read from data/corridors.csv if present; otherwise every
                 pair on the panel is treated as linked

Country objects are named by full country name (VN -> viet-nam), matching
the topic's spelling.
"""

import csv
import io
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from math import log
from pathlib import Path

from unified_planning.model import Object


class OutbreakGrounder:

    CACHE_DIR = Path(__file__).resolve().parent / 'data-cache'
    DATA_DIR = Path(__file__).resolve().parent / 'data'

    OXCGRT = ('https://raw.githubusercontent.com/OxCGRT/covid-policy-dataset/'
              'main/data/OxCGRT_compact_national_v1.csv')
    JHU = ('https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/'
           'csse_covid_19_data/csse_covid_19_time_series/'
           'time_series_covid19_confirmed_global.csv')
    # the DON feed, newest first, one page at a time.
    #
    # `$select` is not an optimisation, it is what makes this source
    # usable: every item carries the full HTML body of its bulletin, so
    # a page of 100 is ~3 MB unselected and ~10 KB with it. `$top` is
    # capped at 100 server-side (anything larger 400s), and `$filter` on
    # the publication date returns 200 with results that ignore the sort
    # order, so the walk back to an old as-of date is done with `$skip`
    # rather than trusted to the server.
    WHO_DON = ('https://www.who.int/api/news/diseaseoutbreaknews'
               '?sf_provider=dynamicProvider372&sf_culture=en'
               '&%24select=Title,PublicationDate'
               '&%24orderby=PublicationDateAndTime%20desc'
               '&%24top={page}&%24skip={skip}')
    DON_PAGE = 100
    #: how far back to walk, in pages of 100. The walk stops when a whole
    #: page lies on or before the as-of date -- WHOLE page, not its
    #: oldest item, because `$skip` over this feed is not a stable total
    #: order: consecutive pages observably overlap by a year or more, so
    #: one item slipping past the date proves nothing about the rest.
    DON_PAGES = 12
    #: how recent a bulletin must be, in days, to say anything about the
    #: board. Six months: long enough to catch the outbreak a board is
    #: about, short enough that a three-year-old plague bulletin cannot
    #: name the pathogen of a panel it has nothing to do with.
    DON_RECENCY = 180
    WORLD_BANK = ('https://api.worldbank.org/v2/country/{codes}/indicator/'
                  '{indicator}?format=json&per_page=20000&date={y0}:{y1}')
    UA = {'User-Agent': 'Mozilla/5.0 (polyscene outbreak grounder)'}

    # ------------------------------------------------------------------
    # THE CLASSIFIER'S THRESHOLDS.
    #
    # None of these has a published source, and that is not an oversight:
    # WHO's transmission classification (no cases / sporadic imported
    # cases / clusters of cases / community transmission) is defined as a
    # country's own epidemiological ASSESSMENT, not as a set of cut-offs,
    # so any numeric stand-in for it is a first guess by construction.
    # They are named and grouped here so that calibrating them is a
    # matter of editing one block — which is the roadmap's calibration
    # item, and the campaign is what generates the data for it.
    # ------------------------------------------------------------------

    #: the window new cases are counted over, in days. Fourteen: two
    #: serial intervals for a respiratory pathogen, and the window WHO's
    #: own situation reports used.
    WINDOW = 14

    #: new confirmed cases per million over the window, banding the
    #: epidemic ladder. FIRST GUESS, all three.
    IMPORTED_MAX = 1.0    # below this, what there is arrived from elsewhere
    CLUSTER_MAX = 25.0    # below this, it is clusters rather than community

    #: ...and the case pressure, per million per window and scaled by
    #: hospital beds per 1,000, banding the health-system ladder. FIRST
    #: GUESS. Scaling by beds is the part worth defending: the same
    #: incidence is a different event in a country with two beds per
    #: thousand and one with eight.
    STRAIN_PRESSURE = 60.0
    OVERWHELM_PRESSURE = 300.0
    BEDS_FLOOR = 0.5      # below this the ratio stops meaning anything

    #: the growth ratio (last 7 days over the 7 before) above which the
    #: outbreak counts as accelerating, for the burden score. FIRST GUESS.
    GROWTH = 1.5

    #: how far back a country must have had cases, having none now, to
    #: read as having contained it rather than never having had it.
    CONTAINED_LOOKBACK = 60

    #: current health expenditure per capita, USD, converted to the
    #: domain's stockpile. FIRST GUESS — a point is meant to read as "one
    #: more costly response affordable", not as a dollar amount.
    #:
    #: LOG, NOT LINEAR, and the difference is not cosmetic. Health
    #: spending per head runs from about $20 to about $12,000 across the
    #: countries this panel can contain; a linear band put everything
    #: below $500 on 1, which is under `response-floor`, so on a linear
    #: scale a low-income country could not scale testing, trace a
    #: contact or mount any response at all. That is not a finding about
    #: the world, it is an artefact of the scale — and it would have made
    #: every telling about such a country a story in which it waits for
    #: somebody else. The floor of 2 is what guarantees the same thing
    #: structurally: every country can always afford one operation.
    STOCKPILE_BASE_USD = 20.0    # the bottom of the observed range
    STOCKPILE_PER_DECADE = 3.0   # points per tenfold increase in spending
    STOCKPILE_MIN, STOCKPILE_MAX = 2, 10

    #: OxCGRT ordinal levels at or above which a measure reads as
    #: standing. SOURCED, in the sense that each is the level the
    #: codebook describes as a requirement rather than a recommendation.
    MEASURE_LEVELS = {
        'schools-closed':    ('C1M_School closing', 2),
        'workplaces-closed': ('C2M_Workplace closing', 2),
        'stay-at-home':      ('C6M_Stay at home requirements', 2),
        'masks-required':    ('H6M_Facial Coverings', 2),
        'testing':           ('H2_Testing policy', 2),
        'tracing':           ('H3_Contact tracing', 1),
        'vaccinated':        ('H7_Vaccination policy', 1),
    }
    #: gatherings are two indicators and either one standing is enough
    GATHERING_LEVELS = (('C3M_Cancel public events', 2),
                        ('C4M_Restrictions on gatherings', 3))

    #: [OxCGRT C8] international travel controls, 0-4, onto the domain's
    #: four-rung border ladder. The collapse is 2 and 3 (quarantine
    #: arrivals / ban arrivals from some regions) into one `restricted`
    #: rung, because the domain distinguishes what the story needs to
    #: distinguish and not what the codebook does.
    #:
    #: NOTE THE MISMATCH, because it matters. C8 is ONE NATIONAL LEVEL,
    #: not a matrix; the domain models a bilateral posture. So a
    #: country's level is applied to every corridor it has, which
    #: overstates how uniform border policy is — the 2020 record is full
    #: of countries that closed one border and not another. A bilateral
    #: series is what would fix it and there is not a free one.
    BORDER_RUNGS = {0: 'border-open', 1: 'screening', 2: 'restricted',
                    3: 'restricted', 4: 'sealed'}

    # ------------------------------------------------------------------
    # CURATED TABLES — what the series structurally cannot say.
    # ------------------------------------------------------------------

    #: countries that manufacture tests, PPE or vaccines at a scale
    #: others depend on. `withhold-supplies` needs one, and that is what
    #: makes an export control a move somebody can make. EDITORIAL.
    SUPPLIERS = {'US', 'CN', 'IN', 'DE', 'BE', 'GB', 'KR', 'JP', 'CH', 'NL'}

    #: ISO-2 -> (spelling, ISO-3, name in the JHU series, WHO region).
    #: The WHO region stands in for a standing health partnership: the
    #: regional office is the channel bilateral outbreak support actually
    #: runs through, which makes it a defensible proxy rather than an
    #: invented one. Only the panel needs an entry.
    COUNTRIES = {
        'AR': ('argentina', 'ARG', 'Argentina', 'AMR'),
        'AU': ('australia', 'AUS', 'Australia', 'WPR'),
        'BE': ('belgium', 'BEL', 'Belgium', 'EUR'),
        'BR': ('brazil', 'BRA', 'Brazil', 'AMR'),
        'CA': ('canada', 'CAN', 'Canada', 'AMR'),
        'CD': ('drc', 'COD', 'Congo (Kinshasa)', 'AFR'),
        'CH': ('switzerland', 'CHE', 'Switzerland', 'EUR'),
        'CN': ('china', 'CHN', 'China', 'WPR'),
        'DE': ('germany', 'DEU', 'Germany', 'EUR'),
        'EG': ('egypt', 'EGY', 'Egypt', 'EMR'),
        'ES': ('spain', 'ESP', 'Spain', 'EUR'),
        'ET': ('ethiopia', 'ETH', 'Ethiopia', 'AFR'),
        'FR': ('france', 'FRA', 'France', 'EUR'),
        'GB': ('united-kingdom', 'GBR', 'United Kingdom', 'EUR'),
        'GH': ('ghana', 'GHA', 'Ghana', 'AFR'),
        'GN': ('guinea', 'GIN', 'Guinea', 'AFR'),
        'ID': ('indonesia', 'IDN', 'Indonesia', 'SEAR'),
        'IN': ('india', 'IND', 'India', 'SEAR'),
        'IR': ('iran', 'IRN', 'Iran', 'EMR'),
        'IT': ('italy', 'ITA', 'Italy', 'EUR'),
        'JP': ('japan', 'JPN', 'Japan', 'WPR'),
        'KE': ('kenya', 'KEN', 'Kenya', 'AFR'),
        'KR': ('korea', 'KOR', 'Korea, South', 'WPR'),
        'LR': ('liberia', 'LBR', 'Liberia', 'AFR'),
        'MX': ('mexico', 'MEX', 'Mexico', 'AMR'),
        'MY': ('malaysia', 'MYS', 'Malaysia', 'WPR'),
        'NG': ('nigeria', 'NGA', 'Nigeria', 'AFR'),
        'NL': ('netherlands', 'NLD', 'Netherlands', 'EUR'),
        'NZ': ('new-zealand', 'NZL', 'New Zealand', 'WPR'),
        'PH': ('philippines', 'PHL', 'Philippines', 'WPR'),
        'PK': ('pakistan', 'PAK', 'Pakistan', 'EMR'),
        'RU': ('russia', 'RUS', 'Russia', 'EUR'),
        'SA': ('saudi-arabia', 'SAU', 'Saudi Arabia', 'EMR'),
        'SG': ('singapore', 'SGP', 'Singapore', 'WPR'),
        'SL': ('sierra-leone', 'SLE', 'Sierra Leone', 'AFR'),
        'TH': ('thailand', 'THA', 'Thailand', 'SEAR'),
        'TR': ('turkey', 'TUR', 'Turkey', 'EUR'),
        'TZ': ('tanzania', 'TZA', 'Tanzania', 'AFR'),
        'UG': ('uganda', 'UGA', 'Uganda', 'AFR'),
        'US': ('united-states', 'USA', 'US', 'AMR'),
        'VN': ('viet-nam', 'VNM', 'Vietnam', 'WPR'),
        'ZA': ('south-africa', 'ZAF', 'South Africa', 'AFR'),
    }

    #: the OxCGRT indicator transitions that ARE each action class, for
    #: the novelty family's base rates. An indicator stepping up is the
    #: tightening class and stepping down the loosening one; classes not
    #: in this map keep the hand-calibrated weight in `tables.py`, which
    #: is every class the policy tracker does not record — the pathogen's
    #: own register, the bilateral aid, and the IHR instruments.
    RATE_INDICATORS = {
        'C1M_School closing':               ('close-schools', 'reopen-schools'),
        'C2M_Workplace closing':            ('close-workplaces', 'reopen-workplaces'),
        'C4M_Restrictions on gatherings':   ('ban-gatherings', 'allow-gatherings'),
        'C6M_Stay at home requirements':    ('order-stay-at-home', 'lift-stay-at-home'),
        'H6M_Facial Coverings':             ('mandate-masks', 'lift-masks'),
        'H2_Testing policy':                ('scale-testing', 'stand-down-surveillance'),
        'H3_Contact tracing':               ('trace-contacts', None),
        'C8EV_International travel controls': ('screen-arrivals', 'resume-travel'),
    }

    # the non-country principals every board carries
    INSTITUTIONS = ('who',)

    def __init__(self, countries, as_of='2020-03-15', disease=None, quiet=False):
        """`countries` is the panel as ISO-2 codes; `as_of` is the date
        the board is read at, `YYYY-MM-DD`, which pins the run
        historically and makes it reproducible from the cache."""
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', as_of):
            raise ValueError(f'as_of must look like 2020-03-15, got {as_of!r}')
        self.panel = [c.upper() for c in countries]
        self.as_of = as_of
        self.day = date.fromisoformat(as_of)
        self.disease = disease
        self.quiet = quiet
        self._notes = []
        unknown = [c for c in self.panel if c not in self.COUNTRIES]
        if unknown:
            raise ValueError(
                f'no entry for {unknown} in OutbreakGrounder.COUNTRIES — add '
                f'the (spelling, ISO-3, JHU name, WHO region) row, since the '
                f'three sources spell countries three different ways')

    # --- naming -----------------------------------------------------------

    def pddl_name(self, code):
        return self.COUNTRIES[code][0]

    def note(self, msg):
        """Something the reader of a board should know about how it was
        made — a series that was missing, a source that could not be
        fetched. Collected and printed once, not buried."""
        self._notes.append(msg)
        if not self.quiet:
            print(f'  [outbreak] {msg}', file=sys.stderr)

    # --- fetching ---------------------------------------------------------

    @staticmethod
    def _vendored(path):
        """A vendored CSV as dict rows, with `#` comment lines skipped —
        the vintage of a hand-downloaded file belongs at the top of it."""
        with open(path, newline='') as f:
            lines = [ln for ln in f if not ln.lstrip().startswith('#')]
        return list(csv.DictReader(lines))

    def _fetch(self, url, name):
        """GET with an on-disk cache. Returns None when the source is
        unreachable, so a missing series degrades the board rather than
        killing the run."""
        self.CACHE_DIR.mkdir(exist_ok=True)
        cached = self.CACHE_DIR / name
        if not cached.exists():
            try:
                with urllib.request.urlopen(
                        urllib.request.Request(url, headers=self.UA),
                        timeout=600) as resp:
                    cached.write_bytes(resp.read())
            except (urllib.error.URLError, urllib.error.HTTPError, OSError) as e:
                self.note(f'could not fetch {name}: {type(e).__name__}')
                return None
        return cached.read_bytes()

    def _csv(self, url, name):
        """A remote CSV as (header, row iterator)."""
        blob = self._fetch(url, name)
        if blob is None:
            return None, iter(())
        rows = csv.reader(io.StringIO(blob.decode('utf-8-sig')))
        try:
            return next(rows), rows
        except StopIteration:
            self.note(f'{name} is empty')
            return None, iter(())

    # --- the case series ----------------------------------------------------

    def cases(self):
        """{iso2: [(date, cumulative confirmed), ...]} to `as_of`, from
        the JHU CSSE global time series.

        The series is by (province, country), so the provinces are summed
        back up to the country — which is the one transformation this
        source needs and the reason it is not read straight through."""
        header, rows = self._csv(self.JHU, 'jhu-confirmed-global.csv')
        if header is None:
            self.note('no case series: every country opens `clear`, which '
                      'makes the board a hypothetical rather than a reading')
            return {}
        want = {self.COUNTRIES[c][2]: c for c in self.panel}
        # the date columns are M/D/YY, in order, from column 4
        days = []
        for i, col in enumerate(header):
            try:
                days.append((i, datetime.strptime(col, '%m/%d/%y').date()))
            except ValueError:
                continue
        days = [(i, d) for i, d in days if d <= self.day]
        if not days:
            self.note(f'the case series has nothing at or before {self.as_of}')
            return {}

        out = {}
        for row in rows:
            code = want.get(row[1] if len(row) > 1 else '')
            if code is None:
                continue
            series = out.setdefault(code, [0] * len(days))
            for k, (i, _) in enumerate(days):
                try:
                    series[k] += int(float(row[i]))
                except (ValueError, IndexError):
                    pass
        missing = sorted(set(self.panel) - set(out))
        if missing:
            self.note(f'no case series for {missing} — opening them `clear`')
        return {c: list(zip([d for _, d in days], s)) for c, s in out.items()}

    @staticmethod
    def _new_over(series, days, end=0):
        """New cases over the `days` before the series' end (or `end`
        days before it). Cumulative counts are occasionally revised
        downward, so a negative difference is floored at zero rather than
        allowed to cancel a real one."""
        if len(series) < days + end + 1:
            return 0
        hi = series[-1 - end][1]
        lo = series[-1 - end - days][1]
        return max(0, hi - lo)

    # --- the policy panel ----------------------------------------------------

    def policy(self):
        """({iso2: {indicator: level}} at `as_of`, {class: transitions}).

        One pass over the OxCGRT panel does both jobs: the standing
        policy levels for the board, and the count of level CHANGES per
        indicator for the novelty family's base rates. The file is 44 MB
        and both readings need every row of it, so doing them together is
        the difference between one scan and two."""
        header, rows = self._csv(self.OXCGRT, 'oxcgrt-national.csv')
        if header is None:
            self.note('no OxCGRT panel: no country carries a standing '
                      'measure, every border opens at C8 = 0, and the '
                      'novelty weights stay hand-calibrated')
            return {}, {}
        ix = {c: i for i, c in enumerate(header)}
        for col in ('CountryCode', 'Date', 'Jurisdiction'):
            if col not in ix:
                self.note(f'OxCGRT: no {col} column — the layout may have '
                          f'changed; treating the panel as absent')
                return {}, {}
        want = {self.COUNTRIES[c][1]: c for c in self.panel}
        stamp = int(self.day.strftime('%Y%m%d'))

        # only the ordinal indicator columns are read back, by name. An
        # earlier version took every column starting with C, E, H or V,
        # which swept up `CountryName` and the V-series summary columns
        # ('NV', 'FULL') and blew up on the first non-numeric cell. The
        # panel has 60-odd columns of four different kinds; naming the
        # ones this grounder uses is both safer and shorter.
        wanted_cols = ({col for col, _ in self.MEASURE_LEVELS.values()}
                       | {col for col, _ in self.GATHERING_LEVELS}
                       | set(self.RATE_INDICATORS)
                       | {'C8EV_International travel controls'})

        def level(row, col):
            """One ordinal indicator cell as a float, or None when it is
            absent, blank or (as the V-series are) categorical."""
            i = ix.get(col)
            if i is None or i >= len(row) or not row[i].strip():
                return None
            try:
                return float(row[i])
            except ValueError:
                return None

        standing, latest, prev, counts = {}, {}, {}, {}
        for row in rows:
            if row[ix['Jurisdiction']] != 'NAT_TOTAL':
                continue
            code = want.get(row[ix['CountryCode']])
            if code is None:
                continue
            try:
                when = int(row[ix['Date']])
            except ValueError:
                continue
            if when > stamp:
                continue
            for col, (up, down) in self.RATE_INDICATORS.items():
                v = level(row, col)
                if v is None:
                    continue
                was = prev.get((code, col))
                prev[(code, col)] = v
                cls = up if was is not None and v > was else (
                    down if was is not None and v < was else None)
                if cls:
                    counts[cls] = counts.get(cls, 0) + 1
            if latest.get(code, -1) <= when:
                latest[code] = when
                standing[code] = {c: level(row, c) for c in wanted_cols}

        missing = sorted(set(self.panel) - set(standing))
        if missing:
            self.note(f'no OxCGRT rows at or before {self.as_of} for '
                      f'{missing} — opening them with no measures standing')
        return standing, counts

    def action_rates(self, counts):
        """{class: 1..8} from the transition counts, log-banded — the
        commonest thing the tracker records prices at 1 and the rarest at
        8. Classes the tracker does not record are absent from the result
        and keep `tables.ACTION_RATE`'s hand-calibrated weight.

        Log rather than linear because policy-change counts are heavily
        skewed: closing schools outnumbers standing surveillance down by
        more than an order of magnitude, and a linear band would put
        everything but the top class at 8."""
        recorded = {c for pair in self.RATE_INDICATORS.values()
                    for c in pair if c}
        if not counts:
            return {}
        hi = max(counts.values())
        lo = min([counts.get(c, 0) for c in recorded] or [0])
        span = log(hi + 1) - log(lo + 1)
        if span <= 0:
            return {c: 1 for c in recorded}
        out = {}
        for c in recorded:
            n = counts.get(c, 0)
            w = 1 + round(7 * (log(hi + 1) - log(n + 1)) / span)
            out[c] = max(1, min(8, int(w)))
        return out

    # --- the event feed -------------------------------------------------------

    def _don_pages(self):
        """Every DON item from the feed, newest first, walking back one
        page at a time and stopping as soon as a page ends on or before
        `as_of` — so a board dated 2020 costs seven pages and a board
        dated last month costs one."""
        items = []
        for page in range(self.DON_PAGES):
            skip = page * self.DON_PAGE
            blob = self._fetch(
                self.WHO_DON.format(page=self.DON_PAGE, skip=skip),
                f'who-don-{skip:05d}.json')
            if blob is None:
                break
            try:
                batch = json.loads(blob).get('value') or []
            except ValueError:
                self.note(f'WHO Disease Outbreak News page {page} was not '
                          f'usable JSON')
                break
            if not batch:
                break
            items += batch
            newest = max((i.get('PublicationDate') or '0000')[:10]
                         for i in batch)
            if newest <= self.as_of:
                break
        return items

    def outbreak_news(self):
        """[(published, disease, [iso2, ...]), ...] from WHO's Disease
        Outbreak News, most recent first, published on or before `as_of`.

        The DON feed is what tells this grounder WHICH pathogen the board
        is about and where it started — neither of which a case series or
        a policy tracker can say.

        Titles run "<disease> – <locations>" or "<disease>, <locations>"
        (both separators are in live use, and the dash is an en-dash), so
        the split is on the last of either and the locations are matched
        against the panel by name."""
        items = self._don_pages()
        if not items:
            self.note('no WHO Disease Outbreak News: the pathogen is unnamed '
                      'and no country is marked as the reservoir, so a fresh '
                      'emergence has nowhere it can happen')
            return []

        # MATCHED ON WORD BOUNDARIES, and only on forms of four
        # characters or more. The JHU series spells the United States
        # `US`, and lower-cased that is a two-letter substring of
        # "virus", "Mauritius" and half the words in an outbreak
        # bulletin -- so a raw substring match over the panel's spellings
        # attributed a 2017 plague bulletin to the United States, named
        # the board's pathogen after an island in it, and moved the
        # protagonist election onto the wrong country. Every country here
        # already has a full-name form, so dropping the short ones costs
        # nothing.
        names = {}
        for c in self.panel:
            for form in (self.COUNTRIES[c][0].replace('-', ' '),
                         self.COUNTRIES[c][2].lower()):
                if len(form) >= 4:
                    names[form] = c
        # the spellings the DON feed uses that no other source does
        names.update({'democratic republic of the congo': 'CD',
                      'united states of america': 'US',
                      'united kingdom of great britain and northern ireland': 'GB',
                      "côte d'ivoire": 'CI', 'viet nam': 'VN',
                      'republic of korea': 'KR', 'islamic republic of iran': 'IR',
                      'united republic of tanzania': 'TZ'})

        out = []
        for item in items:
            title = (item.get('Title') or item.get('OverrideTitle') or '')
            when = (item.get('PublicationDate') or '')[:10]
            if not title or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', when):
                continue
            if when > self.as_of:
                continue
            # both separators are in live use; take whichever falls last
            cut = max(title.rfind(','), title.rfind('–'), title.rfind(' - '))
            head, tail = ((title[:cut], title[cut + 1:]) if cut > 0
                          else (title, ''))
            disease, where = head.strip(), tail.lower()
            hits = sorted({c for name, c in names.items()
                           if c in self.panel
                           and re.search(r'\b%s\b' % re.escape(name), where)})
            out.append((when, disease, hits))
        out.sort(reverse=True)
        if not out:
            self.note(f'no Disease Outbreak News published on or before '
                      f'{self.as_of}')
        return out

    @staticmethod
    def slug(disease):
        """A disease name as a PDDL object: the head of the title, cut at
        the first qualifier, lower-cased and hyphenated."""
        head = re.split(r'\s+(?:caused|linked|due|associated|outbreak|in)\b',
                        disease, maxsplit=1)[0]
        s = re.sub(r'[^a-z0-9]+', '-', head.lower()).strip('-')
        return '-'.join(s.split('-')[:3]) or 'disease-x'

    # --- the World Bank denominators -------------------------------------------

    INDICATORS = {'SP.POP.TOTL': 'population',
                  'SH.MED.BEDS.ZS': 'beds',
                  'SH.XPD.CHEX.PC.CD': 'health-spend'}

    def denominators(self):
        """{iso2: {population, beds, health-spend}} — the most recent
        non-null value at or before the as-of year.

        Hospital beds and health expenditure are reported with a lag of
        several years in most countries, so "most recent at or before" is
        doing real work here and a strict as-of-year read would empty the
        table."""
        year = self.day.year
        out = {}
        for indicator, label in self.INDICATORS.items():
            url = self.WORLD_BANK.format(codes=';'.join(self.panel),
                                         indicator=indicator,
                                         y0=year - 8, y1=year)
            blob = self._fetch(url, f'wb-{indicator}-{year}-'
                                    f'{"_".join(sorted(self.panel))}.json')
            if blob is None:
                continue
            try:
                payload = json.loads(blob)
            except ValueError:
                self.note(f'World Bank returned no usable JSON for {indicator}')
                continue
            if len(payload) < 2 or not payload[1]:
                self.note(f'World Bank has no {indicator} for this panel')
                continue
            for rec in payload[1]:
                code, y, v = rec['country']['id'], int(rec['date']), rec['value']
                if v is None or y > year or code not in self.panel:
                    continue
                slot = out.setdefault(code, {})
                if label not in slot or slot[label][0] < y:
                    slot[label] = (y, float(v))
        return {c: {k: v for k, (_, v) in d.items()} for c, d in out.items()}

    # --- the corridor graph -----------------------------------------------------

    def corridors(self):
        """(links, partnerships, supply) as sets of ordered ISO-2 pairs.

        A bilateral passenger-flow matrix is what this wants and there is
        not a free one — IATA and OAG both sell theirs — so the default
        is the complete graph over the panel, which overstates
        connectivity and says so. `data/corridors.csv` overrides it; see
        `data/README.md` for the three-column schema."""
        links, partners, supply = set(), set(), set()
        path = self.DATA_DIR / 'corridors.csv'
        if path.exists():
            for rec in self._vendored(path):
                try:
                    a, b = rec['a'].strip().upper(), rec['b'].strip().upper()
                    kind = rec['kind'].strip().lower()
                except (KeyError, AttributeError):
                    self.note('corridors.csv: skipped a malformed row')
                    continue
                if a not in self.panel or b not in self.panel or a == b:
                    continue
                target = {'corridor': links, 'partnership': partners,
                          'supply': supply}.get(kind)
                if target is None:
                    self.note(f'corridors.csv: unknown kind {kind!r}, skipped')
                elif kind == 'supply':
                    target.add((a, b))
                else:
                    target.update({(a, b), (b, a)})
            return links, partners, supply

        self.note('no data/corridors.csv: every pair on the panel is treated '
                  'as connected, which overstates how far the pathogen can '
                  'travel in one beat (see data/README.md)')
        for a in self.panel:
            for b in self.panel:
                if a == b:
                    continue
                links.add((a, b))
                # the WHO region stands in for a health partnership
                if self.COUNTRIES[a][3] == self.COUNTRIES[b][3]:
                    partners.add((a, b))
                if a in self.SUPPLIERS and b not in self.SUPPLIERS:
                    supply.add((a, b))
        return links, partners, supply

    # --- the classifier ---------------------------------------------------------

    def board(self):
        """The whole opening state as plain data, classified from the
        series above. One dict per concern, so `ground()` is a
        transcription and the judgment is all here."""
        series = self.cases()
        standing, counts = self.policy()
        wb = self.denominators()
        news = self.outbreak_news()
        links, partners, supply = self.corridors()

        # THE LEAD BULLETIN: the most recent DON that names a country on
        # this panel AND is recent enough to be about the board's
        # situation. It settles two things at once -- which pathogen, and
        # where the reservoir is -- and settling them together is the
        # point: an earlier version took the disease from one item and
        # the reservoir from another, so the board could name a pathogen
        # and put its reservoir in a country that bulletin never
        # mentioned.
        #
        # A bulletin about somewhere else is not evidence about here, and
        # neither is one from three years ago; an unnamed pathogen is the
        # honest answer in both cases.
        fresh = (self.day - timedelta(days=self.DON_RECENCY)).isoformat()
        lead = next(((d, hits) for when, d, hits in news
                     if hits and when >= fresh), None)
        disease = self.disease or (lead[0] if lead else None)
        if disease is None and news:
            self.note(f'no Disease Outbreak News in the {self.DON_RECENCY} '
                      f'days to {self.as_of} names a panel country, so the '
                      f'pathogen is unnamed. The DON archive is near-empty '
                      f'through the first half of 2020, when WHO moved '
                      f'COVID-19 reporting to situation reports, so a board '
                      f'dated then will usually land here')
        board = {'transmission': {}, 'capacity': {}, 'stockpile': {},
                 'measures': {}, 'border': {}, 'contained': set(),
                 'emergency': set(), 'reservoir': set(), 'burden': {},
                 'incidence': {}, 'links': links, 'partners': partners,
                 'supply': supply, 'news': news[:12],
                 'pathogen': self.slug(disease) if disease else 'disease-x',
                 'disease': disease}

        # the reservoir: where the lead bulletin puts the outbreak.
        # Nothing else on the board can say this; the fallback, once the
        # per-country pass below has run, is the panel's worst affected.
        if lead:
            board['reservoir'] = set(lead[1])

        for c in self.panel:
            s = series.get(c, [])
            pop = wb.get(c, {}).get('population')
            new = self._new_over(s, self.WINDOW)
            prior = self._new_over(s, self.CONTAINED_LOOKBACK, end=self.WINDOW)
            incidence = 1e6 * new / pop if pop else (new and 1e9)
            board['incidence'][c] = round(incidence, 2)

            # --- the epidemic ladder -----------------------------------
            if new == 0:
                board['transmission'][c] = 'clear'
                if prior > 0:
                    board['contained'].add(c)
            elif incidence < self.IMPORTED_MAX:
                board['transmission'][c] = 'imported'
            elif incidence < self.CLUSTER_MAX:
                board['transmission'][c] = 'clusters'
            else:
                board['transmission'][c] = 'community'
            if pop is None:
                self.note(f'{c}: no population figure — the epidemic ladder '
                          f'read off raw counts, which flatters small countries')

            # --- the health-system ladder -------------------------------
            beds = max(wb.get(c, {}).get('beds') or 0.0, self.BEDS_FLOOR)
            pressure = incidence / beds
            board['capacity'][c] = (
                'capacity-overwhelmed' if pressure >= self.OVERWHELM_PRESSURE
                else 'capacity-strained' if pressure >= self.STRAIN_PRESSURE
                else 'capacity-ample')

            # --- the stockpile -------------------------------------------
            spend = wb.get(c, {}).get('health-spend')
            if spend and spend > self.STOCKPILE_BASE_USD:
                n = int(round(1 + self.STOCKPILE_PER_DECADE
                              * log(spend / self.STOCKPILE_BASE_USD, 10)))
            elif spend:
                n = self.STOCKPILE_MIN
            else:
                n = self.STOCKPILE_MIN + 2
                self.note(f'{c}: no health-expenditure figure — stockpile '
                          f'defaulted')
            board['stockpile'][c] = max(self.STOCKPILE_MIN,
                                        min(self.STOCKPILE_MAX, n))

            # --- the standing measures [OxCGRT] ---------------------------
            levels = standing.get(c, {})
            marks = set()
            for mark, (col, floor) in self.MEASURE_LEVELS.items():
                if (levels.get(col) or 0) >= floor:
                    marks.add(mark)
            if any((levels.get(col) or 0) >= floor
                   for col, floor in self.GATHERING_LEVELS):
                marks.add('gatherings-banned')
            board['measures'][c] = marks
            # the legal basis is not an OxCGRT indicator; a confinement
            # order or a double closure stands in for one. EDITORIAL.
            if 'stay-at-home' in marks or {'schools-closed',
                                           'workplaces-closed'} <= marks:
                board['emergency'].add(c)

            # --- the border ladder [OxCGRT C8] ----------------------------
            c8 = int(levels.get('C8EV_International travel controls') or 0)
            board['border'][c] = self.BORDER_RUNGS.get(c8, 'border-open')

            # --- the election's input, less the reservoir bonus ------------
            growth = (self._new_over(s, 7) /
                      max(1, self._new_over(s, 7, end=7)))
            burden = int(round(min(incidence, 500.0) / 25.0))
            burden += 5 if growth >= self.GROWTH else 0
            burden += {'capacity-ample': 0, 'capacity-strained': 3,
                       'capacity-overwhelmed': 6}[board['capacity'][c]]
            board['burden'][c] = max(1, burden)

        # the reservoir, where no bulletin named one: the panel's worst
        # affected, by INCIDENCE rather than by raw case count -- the same
        # per-capita reading the epidemic ladder uses, so the two cannot
        # disagree about which country is worst hit.
        if not board['reservoir'] and board['incidence']:
            worst = max(board['incidence'], key=board['incidence'].get)
            board['reservoir'] = {worst}
            self.note(f'no bulletin names a panel country: putting the '
                      f'reservoir in {worst}, the panel\'s worst affected')
        # ...and being where it came from is itself part of the burden
        for c in board['reservoir']:
            board['burden'][c] = board['burden'].get(c, 1) + 5

        board['rates'] = self.action_rates(counts)
        return board

    # --- the stakes ---------------------------------------------------------

    #: what the closing state is worth to whom. Weights are FIRST
    #: GUESSES; the structure is not — each line says something the board
    #: itself asserts. The pathogen gets none, deliberately: see the
    #: topic's MOTIVES table for why.
    W_OWN_COMMUNITY = -30    # no country plays for its own epidemic
    W_OWN_CONTAINED = 25     # ...and every one plays for containing it
    W_OWN_OVERWHELM = -20    # nor for its hospitals going under
    W_NEIGHBOUR = -15        # a corridor is a stake in the far end
    W_COORDINATOR = 15       # the coordinator plays for the outbreak closing
    W_MISSION = 10           # ...and for being asked

    def motives(self, board):
        """The stake table, derived from the board rather than curated:
        [(actor, (fluent, *args), worth)].

        macrofin derives its stakes from the claims matrix — a creditor
        plays against its obligor's crisis. The same idea, on a board
        where the stakes are epidemiological facts: you play against the
        thing arriving, and against it arriving anywhere you have a
        corridor to."""
        out, p = [], board['pathogen']
        worst = max(board['burden'], key=board['burden'].get, default=None)
        for c in self.panel:
            name = self.pddl_name(c)
            out.append((name, ('community', p, name), self.W_OWN_COMMUNITY))
            out.append((name, ('capacity-overwhelmed', name), self.W_OWN_OVERWHELM))
            if board['transmission'][c] != 'clear':
                out.append((name, ('contained', name), self.W_OWN_CONTAINED))
        # a corridor IS a stake: it is what makes somebody else's outbreak
        # cost you something, and it is what the aid drivers read
        for a, b in sorted(board['links']):
            if board['transmission'][b] != 'clear':
                out.append((self.pddl_name(a),
                            ('community', p, self.pddl_name(b)),
                            self.W_NEIGHBOUR))
        if worst:
            out.append(('who', ('contained', self.pddl_name(worst)),
                        self.W_COORDINATOR))
            out.append(('who', ('mission', 'who', self.pddl_name(worst)),
                        self.W_MISSION))
        return out

    # --- the instance -------------------------------------------------------

    def ground(self, domain_path, doctrine):
        """The board, written straight into the task's init state.

        `doctrine` is the topic's threshold table, inlined into the PDDL
        before parsing (the upstream compiler will not mix two fluents in
        one numeric comparison, so the named constants cannot survive as
        fluents)."""
        from .topic import OutbreakTopic

        task = OutbreakTopic.parse(domain_path, doctrine)
        task.name = f'outbreak-{self.as_of}'
        b = self.board()

        country_t = task.user_type('country')
        inst_t = task.user_type('institution')
        path_t = task.user_type('pathogen')
        obj = {c: Object(self.pddl_name(c), country_t) for c in self.panel}
        obj.update({i: Object(i, inst_t) for i in self.INSTITUTIONS})
        obj[b['pathogen']] = Object(b['pathogen'], path_t)
        task.add_objects(list(obj.values()))

        hold = lambda fluent, *names: task.set_initial_value(
            task.fluent(fluent)(*(obj[n] for n in names)), True)
        p = b['pathogen']

        for c in self.panel:
            task.set_initial_value(task.fluent('stockpile')(obj[c]),
                                   b['stockpile'][c])
            hold(b['transmission'][c], p, c)
            hold(b['capacity'][c], c)
            for mark in sorted(b['measures'][c]):
                hold(mark, c)
            if c in b['contained']:
                hold('contained', c)
            if c in b['emergency']:
                hold('emergency', c)
            if c in b['reservoir']:
                hold('reservoir', c)

        # WHO coordinates a response; nobody else on the board does
        hold('coordinator', 'who')

        for a, c in sorted(b['links']):
            hold('linked', a, c)
            # the border posture the mover's own C8 level implies, on
            # every corridor it has -- see BORDER_RUNGS on why that is
            # one national level standing in for a matrix
            hold(b['border'][a], a, c)
        for a, c in sorted(b['partners']):
            hold('partners', a, c)
        for a, c in sorted(b['supply']):
            hold('supplies', a, c)

        # what the encodings read as data, carried on the task the way
        # the macrofin grounder carries its records
        task.burden_record = {self.pddl_name(c): n
                              for c, n in b['burden'].items()}
        task.motive_record = self.motives(b)
        task.rate_record = self.rates(b)
        task.drift_record = None
        task.board_record = b
        task.grounder_notes = list(self._notes)
        return task

    def rates(self, board):
        """`tables.ACTION_RATE` with the classes OxCGRT actually records
        replaced by the record's own counts. The rest — the pathogen's
        register, the bilateral aid, the IHR instruments — keeps the hand
        weight, because no policy tracker counts those."""
        from .tables import ACTION_RATE

        rates = dict(ACTION_RATE)
        if board['rates']:
            rates.update(board['rates'])
        else:
            self.note('no OxCGRT transitions counted: every novelty weight '
                      'stays hand-calibrated')
        return rates
