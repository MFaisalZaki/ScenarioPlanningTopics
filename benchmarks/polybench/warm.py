"""Fetch everything a sweep will need, once, before it starts.

    polybench warm --exp-dir experiment
    polybench warm --exp-dir experiment --topics cameo

A compute array must never touch the network. Hundreds of tasks all
pulling a 44 MB policy panel at the same moment is slow and rude, and a
node without egress fails every cell for a reason that has nothing to do
with the experiment.

WARMING THE GROUNDER IS NOT ENOUGH, and that is the whole reason this is
a command rather than four lines in a shell script. A cell reads the
board at T *and* the record over (T, T+h] — two different reads, and for
the topics whose sources are per-day files they are different FILES. So
this warms by doing exactly what a cell does, minus the solve:

    Topic(...).ground()             every source the board reads
    oracle.realized(T, h, panel)    every source the record reads

Driven by the experiment's own grid, so what it fetches is what the
sweep will ask for and nothing else. It is idempotent, and safe to
re-run after widening the grid.

The topics differ sharply in what this costs:

    outbreak    a handful of whole-history files (OxCGRT ~44 MB, JHU,
                World Bank, WHO DON). Warms in one pass, any as-of.
    macrofin    four BIS bulk zips covering every quarter, plus World
                Bank. Also whole-history, so also one pass.
    cameo       GDELT is ONE FILE PER DAY, and the record needs every
                day of every horizon after every as-of date. This is
                the expensive one by two orders of magnitude, and the
                one that will fail a sweep if it is skipped.
"""

from __future__ import annotations

import contextlib
import io
import sys
import time
from datetime import date as _date, timedelta as _timedelta
from typing import Any, Dict, List, Sequence


def warm(args) -> int:
    from .config import Experiment
    from .grid import BEAT_DAYS
    from .oracles import get as get_oracle
    from .runner import build_topic

    experiment = Experiment.load(args.exp_dir)
    grid = experiment.grid
    topics = args.topics or grid.get('topics') or []
    horizons = [int(h) for h in (args.horizons or grid.get('horizons') or [8])]
    deepest = max(horizons)

    problems: List[str] = []
    for topic in topics:
        window = (grid.get('windows') or {}).get(topic) or {}
        panel = list(window.get('panel') or [])
        dates = list(window.get('as-of') or [])
        if not dates:
            print(f'  {topic}: no as-of dates in the grid, nothing to warm')
            continue

        beat = BEAT_DAYS.get(topic, 7)
        print(f'\n  {topic}: {len(dates)} window(s), panel {" ".join(panel)}, '
              f'deepest horizon {deepest} '
              f'({deepest * beat} days of record per window)')

        try:
            oracle = get_oracle(topic)
        except KeyError:
            oracle = None
            print(f'    no oracle for {topic}: warming the board only, and '
                  f'these cells will not be scoreable')

        # what this is about to cost, BEFORE it starts costing it — an
        # estimate that arrives after the download is not an estimate
        _before(topic, dates, deepest, beat)

        # a grounder narrates what it lost on EVERY board it builds, and
        # over a window set that is the same three lines seven times.
        # Collected and shown once, because a note repeated is a note
        # skipped.
        said: Dict[str, None] = {}
        for as_of in dates:
            started = time.monotonic()
            note = []
            try:
                captured = io.StringIO()
                with contextlib.redirect_stderr(captured):
                    build_topic(topic, as_of, panel).ground()
                for line in captured.getvalue().splitlines():
                    if line.strip():
                        said.setdefault(line.rstrip(), None)
                note.append('board')
            except Exception as error:                   # noqa: BLE001
                problems.append(f'{topic} {as_of}: board — '
                                f'{type(error).__name__}: {error}')
                note.append(f'board FAILED ({type(error).__name__})')
            if oracle is not None:
                try:
                    record = oracle.realized(as_of, deepest, panel)
                    note.append(f'record ({len(record.beats)} beats)')
                except Exception as error:               # noqa: BLE001
                    problems.append(f'{topic} {as_of}: record — '
                                    f'{type(error).__name__}: {error}')
                    note.append(f'record FAILED ({type(error).__name__})')
            print(f'    {as_of}  {", ".join(note)}'
                  f'   [{time.monotonic() - started:.1f}s]', flush=True)

        for line in said:
            print(f'    {line.strip()}')
        _after(topic)

    if problems:
        print(f'\n{len(problems)} problem(s) while warming — these cells will '
              f'try the network from the compute node, and fail there if it '
              f'has none:')
        for line in problems[:20]:
            print(f'  {line}')
        return 1
    print('\nevery source the grid needs is cached.')
    return 0


def _before(topic: str, dates: Sequence[str], deepest: int, beat: int) -> None:
    """What this topic is about to cost, while it can still be skipped.

    cameo is two orders of magnitude more expensive to warm than the
    other two — GDELT is one file per day, against whole-history files
    elsewhere — and how many days it needs is arithmetic on the grid, so
    there is no reason to make somebody discover it by waiting.
    """
    if topic != 'cameo':
        return
    from pathlib import Path

    from .runner import _add_examples_to_path

    # not a formality: this runs BEFORE anything else has imported the
    # topic, and it has to survive the case where the oracle failed to
    # load — which is exactly when an estimate is most wanted
    _add_examples_to_path()
    try:
        import cameo                                      # noqa: F401
    except ImportError:
        return

    span = deepest * beat + beat
    wanted = set()
    for as_of in dates:
        try:
            start = _date.fromisoformat(as_of)
        except ValueError:
            continue
        # the board reads the week BEFORE the anchor, the record the
        # horizon after it; overlapping windows share days
        for offset in range(-beat, deepest * beat + 1):
            wanted.add((start + _timedelta(days=offset)).strftime('%Y%m%d'))

    # A day needs no download if EITHER the raw daily export is cached or
    # this panel's parsed aggregate for it is: `_day_buckets` checks the
    # aggregate first and only falls through to the zip on a miss.
    # Counting the zips alone would overstate the work by every day that
    # has already been parsed and had its raw file cleared.
    cache = Path(cameo.__file__).resolve().parent / 'gdelt-cache'
    have = set()
    if cache.exists():
        have |= {p.name.split('.')[0] for p in cache.glob('*.export.CSV.zip')}
        for path in cache.glob('agg*-*.json'):
            day = path.stem.rsplit('-', 1)[-1]
            if len(day) == 8 and day.isdigit():
                have.add(day)
    missing = sorted(wanted - have)
    print(f'    GDELT is one file per day: {len(wanted)} day(s) needed '
          f'across {len(dates)} window(s) of {span} days, '
          f'{len(missing)} still to download.')
    if missing:
        print(f'    that is roughly {len(missing) * 0.1:.0f}-'
              f'{len(missing) * 0.3:.0f} GB and can take a while; '
              f'^C is safe, the cache is per-day and resumes.')


def _after(topic: str) -> None:
    """What a reader should know about the record they just cached."""
    if topic != 'macrofin':
        return
    from pathlib import Path

    from .runner import _add_examples_to_path

    _add_examples_to_path()
    try:
        import macrofin                                   # noqa: F401
    except ImportError:
        return

    data = Path(macrofin.__file__).resolve().parent / 'data'
    missing = [name for name in ('laeven-valencia.csv', 'imapp.csv')
               if not (data / name).exists()]
    if missing:
        print(f'    note: {", ".join(missing)} not vendored. The sweep '
              f'still runs, but the record can never report in-crisis, '
              f'resolved, shut-out or in-default, and the macroprudential '
              f'axes stay unscoreable. See {data}/README.md.')
