"""Behavior tests for the grounder's data-coverage contract.

The contract under test: the grounder refuses to state a world it did
not actually read. Every window read records which archive days it
used ('cached'/'fetched') and why the rest were absent ('unpublished'
vs 'failed'), and grounding a HISTORICAL window fails loudly when a
day is missing for any reason other than GDELT not having published
it yet. The GKG motive enrichment keeps its documented degradation --
its absence never gates a grounding.

No network: the HTTP boundary is stubbed through the grounder's own
extension seam (subclass-and-override), the same way the curated
tables document their variants.
"""

import io
import os
import re
import sys
import tempfile
import unittest
import urllib.error
import zipfile
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / 'topics'))

from cameo.grounder import GdeltGrounder, GroundingCoverageError  # noqa: E402

DOMAIN = REPO / 'topics' / 'cameo' / 'domain.pddl'


def export_zip(csv_text=''):
    """A GDELT daily-export zip holding one CSV member."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as zf:
        zf.writestr('day.export.CSV', csv_text)
    return buf.getvalue()


class StubGrounder(GdeltGrounder):
    """GdeltGrounder with the HTTP boundary stubbed.

    Export days in `served` are answered with an empty export zip;
    days in `errors` raise their exception; every other request --
    including all GKG files -- gets HTTP 404, GDELT's spelling of
    'no such file (yet)'.
    """

    def __init__(self, *args, served=(), errors=None, **kwargs):
        self._served = set(served)
        self._errors = dict(errors or {})
        super().__init__(*args, **kwargs)

    def _http_get(self, url):
        day = (re.search(r'(\d{8})', url) or [None, '']).group(1)
        if day in self._errors and '.export.' in url:
            raise self._errors[day]
        if day in self._served and '.export.' in url:
            return export_zip()
        raise urllib.error.HTTPError(url, 404, 'Not Found', None, None)


def window_days(as_of, days=7):
    """The export days one instance window reads: as_of-1 .. as_of-days."""
    anchor = date.fromisoformat(as_of)
    return [(anchor - timedelta(days=i)).strftime('%Y%m%d')
            for i in range(1, days + 1)]


class GroundingCase(unittest.TestCase):
    """Shared harness: a historical as_of and a temp cache."""

    AS_OF = '2025-12-01'

    # window_relations reads past the instance week for thin dyads
    # (THIN_LOOKBACK_FACTOR), so a grounding touches more archive days
    # than the window's own seven: serve a generous range and steer
    # only the day under test
    ALL_DAYS = 35

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def grounder(self, **kwargs):
        g = StubGrounder(['USA', 'CHN'], as_of=self.AS_OF, **kwargs)
        g.CACHE_DIR = Path(self.tmp.name)
        return g


class HistoricalWindowCoverage(GroundingCase):
    """as_of far in the past: every export day must be readable."""

    def test_complete_window_grounds_and_records_coverage(self):
        days = window_days(self.AS_OF)
        g = self.grounder(served=window_days(self.AS_OF, self.ALL_DAYS))
        task = g.ground(str(DOMAIN))
        self.assertEqual({d: 'fetched' for d in days},
                         {d: s for d, s in task.coverage_record.items()
                          if d in days})

    def test_failed_fetch_on_historical_window_refuses_to_ground(self):
        days = window_days(self.AS_OF)
        bad = days[3]
        g = self.grounder(
            served=[d for d in window_days(self.AS_OF, self.ALL_DAYS)
                    if d != bad],
            errors={bad: urllib.error.URLError('unreachable')})
        with self.assertRaises(GroundingCoverageError) as ctx:
            g.ground(str(DOMAIN))
        self.assertIn(bad, str(ctx.exception))

    def test_unpublished_historical_day_refuses_to_ground(self):
        # a 404 far in the past is not publication lag -- the archive
        # simply could not be read, and the board would be fiction
        days = window_days(self.AS_OF)
        g = self.grounder(
            served=[d for d in window_days(self.AS_OF, self.ALL_DAYS)
                    if d != days[0]])   # newest window day 404s
        with self.assertRaises(GroundingCoverageError) as ctx:
            g.ground(str(DOMAIN))
        self.assertIn(days[0], str(ctx.exception))


class DegradedAndRecoveredCoverage(GroundingCase):
    """The explicit override, and recovery from a corrupt cache."""

    def test_allow_incomplete_accepts_degraded_board(self):
        days = window_days(self.AS_OF)
        bad = days[3]
        g = self.grounder(
            served=[d for d in window_days(self.AS_OF, self.ALL_DAYS)
                    if d != bad],
            errors={bad: urllib.error.URLError('unreachable')})
        task = g.ground(str(DOMAIN), allow_incomplete=True)
        self.assertEqual('failed', task.coverage_record[bad])

    def test_corrupt_cached_zip_refetched_not_trusted(self):
        # the residue of an interrupted run: garbage where a zip
        # should be. It must be refetched, not read as an empty day.
        days = window_days(self.AS_OF)
        g = self.grounder(served=window_days(self.AS_OF, self.ALL_DAYS))
        (Path(self.tmp.name) / f'{days[2]}.export.CSV.zip').write_bytes(
            b'not a zip')
        task = g.ground(str(DOMAIN))
        self.assertEqual('fetched', task.coverage_record[days[2]])


class PublicationLagTolerance(unittest.TestCase):
    """as_of near today: a 404 inside the publication lag is the
    archive not having caught up, not a failure -- grounding
    proceeds and the record says so."""

    def test_unpublished_day_within_lag_tolerated(self):
        as_of = date.today().isoformat()
        lagged = window_days(as_of)[0]           # yesterday: within lag
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        g = StubGrounder(['USA', 'CHN'], as_of=as_of,
                         served=[d for d in window_days(as_of, 35)
                                 if d != lagged])
        g.CACHE_DIR = Path(tmp.name)
        task = g.ground(str(DOMAIN))
        self.assertEqual('unpublished', task.coverage_record[lagged])


if __name__ == '__main__':
    unittest.main()
