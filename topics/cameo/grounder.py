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
the frequency and motive families read); with
history_weeks=N it walks N past windows (_estimate, below):
task.freq_record prices per-root rarity from the archive's own event
volume and task.transition_record carries the week-over-week ladder
moves the driver dumps as net drift (driftRate/2);
everything feeds the solver directly, no file in between. A per-day
aggregates cache (agg*.json beside the zips) means each daily export
is parsed once ever — the walks are I/O-free once warm.

The classification judgment lives in the class itself — pure
integer-comparison rules over the window's raw aggregates
(_verdict / window_relations): the DYNAMIC opening
state — ladder levels, talks, cooperative partnerships, discontent,
war footings, the aggressor of record — is inferred here and
written STRAIGHT into the task's initial state, so the solver
starts from a finished board and validation and narration see the
same world by construction. All thresholds, and the week they were
calibrated on, are documented at the classifier. One classification
path serves everything: ground() and window_relations (the
estimates) judge a window with the same rules.
Relations are set symmetrically (both directions get the same status),
matching the behaviour space's symmetric-dyad assumption. A 'cooperative'
verdict folds to neutral on the security ladder and joins the
(partners ...) tie instead.

On top of the data-derived relations, the grounding sets the cameo
conventions from curated tables on the class (modelling knobs, not
measurements — edit them in place or override them in a subclass):
  major-power / strike-reach / adjacent / allied / revisionist   static traits
  (= (economy c) n)      max(2, round((log2(GDP$B) + 2*log2(milex$B)) / 3.5))
                         — a war-capability ladder: 2:1 milex:GDP log blend
  (sanctions s t)        standing sanctions regimes (directed)
  (partners a b)         standing trade ties (symmetric): the curated
                         table plus every dyad whose event signal reaches
                         the 'cooperative' verdict
  (dependent a b)        dependence asymmetry (directed): "a needs b more"
  (talks s t)            open channels on tense-or-worse dyads where the
                         consult share (CAMEO root 04) clears the talks
                         threshold (window_relations)
  one population group per country; (discontent ...) where protest events
                         (root 14) clear the protest share and floor
                         (ground()) of the country's event volume
  (mobilized c)          for countries currently party to an in-conflict
                         dyad: whoever is at war is on a war footing

Country objects are named by full country name (USA -> united-states,
see COUNTRY_NAMES), so timelines and briefs read naturally.
"""

import csv
import io
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
import zipfile
from collections import defaultdict, namedtuple
from datetime import date, timedelta
from pathlib import Path

from unified_planning.io import PDDLReader
from unified_planning.model import Object

# A GKG row's themes/locations lists are one field each and on a busy
# day run past csv's default 128 KB cap — the reader then raises
# csv.Error mid-iteration, which no per-row guard can catch and which
# takes the whole grounding with it. The limit is process-global, so
# raise it once, here, as high as this platform's C long allows.
for _lim in (sys.maxsize, 2 ** 31 - 1, 2 ** 27):
    try:
        csv.field_size_limit(_lim)
        break
    except OverflowError:
        continue

# GDELT 1.0 daily export, 0-based column indices
COL_SQLDATE, COL_A1_COUNTRY, COL_A2_COUNTRY = 1, 7, 17
COL_CODE, COL_ROOT, COL_QUAD, COL_GOLDSTEIN = 26, 28, 29, 30
COL_ARTICLES = 33

# one window of the archive, one bucket walk (GdeltGrounder.window):
# the raw material every later judgment reads
Window = namedtuple('Window', 'dyads protests volume codes')


class GroundingCoverageError(RuntimeError):
    """The archive could not be read for days a grounding depends on.

    A missing day contributes ZERO events to its window, and a window
    thin enough defaults every dyad to neutral -- so an unreadable
    archive does not fail, it fabricates a plausible peaceful board.
    This error is the refusal that prevents that: grounding a
    historical window (one old enough that GDELT must have published
    every file) raises it rather than stating a world it did not
    read. ground(allow_incomplete=True) accepts the degraded board
    explicitly, and task.coverage_record says what it stood on."""


# _fetch's classification of an absent file, decided where the HTTP
# response is (a 404 is GDELT's spelling of "not published (yet)";
# anything else is a failure to read what may well exist). Internal:
# callers translate them into the coverage record or -- for the GKG,
# whose absence is documented degradation -- into None.
class _Unpublished(Exception):
    pass


class _FetchFailed(Exception):
    pass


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

    # a daily export publishes the morning after its day; only past
    # this lag is an absent file evidence of failure rather than of
    # the archive not having caught up (ground()'s coverage gate)
    PUBLICATION_LAG_DAYS = 2

    # the doctrine constants: every numeric threshold and toll the
    # domain's preconditions and effects read BY NAME (domain.pddl
    # declares them in its :functions block — the names are the
    # domain's; only their values live here). aspplanner cannot mix
    # two fluents on one numeric side, so ground() substitutes
    # the values textually before compilation: the declarations are
    # dropped and every use becomes its number — the compiled task is
    # byte-identical to one written with bare literals
    DOCTRINE = {
        'sanctions-reach':    2,  # a sanctioner may stand at most this far below its target
        'mobilization-floor': 2,  # the chest a war footing needs
        'war-chest':          3,  # the chest an invasion or a war entry needs
        'strike-chest':       4,  # the deeper chest long-range strikes need
        'campaign-chest':     2,  # the chest a sustained offensive needs
        'deterrence-margin':  1,  # the edge that overrides a mobilized defender
        'spare-point':        1,  # patronage and concession need a point to give
        'capacity-ceiling':   9,  # recovery stops here
        'exhaustion':         0,  # the empty chest: surrender, occupation, liberation
        'heavy-toll':         2,  # what war and weaponized dependency cost a side
        'light-toll':         1,  # what ordinary coercion and upkeep cost
        'tribute':            1,  # the point that changes hands
        'recovery-rate':      1,  # what a week of rebuilding buys
    }

    MIN_DYAD_EVENTS = 25     # thinner dyads re-read a longer window (the
                             # fetch trigger and the classification gate
                             # in window_relations — one source of truth)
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
        "IRQ": "iraq", "AZE": "azerbaijan", "ARM": "armenia",
        "JOR": "jordan", "LBN": "lebanon",
        "SYR": "syria", "MEX": "mexico", "PHL": "philippines",
        "AUS": "australia",
    }

    # --- validity-dated curated entries -------------------------------
    # Several curated tables state facts OF AN ERA, not of the world as
    # such: an alliance signed in 2024, a sanctions regime lifted in
    # 2016 and reimposed in 2020. A grounding is anchored at `as_of`,
    # so any entry in the tables below may carry a validity span —
    # (record, valid_from, valid_to), ISO dates or None for open-ended
    # — and __init__ filters each table down to the entries whose span
    # covers as_of, shadowing the class table with the filtered
    # instance view in the classic shape (set / dict / list) every
    # reader already expects. Bare records (no span) are valid always,
    # so a subclass overriding a table in the plain old shape keeps
    # working. Dates are era-level — month precision is plenty: the
    # tables are editorial, and what a backtest needs is that a 2019
    # board not carry 2022's sanctions, not the day a measure entered
    # force.

    # --- curated trait tables (modelling knobs, CAMEO/ISO-3 codes) ---

    # great-power standing (P5-style; the encodings read this for
    # shared-orbit geometry and restraint pricing)
    MAJOR_POWERS = {"USA", "CHN", "RUS", "GBR", "FRA"}

    # beyond-border strike capability WITHOUT great-power standing:
    # regional missile and air forces that have actually reached
    # non-adjacent targets. Feeds the domain's strike-reach trait
    # (strike's gate since cameo v17) alongside every major power —
    # under the v16 gates the June 2025 Iran-Israel war was literally
    # unexpressible: no border, no P5 standing, no war beat.
    # Editorial, like MAJOR_POWERS
    STRIKE_REACH = {"ISR", "IRN", "IND", "PAK", "PRK"}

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
        ("ARM", "AZE"), ("ARM", "TUR"), ("ARM", "GEO"), ("ARM", "IRN"),
        ("AZE", "GEO"), ("AZE", "TUR"), ("AZE", "RUS"),
        ("ISR", "EGY"), ("ISR", "JOR"), ("ISR", "LBN"), ("ISR", "SYR"),
        ("USA", "CAN"), ("USA", "MEX"),
    ]}

    # mutual-defence-grade alignments (NATO abbreviated to common
    # members). The dated entries are treaties with a date of their
    # own: Moscow and Pyongyang signed mutual defence in June 2024;
    # Yerevan froze its CSTO participation in February 2024
    ALLIED = [frozenset(p) for p in [
        ("USA", "POL"), ("USA", "GBR"), ("USA", "FRA"), ("USA", "DEU"),
        ("USA", "CAN"), ("USA", "TUR"), ("USA", "JPN"), ("USA", "KOR"),
        ("USA", "PHL"), ("USA", "AUS"), ("USA", "ISR"),
        ("GBR", "FRA"), ("GBR", "POL"), ("FRA", "DEU"), ("DEU", "POL"),
        ("RUS", "BLR"),
        ("CHN", "PRK"), ("CHN", "PAK"),
    ]] + [
        (frozenset(("RUS", "PRK")), "2024-06-19", None),
        (frozenset(("RUS", "ARM")), None, "2024-02-23"),
    ]

    # aggressor of record for STANDING wars, directed (initiator,
    # victim): a war already running when the window opens carries no
    # in-window attack to set the domain's (initiated ...) mark, so
    # ground() seeds it from this table wherever the verdict still
    # reads in-conflict — the on-record victim of a standing war is
    # then not condemnable (cameo-v15's condemn-aggression guard).
    # Standing wars among the usual scenario actors only; extend as
    # needed. Dated from Crimea: the mark is verdict-gated anyway (it
    # seeds only where the window still reads in-conflict), but a
    # 2013 board should not carry it at all
    WAR_AGGRESSORS = [(("RUS", "UKR"), "2014-02-20", None)]

    # standing rivalries the event stream undercounts: enmity that
    # lives in arms flows and severed embassies rather than weekly
    # headlines, so a quiet week reads 'cooperative' — and once
    # crowned Ukraine the honest broker of a US-Iran mediation. The
    # window verdict never reads BETTER than this floor, and no
    # partnership is minted across the dyad. Editorial, like
    # WAR_AGGRESSORS — extend in place; each record is
    # ((sorted ISO pair), floor), dated like every curated table
    RIVAL_FLOORS = [
        # Tehran arms Russia's war on Ukraine; Kyiv severed relations
        # over the drones (September 2022)
        (((("IRN", "UKR")), 'hostile'), "2022-09-23", None),
    ]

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
    # asymmetry, so severing them stays symmetric pain. Moscow's
    # stark tilt toward Beijing is a fact of the sanctions era, not
    # of the 2010s — dated accordingly
    DEPENDENT = [
        ("BLR", "RUS"), ("PRK", "CHN"),
        ("CAN", "USA"), ("MEX", "USA"),
        ("AUS", "CHN"), ("KOR", "CHN"), ("TWN", "CHN"), ("VNM", "CHN"),
        ("POL", "DEU"),
        (("RUS", "CHN"), "2022-03-01", None),
    ]

    # standing sanctions regimes, directed (imposer, target); major
    # long-running programmes only — the point is that the world does
    # not start sanctions-free, not completeness. Dated where the
    # regime has an era: the Russia programmes begin with Crimea; the
    # western Belarus measures were suspended or lifted mid-decade
    # (Washington October 2015, the EU February 2016, Ottawa mid-2017)
    # and returned after the August 2020 election; the E3's Iran
    # sanctions ran from 2010 to JCPOA Implementation Day and returned
    # with the 2022 drone-transfer measures (the 2025 snapback keeps
    # that end open), while Washington's and Ottawa's core programmes
    # stood throughout
    SANCTIONS = [
        # Russia, from Crimea on
        (("USA", "RUS"), "2014-03-17", None),
        (("GBR", "RUS"), "2014-03-17", None),
        (("FRA", "RUS"), "2014-03-17", None),
        (("DEU", "RUS"), "2014-03-17", None),
        (("POL", "RUS"), "2014-03-17", None),
        (("CAN", "RUS"), "2014-03-17", None),
        (("JPN", "RUS"), "2014-03-17", None),
        (("AUS", "RUS"), "2014-03-17", None),
        (("UKR", "RUS"), "2014-08-14", None),
        (("RUS", "UKR"), "2015-12-30", None),
        # Belarus: two eras with a lull between
        (("USA", "BLR"), None, "2015-10-29"),
        (("USA", "BLR"), "2021-04-19", None),
        (("GBR", "BLR"), None, "2016-02-25"),
        (("GBR", "BLR"), "2020-10-02", None),
        (("FRA", "BLR"), None, "2016-02-25"),
        (("FRA", "BLR"), "2020-10-02", None),
        (("DEU", "BLR"), None, "2016-02-25"),
        (("DEU", "BLR"), "2020-10-02", None),
        (("POL", "BLR"), None, "2016-02-25"),
        (("POL", "BLR"), "2020-10-02", None),
        (("CAN", "BLR"), None, "2017-06-15"),
        (("CAN", "BLR"), "2020-09-29", None),
        # North Korea: standing through the whole record
        ("USA", "PRK"), ("JPN", "PRK"), ("KOR", "PRK"), ("AUS", "PRK"),
        # Iran
        ("USA", "IRN"), ("CAN", "IRN"),
        (("GBR", "IRN"), "2010-07-26", "2016-01-16"),
        (("GBR", "IRN"), "2022-10-17", None),
        (("FRA", "IRN"), "2010-07-26", "2016-01-16"),
        (("FRA", "IRN"), "2022-10-17", None),
        (("DEU", "IRN"), "2010-07-26", "2016-01-16"),
        (("DEU", "IRN"), "2022-10-17", None),
    ]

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
        "ARM": "AM", "JOR": "JO", "LBN": "LE", "SYR": "SY", "MEX": "MX",
        "PHL": "RP", "AUS": "AS",
    }

    # what a dyad's news being ABOUT something implies each side plays
    # for (_motives): economy-themed coverage clearing this share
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
        # Tehran's arms-and-sanctions partnership with Moscow is a
        # fact of the war era the event stream undercounts
        ((("IRN", "partners", ("IRN", "RUS"), 10)), "2022-07-01", None),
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
        "PAK": 370, "EGY": 350, "UKR": 190, "AZE": 78, "BLR": 75,
        "PRK": 30, "ARM": 26,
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
        "PAK": 10, "IRN": 8, "EGY": 6, "AZE": 5, "PRK": 5,
        "ARM": 1.7, "BLR": 1.5,
    }
    DEFAULT_MILEX_BILLIONS = 5   # unlisted countries: minor-military default

    # the two tables above are ~2025-era readings; for a window before
    # a cutoff the era's own figures stand in (IMF nominal GDP and
    # SIPRI milex of the era, same rough precision). The log ladder
    # forgives error but not a tripling: Ukraine's war-era budget must
    # not arm a 2021 board. Cutoffs are applied newest first, so the
    # OLDEST applicable era wins per country; a country an era does
    # not name keeps the nearest newer figure, which on the log
    # ladder is the same rung.
    ECONOMY_VINTAGES = [
        ("2022-02-24", {   # the pre-invasion world, ~2021 figures
            "GDP": {"USA": 23300, "CHN": 17800, "JPN": 5000,
                    "DEU": 4300, "IND": 3200, "GBR": 3140,
                    "FRA": 2960, "CAN": 2000, "RUS": 1840,
                    "KOR": 1810, "TUR": 820, "TWN": 775, "POL": 680,
                    "ISR": 490, "EGY": 400, "IRN": 360, "PAK": 350,
                    "UKR": 200, "BLR": 68, "AZE": 55, "PRK": 28,
                    "ARM": 14},
            "MILEX": {"USA": 801, "CHN": 293, "GBR": 68, "RUS": 66,
                      "FRA": 57, "DEU": 56, "JPN": 54, "KOR": 50,
                      "IND": 77, "CAN": 26, "IRN": 25, "ISR": 24,
                      "TUR": 15.5, "POL": 13, "TWN": 13, "PAK": 11,
                      "UKR": 5.9, "PRK": 5, "EGY": 4.5, "AZE": 2.7,
                      "BLR": 0.8, "ARM": 0.7},
        }),
        ("2020-01-01", {   # the late 2010s, where a figure sits on a
                           # different rung than its 2021 reading
            "GDP": {"USA": 20500, "CHN": 13900, "IND": 2700,
                    "RUS": 1660, "TUR": 780, "UKR": 130},
            "MILEX": {"USA": 649, "CHN": 250, "IND": 66, "RUS": 61,
                      "TUR": 19, "UKR": 4.8},
        }),
    ]

    def __init__(self, countries, days=7, as_of=None):
        """countries: CAMEO/ISO-3 codes or full names, either form.
        as_of: ISO date (or datetime.date) anchoring the lookback window
        (default: today) — makes calibration and regeneration runs
        reproducible from the cache."""
        self.countries = [self.to_code(c) for c in countries]
        self.pairs = [tuple(sorted((a, b)))
                      for i, a in enumerate(self.countries)
                      for b in self.countries[i + 1:]]
        self.days = days
        self.as_of = (date.fromisoformat(as_of) if isinstance(as_of, str)
                      else as_of) or date.today()
        # the era's view of every dated table, in the classic shape
        # its readers expect (see "validity-dated curated entries"
        # above) — instance views shadow the class tables, so every
        # reader and subclass override keeps working unchanged
        self.ALLIED = {frozenset(p) for p in self._active(self.ALLIED)}
        self.WAR_AGGRESSORS = set(self._active(self.WAR_AGGRESSORS))
        self.SANCTIONS = set(self._active(self.SANCTIONS))
        self.DEPENDENT = set(self._active(self.DEPENDENT))
        self.MOTIVES = list(self._active(self.MOTIVES))
        self.RIVAL_FLOORS = (dict(self.RIVAL_FLOORS)
                             if isinstance(self.RIVAL_FLOORS, dict)
                             else dict(self._active(self.RIVAL_FLOORS)))
        gdp, milex = dict(self.GDP_BILLIONS), dict(self.MILEX_BILLIONS)
        for cutoff, era in sorted(self.ECONOMY_VINTAGES, reverse=True):
            if self.as_of < date.fromisoformat(cutoff):
                gdp.update(era.get('GDP', {}))
                milex.update(era.get('MILEX', {}))
        self.GDP_BILLIONS, self.MILEX_BILLIONS = gdp, milex
        self._window_cache = {}  # one read per window (window()):
                                 # ground(), the relations and the
                                 # walk all share it
        self._day_cache = {}     # per-publish-day buckets (_day_buckets)
        self.coverage = {}       # export day -> 'cached'|'fetched'|
                                 # 'unpublished'|'failed': every archive
                                 # day this instance tried to read and
                                 # how it went. ground() gates on it and
                                 # attaches it as task.coverage_record

    # --- the era filter (validity-dated curated entries, above) -----------

    @staticmethod
    def _dated(entry):
        """(record, valid_from, valid_to) from a table entry. A dated
        entry is a 3-tuple whose record is itself composite and whose
        span is ISO strings or None; anything else is a bare record,
        valid always."""
        if (isinstance(entry, tuple) and len(entry) == 3
                and isinstance(entry[0], (tuple, frozenset))
                and all(e is None or isinstance(e, str)
                        for e in entry[1:])):
            return entry
        return entry, None, None

    def _active(self, table):
        """The records of a possibly-dated table whose validity span
        covers as_of — valid_from inclusive, valid_to exclusive."""
        out = []
        for entry in table:
            record, frm, to = self._dated(entry)
            if ((frm is None or date.fromisoformat(frm) <= self.as_of)
                    and (to is None
                         or self.as_of < date.fromisoformat(to))):
                out.append(record)
        return out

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

    def _http_get(self, url):
        """The raw download -- the one seam between this class and the
        network. A test (or a proxy-bound variant) overrides this and
        nothing else; classification of what a failure MEANS stays in
        _download, where the policy is."""
        with urllib.request.urlopen(url, timeout=90) as resp:
            return resp.read()

    def _download(self, url, cached):
        """Download url into the cache path, atomically. Raises
        _Unpublished on HTTP 404 (GDELT has no such file, yet or
        ever), _FetchFailed on everything else -- the distinction
        ground()'s coverage gate turns into lag-tolerance vs error.
        The temp-file rename is what keeps an interrupted run from
        leaving a corrupt zip a later run would trust."""
        try:
            data = self._http_get(url)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                print(f"  {cached.name}: not published", file=sys.stderr)
                raise _Unpublished(cached.name) from e
            raise _FetchFailed(f"{cached.name}: HTTP {e.code}") from e
        except Exception as e:
            raise _FetchFailed(f"{cached.name}: {e}") from e
        part = cached.with_name(cached.name + ".part")
        part.write_bytes(data)
        os.replace(part, cached)

    def _fetch(self, url, name):
        """(raw CSV bytes, 'cached'|'fetched') for a GDELT file,
        downloading into the cache on miss. Raises _Unpublished /
        _FetchFailed when the file cannot be had. A corrupt cached
        zip -- the residue of an interrupted run predating the atomic
        write -- is deleted and refetched once rather than trusted."""
        self.CACHE_DIR.mkdir(exist_ok=True)
        cached = self.CACHE_DIR / name
        status = 'cached'
        if not cached.exists():
            self._download(url, cached)
            status = 'fetched'
        try:
            with zipfile.ZipFile(cached) as zf:
                return zf.read(zf.namelist()[0]), status
        except zipfile.BadZipFile:
            if status == 'fetched':
                raise _FetchFailed(f"{name}: corrupt download")
            cached.unlink()
            self._download(url, cached)
            try:
                with zipfile.ZipFile(cached) as zf:
                    return zf.read(zf.namelist()[0]), 'fetched'
            except zipfile.BadZipFile:
                raise _FetchFailed(f"{name}: corrupt download")

    # one parse per daily file, ever: each publish day's rows for this
    # panel, bucketed by EVENT date (daily files carry re-mentions of
    # older events, and different consumers cut the tail differently),
    # persisted as a small JSON beside the zips. Any window of any
    # width is then a sum over buckets — ground() and the history
    # estimator read the same numbers by construction.
    AGG_CACHE_VERSION = 2   # v2: + 'codes' (full CAMEO code, article
                            # salience) — the motive layer's raw material

    def _day_buckets(self, day):
        """{event_date(int): {'dyads': {(a,b): [n, gsum, q3, q4, c04]},
        'roots': {(a, b, root): n} (domestic folds to (a, a, root)),
        'codes': {(a, b, code): [n, articles]} (full CAMEO code, same
        keying), 'volume': {a: n}}} for one publish day, this panel;
        None when GDELT has no file for the day. Disk-cached per
        panel; a miss costs the file's one parse ever — volume counts
        every row the panel actors initiate, dyad stats need both
        ends on the panel, domestic events fold onto the actor."""
        if day in self._day_cache:
            return self._day_cache[day]
        panel = '-'.join(sorted(self.countries))
        cached = (self.CACHE_DIR /
                  f"agg{self.AGG_CACHE_VERSION}-{panel}-{day}.json")
        if cached.exists():
            self.coverage.setdefault(day, 'cached')
            with open(cached) as f:
                stored = json.load(f)
            buckets = {int(ed): {t: (tbl if t == 'volume' else
                                     {tuple(k.split('|')): v
                                      for k, v in tbl.items()})
                                 for t, tbl in b.items()}
                       for ed, b in stored.items()}
        else:
            try:
                raw, status = self._fetch(self.GDELT_URL.format(day=day),
                                          f"{day}.export.CSV.zip")
            except _Unpublished:
                self.coverage.setdefault(day, 'unpublished')
                self._day_cache[day] = None
                return None
            except _FetchFailed as e:
                print(f"  {e}", file=sys.stderr)
                self.coverage.setdefault(day, 'failed')
                self._day_cache[day] = None
                return None
            self.coverage.setdefault(day, status)
            wanted = set(self.countries)
            buckets = {}
            reader = csv.reader(
                io.TextIOWrapper(io.BytesIO(raw), encoding="latin-1"),
                delimiter="\t")

            for row in reader:
                try:
                    a, b = row[COL_A1_COUNTRY], row[COL_A2_COUNTRY]
                    if a not in wanted:
                        continue
                    ed = int(row[COL_SQLDATE])
                    root = row[COL_ROOT]
                    bkt = buckets.setdefault(
                        ed, {'dyads': {}, 'roots': {}, 'codes': {},
                             'volume': {}})
                    bkt['volume'][a] = bkt['volume'].get(a, 0) + 1
                    if b in (a, ""):
                        key = (a, a, root)
                        bkt['roots'][key] = bkt['roots'].get(key, 0) + 1
                        cell = bkt['codes'].setdefault(
                            (a, a, row[COL_CODE]), [0, 0])
                        cell[0] += 1
                        cell[1] += int(row[COL_ARTICLES])
                        continue
                    if b not in wanted:
                        continue
                    key = (a, b, root)
                    bkt['roots'][key] = bkt['roots'].get(key, 0) + 1
                    cell = bkt['codes'].setdefault(
                        (a, b, row[COL_CODE]), [0, 0])
                    cell[0] += 1
                    cell[1] += int(row[COL_ARTICLES])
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
            self.CACHE_DIR.mkdir(exist_ok=True)
            with open(cached, 'w') as f:
                json.dump({ed: {t: (tbl if t == 'volume' else
                                    {'|'.join(k): v for k, v in tbl.items()})
                                for t, tbl in b.items()}
                           for ed, b in buckets.items()}, f)
        self._day_cache[day] = buckets
        return buckets

    def window(self, anchor=None, days=None):
        """Everything one window of the archive says, read in one
        pass and memoized — the raw material every later judgment
        shares (Window, above): `dyads` — per symmetric pair, event
        count, Goldstein sum, quad-3/4 counts, consult (root 04)
        count; `protests` — within-country protest (root 14) events
        per country; `volume` — each country's event volume as
        actor; `codes` — occurrence count and article salience per
        (actor, target, full CAMEO code), domestic events on (a, a)
        (the motive layer's raw material: the 10xx/13xx subtypes
        carry the content of demands and threats, the article counts
        how loudly the world reported them). Daily files carry
        re-mentions of older events, and the tables split on how
        they tolerate them: state estimation (dyads, protests,
        volume) keeps twice the window's event dates, occurrence
        counting (codes) keeps the window itself — how often a
        class OCCURRED, so a re-mention is not an event.
        anchor=None means the instance window."""
        days = self.days if days is None else days
        anchor = anchor or self.as_of
        if (anchor, days) not in self._window_cache:
            occurred = int((anchor - timedelta(days=days))
                           .strftime("%Y%m%d"))
            mentioned = int((anchor - timedelta(days=2 * days))
                            .strftime("%Y%m%d"))
            w = Window(defaultdict(lambda: [0, 0.0, 0, 0, 0]),   # n, gold sum, q3, q4, c04
                       defaultdict(int), defaultdict(int), {})
            for i in range(1, days + 1):
                buckets = self._day_buckets(
                    (anchor - timedelta(days=i)).strftime("%Y%m%d"))
                for ed, bkt in (buckets or {}).items():
                    if ed < mentioned:
                        continue
                    for pair, row in bkt['dyads'].items():
                        stats = w.dyads[pair]
                        for j, v in enumerate(row):
                            stats[j] += v
                    for c, n in bkt['volume'].items():
                        w.volume[c] += n
                    for (a, b, root), n in bkt['roots'].items():
                        if root == "14" and b == a:
                            w.protests[a] += n
                    if ed >= occurred:
                        for key, (n, arts) in bkt['codes'].items():
                            cell = w.codes.setdefault(key, [0, 0])
                            cell[0] += n
                            cell[1] += arts
            self._window_cache[(anchor, days)] = w
        return self._window_cache[(anchor, days)]

    # the severity split: GDELT's root 13 pools diplomatic warnings
    # with threats of force, so 11 warnings in a pair's archive
    # licensed story threats the pair has never actually made
    # (Israel threatening China). Threats of force (CAMEO 138x/139)
    # score as their own class '13f' — the class the domain's
    # `threaten` action reads in the news feed (OBSERVABLE) — and
    # everything downstream (the frequency family's rarity weights,
    # the priors walk) speaks the split vocabulary by construction,
    # because they all read these frequencies
    def window_frequencies(self, anchor, days):
        """Observed event counts for the window of `days` ending at
        `anchor`: {(actor, target, cameo_root): count}, ISO-3 codes,
        domestic events keyed (a, a, root), roots severity-split
        ('13f' for the 138x/139 threats of force) — the window's
        full-code occurrence counts, pooled."""
        counts = defaultdict(int)
        for (a, b, code), (n, _) in self.window(anchor, days).codes.items():
            root = '13f' if code.startswith(('138', '139')) else code[:2]
            counts[(a, b, root)] += n
        return dict(counts)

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
        # GKG absence is documented degradation (motives fall back to
        # the board and the curated table), so neither outcome joins
        # the coverage gate
        try:
            raw, _ = self._fetch(self.GKG_URL.format(day=day),
                                 f"{day}.gkg.csv.zip")
        except _Unpublished:
            return None
        except _FetchFailed as e:
            print(f"  {e}", file=sys.stderr)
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
    #   CHN-UKR -1.5x/.34 but q4=16 (wk of 07-22) -> NOT in-conflict:
    #                                              war needs VOLUME —
    #                                              sixteen codings from
    #                                              coverage ABOUT
    #                                              someone else's war
    #                                              (tone grim, share
    #                                              high) crowned two
    #                                              non-belligerents;
    #                                              the real war beside
    #                                              it shows hundreds
    # Every threshold is a rational comparison cross-multiplied onto
    # raw integer counts (the Goldstein sum enters x100) — the exact
    # integer semantics the verdicts have always had.

    Q4_WAR_FLOOR = 50   # wars are LOUD: an in-conflict verdict needs
                        # this many material-conflict codings in the
                        # window, not just a share (CHN-UKR above: 16;
                        # RUS-UKR and ISR-PSE run to the hundreds)

    def _verdict(self, n, g100, q3, q4):
        """One classifiable stats row -> its verdict tier. A q4 burst
        on an otherwise positive dyad is a news artifact, not
        hostility (POL-USA above), so the q4 routes into in-conflict
        and hostile both need the tone to agree — tone alone still
        suffices for hostile. And war needs volume as well as share
        and tone (CHN-UKR above): Q4_WAR_FLOOR."""
        if (10 * q4 >= 3 * n and g100 <= -150 * n
                and q4 >= self.Q4_WAR_FLOOR):
            return 'in-conflict'
        if g100 <= -50 * n or (5 * q4 >= n and g100 <= 0):
            return 'hostile'
        if g100 <= 75 * n or 50 * q3 >= 9 * n:
            return 'tense'
        if g100 >= 175 * n and 10 * q4 < n:
            return 'cooperative'
        return 'neutral'

    def window_relations(self, anchor=None, days=None):
        """The window of `days` ending at `anchor` through the verdict
        rules, without building a task: (ladder levels per pair, talks
        pairs, partners pairs), ISO-keyed on canonical sorted pairs,
        levels dash-spelled, the curated trade table merged into the
        partners side. The single classification path — grounded
        tasks and the estimates judge a window with these rules.
        Dyads too thin to classify this window get one longer look
        (THIN_LOOKBACK_FACTOR) before defaulting to neutral, so a
        pair that merely went quiet keeps its standing level. A
        'cooperative' verdict is a partnership signal, not a security
        level: it joins the partners side and folds to neutral on the
        ladder. Channels (talks) are only meaningful on
        tense-or-worse dyads — consult share (CAMEO root 04) at
        least .20 of the pair's classified window. anchor=None means
        the instance window."""
        days = self.days if days is None else days
        anchor = anchor or self.as_of
        dyads = self.window(anchor, days).dyads
        long_dyads = {}
        if self.THIN_LOOKBACK_FACTOR > 1 and any(
                dyads.get(p, [0])[0] < self.MIN_DYAD_EVENTS
                for p in self.pairs):
            long_dyads = self.window(
                anchor, days * self.THIN_LOOKBACK_FACTOR).dyads
        ladder, talks, coop = {}, [], set()
        for p in self.pairs:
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
        levels = ('neutral', 'tense', 'hostile', 'in-conflict')
        for pair, floor in self.RIVAL_FLOORS.items():
            p = tuple(sorted(pair))
            if p in ladder and levels.index(ladder[p]) < levels.index(floor):
                ladder[p] = floor
            coop.discard(p)
        partners = sorted({tuple(sorted(pr)) for pr in self.TRADE_PARTNERS
                           if pr <= set(self.countries)} | coop)
        return ladder, sorted(talks), partners

    def _motives(self, ladder):
        """The window's motive table, [(country, fluent, args, weight)]
        in ISO codes — the rational-actor layer's directed stakes
        (the motive family prices them at the window's close). Three
        sources,
        curated winning on collision: the BOARD — a standing war
        carries occupation stakes both ways (the aggressor of record
        plays for (occupies s t), the defender against it), a standing
        sanctions regime a relief motive for its target and, where its
        stated objective is policy change (SANCTION_OBJECTIVES), a
        reform motive for the imposer; the window's NEWS — GKG theme
        motives, when the GKG is fetched, overriding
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
        # the window's NEWS: per dyad over the instance window's GKG,
        # economy-themed coverage clearing GKG_THEME_SHARE mints a
        # mutual partnership stake — on dyads the board reads below
        # hostile only; belligerents' war economies dominate their
        # coverage without anyone wanting the trade — and
        # sanctions-themed coverage deepens the standing regime's
        # relief stake. Nothing minted when the GKG is unavailable —
        # motives degrade to the board and the curated table
        totals = defaultdict(lambda: [0, 0, 0])
        for i in range(1, self.days + 1):
            data = self._gkg_day(
                (self.as_of - timedelta(days=i)).strftime("%Y%m%d"))
            for key, (arts, econ, sanc) in (data or {}).items():
                cell = totals[key]
                cell[0] += arts
                cell[1] += econ
                cell[2] += sanc
        for (a, b), (arts, econ, sanc) in sorted(totals.items()):
            if a == b or arts < self.GKG_MIN_ARTS:
                continue
            if (econ * self.GKG_THEME_SHARE >= arts
                    and ladder.get((a, b), 'neutral')
                    not in ('hostile', 'in-conflict')):
                rows[(a, "partners", (a, b))] = 10
                rows[(b, "partners", (a, b))] = 10
            if sanc * self.GKG_THEME_SHARE >= arts:
                for s, t in ((a, b), (b, a)):
                    if (s, t) in self.SANCTIONS:
                        rows[(t, "sanctions", (s, t))] = -25
        for c, fluent, args, w in self.MOTIVES:
            if c in cset and all(a in cset for a in args):
                rows[(c, fluent, args)] = w
        return [(c, f, a, w) for (c, f, a), w in sorted(rows.items())]

    # --- task assembly ----------------------------------------------------

    def ground(self, domain, history_weeks=0, allow_incomplete=False):
        """Parse the domain PDDL file into an empty task (named for
        the window: cameo-<as_of>) and write the COMPLETE opening
        state: the curated traits (the tables plus economies and
        populations — what the event stream cannot see) and the
        DYNAMIC relations the class infers itself from the window's
        aggregates (window_relations and the discontent floor — the
        same rules the estimates read): ladder
        levels, channels, earned partnerships,
        discontent, war footings and the aggressor of record. The
        solver starts from a finished board; nothing is derived
        in-program. Also attaches task.event_record (observed event
        counts, from window_frequencies — the frequency and motive
        families' raw material). history_weeks: walk
        that many past windows (_estimate) — task.freq_record
        prices per-root rarity from the walked event volume and
        task.transition_record carries the week-over-week ladder
        moves the driver dumps as net drift (driftRate/2); 0 skips
        the walk and prices rarity from the instance week alone.
        Returns the task.

        The task carries task.coverage_record -- every archive day
        this grounding read and how (cached/fetched), or why not
        (unpublished/failed). A day that FAILED, or one unpublished
        past the publication lag, means the board understates what
        happened: that raises GroundingCoverageError unless
        allow_incomplete=True accepts the degraded board (with a
        stderr warning)."""
        countries = self.countries
        w = self.window()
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

        # the named doctrine constants inlined: declaration lines
        # dropped, every use replaced by its value (DOCTRINE)
        text = open(domain, 'r').read()
        for name, v in self.DOCTRINE.items():
            text = re.sub(r'^\s*\(%s\)\s*(?:;.*)?\n' % re.escape(name),
                          '', text, flags=re.M)
            text = text.replace(f'({name})', str(v))
        task = PDDLReader().parse_problem_string(text, None)
        task.name = f'cameo-{self.as_of.isoformat()}'
        country_t, group_t = task.user_type("country"), task.user_type("group")
        objs = {c: Object(self.pddl_name(c), country_t) for c in countries}
        pops = {c: Object(self.pddl_name(c) + "-pop", group_t) for c in countries}
        task.add_objects(list(objs.values()) + list(pops.values()))

        hold = lambda fluent, *cs: task.set_initial_value(
            task.fluent(fluent)(*(objs[c] for c in cs)), True)

        for c in majors:
            hold("major-power", c)
        # beyond-border reach: every major power plus the curated
        # regional strike forces (strike's gate since cameo v17;
        # older domains lack the fluent and skip the grant)
        if any(f.name == 'strike-reach' for f in task.fluents):
            for c in sorted(cset & (self.MAJOR_POWERS | self.STRIKE_REACH)):
                hold("strike-reach", c)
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
        # the same verdict rules the estimates use, thin-dyad re-read
        # included (window_relations), applied straight to the task init
        ladder, talks, partners = self.window_relations()
        for (a, b), level in sorted(ladder.items()):
            hold(level, a, b)
            hold(level, b, a)
        for a, b in talks:
            hold("talks", a, b)
            hold("talks", b, a)
        # the curated trade table plus the partnerships earned by a
        # 'cooperative' event verdict — window_relations merges them
        for a, b in partners:
            hold("partners", a, b)
            hold("partners", b, a)
        # popular discontent: protest events (CAMEO root 14) reach 8
        # per 1000 of the country's event volume, and never off fewer
        # than 10 protest events
        for c in sorted(countries):
            if (w.protests.get(c, 0) >= 10 and 1000 * w.protests.get(c, 0)
                    >= 8 * w.volume.get(c, 0)):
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

        task.event_record = self.window_frequencies(self.as_of, self.days)
        # the motive table (curated + board-derived + GKG themes),
        # translated to task object names — the driver dumps it as
        # motive/3 facts for the motive family's campaign judgment
        task.motive_record = [
            (self.pddl_name(c), fluent,
             tuple(self.pddl_name(a) for a in args), w)
            for c, fluent, args, w in self._motives(ladder)]
        counts = pair_counts = None
        if history_weeks:
            counts, task.transition_record, pair_counts = \
                self._estimate(history_weeks)
        if counts is None:
            counts = defaultdict(int)
            pair_counts = defaultdict(lambda: defaultdict(int))
            for (a, b, root), n in task.event_record.items():
                counts[root] += n
                if a != b:
                    pair_counts[tuple(sorted((a, b)))][root] += n
        # per-root rarity of the record — the driver dumps it as
        # rootRate/2, the frequency family's data-derived base rates:
        # the commonest root in the record costs 1 and every halving
        # of a root's observed volume costs one more, capped at 8;
        # priced from the walked history when a walk ran, else from
        # the instance week alone. Roots the record never shows are
        # absent — the driver completes the table over the domain's
        # own vocabulary at the cap
        top = max(counts.values(), default=0)
        task.freq_record = {root: min(8, 1 + round(math.log2(top / k)))
                            for root, k in counts.items() if k > 0}

        # the same rarity read PER DYAD, for the frequency family's
        # dyad-relative price (rootRateOn/4, opt-in at -c dyad_rarity=1).
        # Not the pair's own commonest root as the denominator -- that
        # punishes a pair with one dominant root, so a dyad whose week
        # is mostly consultation ends up paying MORE for a strike than
        # the board-wide rate charges. The denominator is what the
        # board's own split predicts for a pair of this size: a class
        # the pair runs at or above the board's share costs 1, and
        # every halving below that expectation costs one more, capped
        # at 8 like its board-wide sibling. So "rare" means rare FOR
        # THESE TWO, which is the question the family meant to ask.
        grand = sum(counts.values())
        task.dyad_freq_record = {}
        for pair, row in (pair_counts or {}).items():
            tot = sum(row.values())
            if not (tot and grand):
                continue
            for root, k in row.items():
                if k <= 0:
                    continue
                expected = tot * counts.get(root, 0) / grand
                w = (1 if expected <= 0
                     else max(1, min(8, 1 + round(math.log2(expected / k)))))
                task.dyad_freq_record[(pair[0], pair[1], root)] = w

        # last, so it judges every read this grounding made -- the
        # instance window, the relations, and the walk alike
        self._check_coverage(allow_incomplete)
        task.coverage_record = dict(sorted(self.coverage.items()))
        return task

    def _check_coverage(self, allow_incomplete):
        """The coverage gate: refuse (or explicitly accept) a board
        grounded on an archive that could not be read. 'failed' is
        always a hole; 'unpublished' is one only past the publication
        lag, where GDELT must have the file and 404 means the read --
        not the archive -- fell short."""
        stale = (date.today()
                 - timedelta(days=self.PUBLICATION_LAG_DAYS)
                 ).strftime('%Y%m%d')
        missing = sorted(
            d for d, s in self.coverage.items()
            if s == 'failed' or (s == 'unpublished' and d <= stale))
        if not missing:
            return
        detail = ', '.join(f'{d} ({self.coverage[d]})' for d in missing)
        if allow_incomplete:
            print(f"  WARNING: grounding on incomplete archive "
                  f"coverage -- missing {detail}. The board "
                  f"understates what happened.", file=sys.stderr)
            return
        raise GroundingCoverageError(
            f"the archive could not be read for {len(missing)} day(s) "
            f"this grounding depends on: {detail}. A missing day "
            f"contributes zero events, so the board would understate "
            f"what happened rather than fail. Retry if the failures "
            f"look transient, or pass allow_incomplete=True to "
            f"ground() to accept the degraded board explicitly.")

    # --- the history walk (the data-derived rates) -------------------------

    def _estimate(self, history_weeks):
        """(root event counts, ladder transitions, per-dyad root counts)
        for the walk — raw integers: {root: n}, the archive's per-root
        event volume; {from-level: {to-level: n}}, each dyad's
        week-over-week ladder move (persistence included), pooled per
        from-level; and {(a, b): {root: n}} on canonical sorted pairs,
        the same volume kept per dyad instead of pooled over the board,
        which is what the dyad-relative rarity is priced from.
        The walk reads history_weeks consecutive windows, newest
        first, each classified with the same verdict rules that set
        a task's opening state (window_relations)."""
        print(f'  estimating rarity and drift from {history_weeks} windows '
              f'of {self.days} days...', file=sys.stderr)
        windows = []
        for k in range(history_weeks):
            anchor = self.as_of - timedelta(days=self.days * k)
            windows.append((self.window_relations(anchor),
                            self.window_frequencies(anchor, self.days)))

        counts = defaultdict(int)                        # root -> n
        ladder = defaultdict(lambda: defaultdict(int))   # from -> to -> n
        pairs = defaultdict(lambda: defaultdict(int))    # (a,b) -> root -> n
        for later, earlier in zip(windows, windows[1:]):
            (ladder_l, _, _), freq = later
            ladder_e = earlier[0][0]
            for (a, b, root), n in freq.items():
                counts[root] += n
                if a != b:
                    pairs[tuple(sorted((a, b)))][root] += n
            for p in self.pairs:
                ladder[ladder_e.get(p, 'neutral')][
                    ladder_l.get(p, 'neutral')] += 1
        return (dict(counts),
                {frm: dict(row) for frm, row in sorted(ladder.items())},
                {p: dict(row) for p, row in sorted(pairs.items())})
