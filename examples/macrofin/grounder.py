"""Ground a macro-financial world in real BIS and World Bank data.

Downloads the BIS bulk statistics and the World Bank reserve series for a
panel of economies as of a chosen quarter, classifies each economy onto
the domain's three ladders and each country pair onto the exposure
matrix, and writes all of it into the init state of a task parsed from
the domain PDDL — so the solver starts from a finished board and
validation and narration see the same world by construction.

Usage, from code:

    task = MacrofinGrounder(['TR', 'ES', 'US', 'DE'],
                            as_of='2018-Q2').ground(domain_path, DOCTRINE)

THE CLOCK IS DIFFERENT FROM CAMEO'S, AND THAT IS THE POINT. GDELT is a
feed: yesterday's news, refreshed every fifteen minutes. Nothing here is.
BIS credit gaps arrive with roughly a two-quarter lag; World Bank
reserves are annual; and the crisis catalogue (below) is retrospective by
construction, because an episode is coded systemic only once it is known
to have been one. So the grounder's parameter is not "now", it is a
QUARTER, and `as_of='2018-Q2'` reads the panel as it stood then.

That is what makes the topic backtestable, which is the whole reason it
exists: build the board from data through T, generate, then ask whether
what actually happened after T was admissible under the same family
gates. A live feed would not help with that; a vintage-correct one is
what the experiment requires. "Live" is just the latest quarter, and it
inherits whatever lag the underlying series already have.

WHAT IS FETCHED, AND WHAT MUST BE VENDORED

Four BIS bulk CSVs and two World Bank indicators are fetched over plain
HTTP and cached (`bis-cache/`), so a re-run is network-free:

    WS_CREDIT_GAP   credit-to-GDP gap        the condition ladder
    WS_DSR          debt service ratios      stress, and the market's view
    WS_TC           credit to government     the fiscal-space ladder
    WS_CBS_PUB      consolidated banking     the bilateral exposure matrix
                    statistics
    FI.RES.TOTL.CD  total reserves           }  the `buffer` number
    NY.GDP.MKTP.CD  GDP                      }

Two sources CANNOT be fetched, and this is a property of the sources
rather than of this code: IMF iMaPP (the 17 macroprudential instruments)
and Laeven-Valencia (the systemic crisis catalogue) are spreadsheets
attached to publications, revised in vintages, behind a server that
returns 403 to any programmatic client. They are read from `data/` if
someone has put them there, in the small CSV schema documented in
`data/README.md`, and the grounder says plainly what it lost when they
are absent:

    without Laeven-Valencia  no country can OPEN in crisis or resolved,
                             and the confidence ladder loses its
                             sovereign-distress rung
    without iMaPP            the macroprudential stance marks are unset
                             and `ACTION_RATE` stays hand-calibrated

Everything else works from the live sources.

THE CLASSIFICATION JUDGMENT LIVES IN THIS CLASS — pure comparisons on
published levels, every threshold named, sourced where it has a source,
and marked as a first guess where it does not. It is one path: `ground()`
and `board()` judge a quarter with the same rules.

ON TOP OF THE DATA, curated tables supply what no series states in
machine-readable form (modelling knobs, not measurements — edit them in
place or override them in a subclass):

    ANCHORS         who issues a reserve currency
    PEGS            de facto exchange-rate anchoring (IMF AREAER is an
                    annual narrative publication, and its de jure and de
                    facto classifications differ)
    FX_DEBT         borrowing in someone else's currency
    CLOSED_ACCOUNT  the exceptions to free capital mobility

Country objects are named by full country name (TR -> turkey), matching
the topic's spelling.
"""

import csv
import io
import json
import re
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

from unified_planning.io import PDDLReader
from unified_planning.model import Object


class MacrofinGrounder:

    CACHE_DIR = Path(__file__).resolve().parent / 'bis-cache'
    DATA_DIR = Path(__file__).resolve().parent / 'data'

    BIS_BULK = 'https://data.bis.org/static/bulk/{}_csv_col.zip'
    WORLD_BANK = ('https://api.worldbank.org/v2/country/{codes}/indicator/'
                  '{indicator}?format=json&per_page=20000&date={y0}:{y1}')
    UA = {'User-Agent': 'Mozilla/5.0 (polyscene macrofin grounder)'}

    # ------------------------------------------------------------------
    # THE CLASSIFIER'S THRESHOLDS.
    #
    # Two of these have a published source and the rest are first
    # guesses; the difference is marked, because it is the difference
    # between a rule you can defend and a rule you have to calibrate.
    # The roadmap's calibration item is exactly the job of replacing the
    # unsourced ones with numbers that separate recorded crises from
    # shuffled ones.
    # ------------------------------------------------------------------

    #: credit-to-GDP gap, percentage points, above which the expansion
    #: reads as a credit boom. SOURCED: 2pp is the reference point at
    #: which the Basel III countercyclical capital buffer begins to
    #: build (BCBS 2010 guidance).
    BOOM_GAP = 2.0
    #: ...and below which credit is SO far under trend that the economy
    #: is still working off a bust. FIRST GUESS, and deliberately deep:
    #: a mildly negative gap is the ordinary post-2008 condition of most
    #: advanced economies, not a sign of strain. At -5 this rule called
    #: the United States and the United Kingdom "strained" in 2018,
    #: which is what a threshold set by eye rather than by data does.
    STRAIN_GAP = -20.0
    #: ...or the debt service burden is heavy enough to be the strain by
    #: itself, whatever the stock of credit is doing. FIRST GUESS.
    STRAIN_DSR = 18.0

    #: private non-financial debt service ratio, per cent of income,
    #: above which the market is taken to have repriced the country
    #: already. FIRST GUESS, and the weakest-grounded rule here: the
    #: honest input would be a sovereign spread, which is not free.
    WARY_DSR = 20.0

    #: credit to general government, per cent of GDP, banding the
    #: fiscal-space ladder. SOURCED, and both numbers are contested:
    #: 60 is the Maastricht reference value, 90 the Reinhart-Rogoff
    #: line whose empirics were subsequently disputed. They are used
    #: here as BANDS, not as claims about growth.
    SPACE_AMPLE = 60.0
    SPACE_TIGHT = 90.0

    #: reserves as per cent of GDP, converted to the domain's 1..10
    #: buffer by `1 + pct/4`. FIRST GUESS — a point is meant to read as
    #: "one more costly move affordable", not as a dollar amount.
    BUFFER_PER_PCT = 4.0
    BUFFER_MIN, BUFFER_MAX = 1, 10
    #: ...except where reserve adequacy measures nothing. Two floors,
    #: both EDITORIAL, and the same kind of override as the cameo
    #: topic's RIVAL_FLOORS: a floor the data may not read below.
    #:
    #: A reserve-currency issuer cannot run out of its own currency.
    #: (The United States held reserves worth ~2% of GDP in 2018, which
    #: on the raw rule reads as a buffer of 2 — the weakest board on the
    #: panel, which is absurd.)
    ANCHOR_BUFFER = 9
    #: A monetary-union member holds few reserves of its own because the
    #: union's central bank is its backstop of record. This models that
    #: backstop, which is right after the ECB's 2012 OMT announcement
    #: and OVERSTATES the pre-2012 position — precisely the period when
    #: having no central bank of one's own was the binding constraint.
    #: A grounder run on 2010 should expect this rule to flatter the
    #: euro periphery, and it is the first thing to fix if it does.
    UNION_BUFFER = 5
    MONETARY_UNION = {'AT', 'BE', 'CY', 'DE', 'EE', 'ES', 'FI', 'FR', 'GR',
                      'IE', 'IT', 'LT', 'LU', 'LV', 'MT', 'NL', 'PT', 'SI',
                      'SK', 'HR'}

    #: a's banks are ON THE HOOK for b when the claim is both large in
    #: absolute terms (USD millions) and a real share of a's total
    #: foreign claims (per mille). A share test with an absolute floor,
    #: for the same reason cameo's protest rule has one: a big creditor
    #: has big claims on everybody, and a small one does not.
    #: FIRST GUESS, both.
    EXPOSURE_FLOOR_USD_MN = 10_000
    EXPOSURE_SHARE_PERMILLE = 20

    #: a two-way financial relationship: claims in BOTH directions above
    #: this floor. What `extend-bilateral` reads as a partnership.
    PARTNER_FLOOR_USD_MN = 5_000

    # ------------------------------------------------------------------
    # CURATED TABLES — what the series structurally cannot say.
    # ------------------------------------------------------------------

    #: reserve-currency issuers. The swap line needs one, and that is
    #: what makes the swap line scarce.
    ANCHORS = {'US', 'XM'}

    #: de facto exchange-rate anchoring, country -> anchor. IMF AREAER
    #: publishes this annually, in prose, and distinguishes de jure from
    #: de facto; this is the de facto reading. EDITORIAL.
    PEGS = {'HK': 'US', 'DK': 'XM', 'BG': 'XM', 'SA': 'US', 'AE': 'US'}

    #: economies whose external borrowing is substantially in someone
    #: else's currency — Eichengreen & Hausmann's original sin, which
    #: `devalue` is priced against. EDITORIAL.
    FX_DEBT = {'TR', 'AR', 'BR', 'MX', 'ID', 'ZA', 'CL', 'CO', 'HU', 'PL',
               'RU', 'TH', 'MY', 'IN'}

    #: the exceptions to free capital mobility — the trilemma's third
    #: leg. EDITORIAL.
    CLOSED_ACCOUNT = {'CN', 'IN'}

    #: ISO-2 to the topic's spelling. Only the panel needs an entry;
    #: anything unlisted falls back to the lower-cased code.
    NAMES = {
        'AR': 'argentina', 'AU': 'australia', 'AT': 'austria', 'BE': 'belgium',
        'BR': 'brazil', 'CA': 'canada', 'CH': 'switzerland', 'CL': 'chile',
        'CN': 'china', 'CO': 'colombia', 'CZ': 'czechia', 'DE': 'germany',
        'DK': 'denmark', 'ES': 'spain', 'FI': 'finland', 'FR': 'france',
        'GB': 'united-kingdom', 'GR': 'greece', 'HK': 'hong-kong',
        'HU': 'hungary', 'ID': 'indonesia', 'IE': 'ireland', 'IL': 'israel',
        'IN': 'india', 'IT': 'italy', 'JP': 'japan', 'KR': 'korea',
        'MX': 'mexico', 'MY': 'malaysia', 'NL': 'netherlands', 'NO': 'norway',
        'NZ': 'new-zealand', 'PL': 'poland', 'PT': 'portugal',
        'RU': 'russia', 'SA': 'saudi-arabia', 'SE': 'sweden',
        'SG': 'singapore', 'TH': 'thailand', 'TR': 'turkey',
        'US': 'united-states', 'ZA': 'south-africa', 'XM': 'euro-area',
    }

    # the non-state principals every board carries
    INSTITUTIONS = ('creditors', 'imf')

    def __init__(self, countries, as_of='2018-Q2', quiet=False):
        """`countries` is the panel as ISO-2 codes; `as_of` is the
        quarter the board is read at, `YYYY-Qn`, which pins the run
        historically and makes it reproducible from the cache."""
        if not re.fullmatch(r'\d{4}-Q[1-4]', as_of):
            raise ValueError(f'as_of must look like 2018-Q2, got {as_of!r}')
        self.panel = [c.upper() for c in countries]
        self.as_of = as_of
        self.quiet = quiet
        self._bis_cache = {}
        self._notes = []

    # --- naming -----------------------------------------------------------

    def pddl_name(self, code):
        return self.NAMES.get(code, code.lower())

    def note(self, msg):
        """Something the reader of a board should know about how it was
        made — a series that was missing, a source that could not be
        fetched. Collected and printed once, not buried."""
        self._notes.append(msg)
        if not self.quiet:
            print(f'  [macrofin] {msg}', file=sys.stderr)

    # --- fetching ---------------------------------------------------------

    @staticmethod
    def _vendored(path):
        """A vendored CSV as dict rows, with `#` comment lines skipped —
        the vintage of a hand-downloaded workbook belongs at the top of
        the file that came out of it."""
        with open(path, newline='') as f:
            lines = [ln for ln in f if not ln.lstrip().startswith('#')]
        return list(csv.DictReader(lines))

    def _fetch(self, url, name, binary=True):
        """GET with an on-disk cache. Returns None when the source is
        unreachable, so a missing series degrades the board rather than
        killing the run."""
        self.CACHE_DIR.mkdir(exist_ok=True)
        cached = self.CACHE_DIR / name
        if not cached.exists():
            try:
                with urllib.request.urlopen(
                        urllib.request.Request(url, headers=self.UA),
                        timeout=300) as resp:
                    cached.write_bytes(resp.read())
            except (urllib.error.URLError, urllib.error.HTTPError, OSError) as e:
                self.note(f'could not fetch {name}: {type(e).__name__}')
                return None
        return cached.read_bytes() if binary else cached.read_text()

    def _bis(self, dataset):
        """A BIS bulk CSV as (header, rows). The 'col' layout puts the
        dimensions first and then one column per period, which is why
        nothing here needs a dataframe."""
        if dataset not in self._bis_cache:
            blob = self._fetch(self.BIS_BULK.format(dataset), f'{dataset}.zip')
            if blob is None:
                self._bis_cache[dataset] = (None, [])
            else:
                with zipfile.ZipFile(io.BytesIO(blob)) as zf:
                    name = zf.namelist()[0]
                    rows = list(csv.reader(io.TextIOWrapper(
                        zf.open(name), encoding='utf-8-sig')))
                self._bis_cache[dataset] = (rows[0], rows[1:])
        return self._bis_cache[dataset]

    @staticmethod
    def _periods(header):
        """The period columns, in order: everything that starts with a
        year."""
        return [(i, c) for i, c in enumerate(header) if c[:4].isdigit()]

    def _at(self, header, row, as_of):
        """The series' value AT `as_of`, or the most recent one before
        it — published macro series lag, and a board dated Q must not
        silently read a number that did not exist yet."""
        best = None
        for i, period in self._periods(header):
            if period > as_of:
                break
            if i < len(row) and row[i].strip():
                try:
                    best = float(row[i])
                except ValueError:
                    pass
        return best

    def _level(self, dataset, filters, country_col='BORROWERS_CTY'):
        """{iso2: value at as_of} for the rows matching `filters`."""
        header, rows = self._bis(dataset)
        if header is None:
            return {}
        ix = {c: i for i, c in enumerate(header)}
        missing = [k for k in list(filters) + [country_col] if k not in ix]
        if missing:
            self.note(f'{dataset}: no such column(s) {missing} — '
                      f'the BIS layout may have changed')
            return {}
        out = {}
        for row in rows:
            if any(row[ix[k]] != v for k, v in filters.items()):
                continue
            code = row[ix[country_col]]
            if code not in self.panel:
                continue
            value = self._at(header, row, self.as_of)
            if value is not None:
                out[code] = value
        return out

    # --- the series ---------------------------------------------------------

    def credit_gap(self):
        """BIS credit-to-GDP gap (actual minus HP trend), percentage
        points, private non-financial sector, all lenders."""
        return self._level('WS_CREDIT_GAP',
                           {'FREQ': 'Q', 'CG_DTYPE': 'C',
                            'TC_BORROWERS': 'P', 'TC_LENDERS': 'A'})

    def debt_service(self):
        """BIS debt service ratio for the private non-financial sector,
        per cent of income."""
        return self._level('WS_DSR', {'FREQ': 'Q', 'DSR_BORROWERS': 'P'})

    def government_credit(self):
        """BIS credit to general government, per cent of GDP — the
        fiscal-space ladder's input."""
        return self._level('WS_TC',
                           {'FREQ': 'Q', 'TC_BORROWERS': 'G',
                            'TC_LENDERS': 'A', 'UNIT_TYPE': '770',
                            'VALUATION': 'M'})

    #: the one slice of the consolidated banking statistics that means
    #: "a's banks' total claims on b": stocks, domestic banks, immediate
    #: counterparty basis, total claims, all instruments, all
    #: maturities, all currencies, all counterparty sectors.
    CBS_SLICE = {'FREQ': 'Q', 'L_MEASURE': 'S', 'CBS_BANK_TYPE': '4B',
                 'CBS_BASIS': 'F', 'L_POSITION': 'C', 'L_INSTR': 'A',
                 'REM_MATURITY': 'A', 'CURR_TYPE_BOOK': 'TO1',
                 'L_CP_SECTOR': 'A'}

    def claims(self):
        """{(creditor, obligor): USD millions} at as_of, plus
        {creditor: total foreign claims} for the share test.

        This is the BIS consolidated banking statistics, which is
        already the bilateral matrix the topic's `exposed` relation
        wants — the one place this topic's data is a BETTER fit than
        GDELT's was, since cameo had to aggregate dyads out of an event
        stream and here the dyads are the published object."""
        header, rows = self._bis('WS_CBS_PUB')
        if header is None:
            return {}, {}
        ix = {c: i for i, c in enumerate(header)}
        pairs, totals = {}, {}
        for row in rows:
            if any(row[ix[k]] != v for k, v in self.CBS_SLICE.items()):
                continue
            a = row[ix['L_REP_CTY']]
            if a not in self.panel:
                continue
            b = row[ix['L_CP_COUNTRY']]
            value = self._at(header, row, self.as_of)
            if value is None:
                continue
            # the counterparty dimension mixes countries with BIS
            # aggregates. 3P, "all countries excluding residents", is
            # total FOREIGN claims and is the denominator the share test
            # wants: how much of a's foreign book is b. (5J, "all
            # countries", includes a's claims on its own residents and
            # would understate every share; 5A is the REPORTING-country
            # aggregate and is not a counterparty at all.)
            if b == '3P':
                totals[a] = value
            elif b in self.panel and b != a:
                pairs[(a, b)] = value
        return pairs, totals

    def reserves_and_gdp(self):
        """World Bank total reserves and GDP, current USD, for the year
        the as-of quarter falls in — the `buffer` number's input.

        The IMF's own IFS would be the canonical source; its portal
        returns 403 to programmatic clients, and the World Bank
        republishes the same IFS series openly."""
        year = int(self.as_of[:4])
        out = {}
        for indicator in ('FI.RES.TOTL.CD', 'NY.GDP.MKTP.CD'):
            url = self.WORLD_BANK.format(codes=';'.join(self.panel),
                                         indicator=indicator,
                                         y0=year - 3, y1=year)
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
                self.note(f'World Bank has no {indicator} for this panel/year')
                continue
            # most recent non-null at or before `year`
            for rec in payload[1]:
                code, y, v = (rec['country']['id'], int(rec['date']),
                              rec['value'])
                if v is None or y > year:
                    continue
                slot = out.setdefault(code, {})
                if indicator not in slot or slot[indicator][0] < y:
                    slot[indicator] = (y, float(v))
        return {c: {k: v for k, (_, v) in d.items()} for c, d in out.items()}

    # --- the two sources that cannot be fetched -----------------------------

    def crises(self):
        """Laeven-Valencia systemic crisis episodes, if someone has
        vendored them: {iso2: [(kind, start_year, end_year), ...]}.

        `kind` is one of banking / currency / debt. See
        `data/README.md` for the four-column CSV this reads and where
        the source workbook comes from. Absent, the board simply cannot
        open in crisis, which is stated rather than hidden."""
        path = self.DATA_DIR / 'laeven-valencia.csv'
        if not path.exists():
            self.note('no data/laeven-valencia.csv: no economy can open '
                      'in crisis or resolved, and the confidence ladder '
                      'loses its sovereign-distress rung '
                      '(see data/README.md)')
            return {}
        out = {}
        for rec in self._vendored(path):
            try:
                out.setdefault(rec['iso2'].strip().upper(), []).append(
                    (rec['kind'].strip().lower(),
                     int(rec['start']), int(rec['end'] or rec['start'])))
            except (KeyError, ValueError, TypeError):
                self.note('laeven-valencia.csv: skipped a malformed row')
        return out

    def macroprudential(self):
        """IMF iMaPP, if vendored: (per-country standing stance,
        per-class action counts).

        The stance says which instrument families a country had already
        tightened as of the quarter; the counts price rarity from the
        record instead of by hand. See `data/README.md`."""
        path = self.DATA_DIR / 'imapp.csv'
        if not path.exists():
            self.note('no data/imapp.csv: macroprudential stance marks '
                      'unset, and ACTION_RATE stays hand-calibrated '
                      '(see data/README.md)')
            return {}, {}
        stance, counts = {}, {}
        cutoff = self.as_of[:4] + {'Q1': '-03', 'Q2': '-06',
                                   'Q3': '-09', 'Q4': '-12'}[self.as_of[-2:]]
        for rec in self._vendored(path):
            try:
                code = rec['iso2'].strip().upper()
                month, family = rec['month'].strip(), rec['family'].strip()
                direction = rec['direction'].strip().lower()
            except (KeyError, AttributeError):
                self.note('imapp.csv: skipped a malformed row')
                continue
            counts[family] = counts.get(family, 0) + 1
            if code in self.panel and month <= cutoff:
                # the LAST action before the cutoff sets the stance
                prior = stance.get((code, family))
                if prior is None or prior[0] <= month:
                    stance[(code, family)] = (month, direction)
        return ({k: v[1] for k, v in stance.items()}, counts)

    # --- the classifier -----------------------------------------------------

    def board(self):
        """The whole opening state as plain data, classified from the
        series above. One dict per concern, so `ground()` is a
        transcription and the judgment is all here."""
        gap = self.credit_gap()
        dsr = self.debt_service()
        gov = self.government_credit()
        pairs, totals = self.claims()
        wb = self.reserves_and_gdp()
        crises = self.crises()
        stance, _ = self.macroprudential()
        year = int(self.as_of[:4])

        board = {'gap': gap, 'dsr': dsr, 'gov': gov, 'claims': pairs,
                 'condition': {}, 'space': {}, 'buffer': {},
                 'confidence': {}, 'exposed': set(), 'partners': set(),
                 'stress': {}, 'stance': stance, 'crises': crises}

        for c in self.panel:
            live = [k for k, s, e in crises.get(c, []) if s <= year <= e]
            past = [k for k, s, e in crises.get(c, [])
                    if e < year <= e + 2]

            # --- the condition ladder ---------------------------------
            g = gap.get(c)
            if 'banking' in live:
                board['condition'][c] = 'in-crisis'
            elif 'banking' in past:
                board['condition'][c] = 'resolved'
            elif g is None:
                board['condition'][c] = 'calm'
                self.note(f'{c}: no credit-gap series at {self.as_of} '
                          f'— opening calm by default')
            elif g >= self.BOOM_GAP:
                board['condition'][c] = 'boom'
            elif (g <= self.STRAIN_GAP
                  or (dsr.get(c) or 0) >= self.STRAIN_DSR):
                board['condition'][c] = 'strained'
            else:
                board['condition'][c] = 'calm'

            # --- the fiscal-space ladder ------------------------------
            d = gov.get(c)
            board['space'][c] = ('space-ample' if d is None or d <= self.SPACE_AMPLE
                                 else 'space-tight' if d <= self.SPACE_TIGHT
                                 else 'space-exhausted')

            # --- the buffer -------------------------------------------
            res = wb.get(c, {}).get('FI.RES.TOTL.CD')
            gdp = wb.get(c, {}).get('NY.GDP.MKTP.CD')
            if res and gdp:
                pct = 100.0 * res / gdp
                b = int(round(1 + pct / self.BUFFER_PER_PCT))
            else:
                b = self.BUFFER_MIN + 2
                self.note(f'{c}: no reserves/GDP at {year} — buffer defaulted')
            if c in self.ANCHORS:
                b = max(b, self.ANCHOR_BUFFER)
            elif c in self.MONETARY_UNION:
                b = max(b, self.UNION_BUFFER)
            board['buffer'][c] = max(self.BUFFER_MIN, min(self.BUFFER_MAX, b))

            # --- the confidence ladder --------------------------------
            r = dsr.get(c)
            board['confidence'][c] = (
                'in-default' if 'debt' in live else
                'shut-out' if 'currency' in live else
                'wary' if r is not None and r >= self.WARY_DSR else
                'funding-open')

            # --- the election's input ---------------------------------
            stress = 0
            if g is not None:
                stress += max(0, int(round(g)))            # boom risk
            if r is not None:
                stress += max(0, int(round(r - 10))) * 2   # debt burden
            if d is not None and d > self.SPACE_TIGHT:
                stress += 3                                # no room to act
            stress += 10 * len(live)
            board['stress'][c] = max(1, stress)

        # --- the exposure matrix --------------------------------------
        for (a, b), v in pairs.items():
            total = totals.get(a)
            big = v >= self.EXPOSURE_FLOOR_USD_MN
            material = (total and
                        1000.0 * v / total >= self.EXPOSURE_SHARE_PERMILLE)
            if big and material:
                board['exposed'].add((a, b))
            if (v >= self.PARTNER_FLOOR_USD_MN
                    and pairs.get((b, a), 0) >= self.PARTNER_FLOOR_USD_MN
                    and a < b):
                board['partners'].add((a, b))
        if not pairs:
            self.note('no consolidated banking statistics for this panel '
                      '— no exposures, so no contagion channel and no '
                      'swap-line eligibility')
        return board

    # --- the stakes ---------------------------------------------------------

    #: what the closing state is worth to whom. Weights are FIRST
    #: GUESSES; the structure is not — each line says something the
    #: board itself asserts.
    W_OWN_DEFAULT = -40      # no sovereign plays for its own default
    W_MARKET_DEFAULT = -25   # ...and the creditor loses too
    W_RESOLVE = 30           # closing one's own crisis
    W_RESTRUCTURE = -10      # restructuring is a defeat, not a plan
    W_CONTAGION = -15        # a creditor plays against its obligor's crisis
    W_ACCESS = 10            # the market plays for a funded relationship
    W_PROGRAM = 10           # the Fund plays for its programme

    def motives(self, board):
        """The stake table, derived from the board rather than curated:
        [(actor, (fluent, *args), worth)].

        The cameo topic derives most of its motives from the record too
        — an aggressor of record plays for its occupation, a sanctioned
        state plays for relief. The same idea, on a board where the
        stakes are balance-sheet facts: you play against your own
        default, and against the crisis of anyone you have lent to."""
        out = []
        stressed = max(board['stress'], key=board['stress'].get, default=None)
        for c in self.panel:
            name = self.pddl_name(c)
            out.append((name, ('in-default', 'creditors', name),
                        self.W_OWN_DEFAULT))
            out.append((name, ('restructured', name), self.W_RESTRUCTURE))
            out.append(('creditors', ('in-default', 'creditors', name),
                        self.W_MARKET_DEFAULT))
            if board['condition'][c] == 'in-crisis':
                out.append((name, ('resolved', name), self.W_RESOLVE))
        # a creditor is on the hook for its obligor: the exposure IS the
        # stake, and it is what makes contagion cost somebody something
        for a, b in sorted(board['exposed']):
            out.append((self.pddl_name(a), ('in-crisis', self.pddl_name(b)),
                        self.W_CONTAGION))
        if stressed:
            out.append(('creditors',
                        ('funding-open', 'creditors', self.pddl_name(stressed)),
                        self.W_ACCESS))
            out.append(('imf', ('program', 'imf', self.pddl_name(stressed)),
                        self.W_PROGRAM))
        return out

    # --- the instance -------------------------------------------------------

    def ground(self, domain_path, doctrine):
        """The board, written straight into the task's init state.

        `doctrine` is the topic's threshold table, inlined into the PDDL
        before parsing (the upstream compiler will not mix two fluents
        in one numeric comparison, so the named constants cannot survive
        as fluents)."""
        text = Path(domain_path).read_text()
        for name, v in doctrine.items():
            text = re.sub(r'^\s*\(%s\)\s*(?:;.*)?\n' % re.escape(name),
                          '', text, flags=re.M)
            text = text.replace(f'({name})', str(v))

        task = PDDLReader().parse_problem_string(text, None)
        task.name = f'macrofin-{self.as_of}'
        b = self.board()

        country_t, inst_t = task.user_type('country'), task.user_type('institution')
        obj = {c: Object(self.pddl_name(c), country_t) for c in self.panel}
        obj.update({i: Object(i, inst_t) for i in self.INSTITUTIONS})
        task.add_objects(list(obj.values()))

        hold = lambda fluent, *names: task.set_initial_value(
            task.fluent(fluent)(*(obj[n] for n in names)), True)

        for c in self.panel:
            task.set_initial_value(task.fluent('buffer')(obj[c]),
                                   b['buffer'][c])
            hold(b['condition'][c], c)
            hold(b['space'][c], c)
            hold(b['confidence'][c], 'creditors', c)
            if c in self.ANCHORS:
                hold('anchor', c)
            if c in self.FX_DEBT:
                hold('fx-debt', c)
            if c not in self.CLOSED_ACCOUNT:
                hold('open-account', c)
            if self.PEGS.get(c) in obj:
                hold('pegged', c, self.PEGS[c])
            # the standing macroprudential stance, where iMaPP said so
            for family, fluent in (('capital', 'tight-capital'),
                                   ('borrower', 'tight-borrower'),
                                   ('liquidity', 'tight-liquidity'),
                                   ('fx', 'tight-fx')):
                if b['stance'].get((c, family)) == 'tighten':
                    hold(fluent, c)

        # the Fund runs programmes; the funding market does not
        hold('program-provider', 'imf')

        for a, c in b['exposed']:
            hold('exposed', a, c)
        for a, c in b['partners']:
            hold('partners', a, c)
            hold('partners', c, a)

        # what the encodings read as data, carried on the task the way
        # the cameo grounder carries its records
        task.stress_record = {self.pddl_name(c): n
                              for c, n in b['stress'].items()}
        task.motive_record = self.motives(b)
        task.board_record = b
        task.grounder_notes = list(self._notes)
        return task
