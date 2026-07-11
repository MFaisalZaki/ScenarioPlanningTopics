"""App-level configuration: paths, input caps, and the preset baskets.

The caps exist because solver time grows with the dyad count (n(n-1)/2)
and the horizon; they keep any single job to a few minutes of CPU.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
DATA = ROOT / "data"
JOBS_DIR = DATA / "jobs"
DB_PATH = DATA / "app.db"

TOY_PROBLEM = SRC / "cameo-v6" / "problem.pddl"

# input caps (form-validated and re-checked at enqueue)
MIN_COUNTRIES = 2
MAX_COUNTRIES = 6
MIN_HORIZON, MAX_HORIZON, DEFAULT_HORIZON = 4, 12, 10
MIN_PER_STRATUM, MAX_PER_STRATUM, DEFAULT_PER_STRATUM = 1, 3, 2
MIN_DAYS, MAX_DAYS, DEFAULT_DAYS = 3, 14, 7

# one solver job at a time; a job that outlives this is killed
JOB_TIMEOUT_S = 30 * 60

# curated baskets for the gallery; params mirror the custom form
PRESETS = [
    {
        "key": "nato-flank",
        "title": "Russia–Ukraine & the NATO flank",
        "blurb": "The standing war and the alliance pairs around it: "
                 "does it spread west, freeze, or wind down?",
        "countries": ["USA", "CHN", "RUS", "UKR", "POL", "BLR"],
    },
    {
        "key": "taiwan-strait",
        "title": "Taiwan strait",
        "blurb": "Cross-strait pressure with the US alliance network "
                 "and Russia in the background.",
        "countries": ["USA", "CHN", "TWN", "JPN", "PHL", "RUS"],
    },
    {
        "key": "korean-peninsula",
        "title": "Korean peninsula",
        "blurb": "The DPRK dyads and the powers wired into them.",
        "countries": ["USA", "KOR", "PRK", "CHN", "JPN", "RUS"],
    },
]

PRESETS_BY_KEY = {p["key"]: p for p in PRESETS}
