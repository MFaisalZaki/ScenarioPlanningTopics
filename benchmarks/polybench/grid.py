"""The grid: what a sweep is made of.

One CELL is one slurm task: a topic grounded at an as-of date, asked for
k scenarios spread on one feature set, at one horizon, under one solving
budget, by one arm. `cells()` enumerates them; nothing here imports
polyscene, so a sweep is planned on a laptop.

The cell id is built to be readable in `squeue` and stable across
re-generations, because `--skip-existing` matches on it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Any, Dict, Iterator, List, Optional, Sequence

#: how long one beat is, per topic — what turns a horizon into a window
#: of realized time the oracle has to look at. A cameo/outbreak beat is a
#: week; a macrofin beat is a quarter.
BEAT_DAYS = {'outbreak': 7, 'cameo': 7, 'macrofin': 91, 'toy': 7}


@dataclass
class Cell:
    """One (topic, as-of, arm, feature set, horizon, budget) task."""

    topic: str
    as_of: str
    arm: str
    feature_set: str
    axes: List[str]
    horizon: int
    budget: float
    scenarios: int
    panel: List[str] = field(default_factory=list)
    extra: Dict[str, Any] = field(default_factory=dict)

    @property
    def cell_id(self) -> str:
        return (f'{self.topic}/{self.as_of}/{self.feature_set}'
                f'/h{self.horizon}/b{int(self.budget)}')

    @property
    def slug(self) -> str:
        return re.sub(r'[^A-Za-z0-9._-]+', '_', self.cell_id)

    @property
    def window_days(self) -> int:
        """How much realized time this cell's telling has to be right
        about: horizon beats, in days."""
        return self.horizon * BEAT_DAYS.get(self.topic, 7)

    def window_end(self) -> Optional[str]:
        """The far edge of the realized window, ISO. None for a topic
        whose as-of is not a date (macrofin's quarters)."""
        try:
            start = date.fromisoformat(self.as_of)
        except ValueError:
            return None
        return (start + timedelta(days=self.window_days)).isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {'cell-id': self.cell_id, 'slug': self.slug,
                'topic': self.topic, 'as-of': self.as_of, 'arm': self.arm,
                'feature-set': self.feature_set, 'axes': list(self.axes),
                'horizon': self.horizon, 'budget': self.budget,
                'scenarios': self.scenarios, 'panel': list(self.panel),
                'window-days': self.window_days,
                'window-end': self.window_end(), **self.extra}


def cells(grid: Dict[str, Any], arms: Sequence, *,
          topics: Optional[Sequence[str]] = None,
          horizons: Optional[Sequence[int]] = None,
          budgets: Optional[Sequence[float]] = None,
          as_of: Optional[Sequence[str]] = None,
          feature_sets: Optional[Sequence[str]] = None,
          today: Optional[str] = None) -> List[Cell]:
    """Every cell the grid describes, filtered by the CLI overrides.

    A window whose realized end is in the FUTURE is dropped, with the
    reason recorded by the caller: a scenario cannot be scored against
    time that has not happened, and silently keeping it would put an
    unscoreable cell in the denominator.
    """
    horizon_list = [int(h) for h in (horizons or grid['horizons'])]
    budget_list = [float(b) for b in (budgets or grid['budgets'])]
    topic_list = [t for t in (topics or grid['topics'])]
    k = int(grid.get('scenarios', 8))

    wanted_sets = set(feature_sets or ())
    horizon_cap = date.fromisoformat(today) if today else date.today()

    out: List[Cell] = []
    for topic in topic_list:
        window = (grid.get('windows') or {}).get(topic) or {}
        panel = list(window.get('panel') or [])
        dates = [d for d in (as_of or window.get('as-of') or [])]

        # Feature sets are PER TOPIC when the topic names them, because a
        # spread axis is a name in that topic's own program: asking
        # macrofin to spread on `terminal_transmission` is not a thin
        # sweep, it is an assertion failure inside the engine. A topic
        # that names none falls back to the grid-level list, which keeps
        # a single-topic experiment as short as it was.
        sets = window.get('feature-sets') or grid.get('feature-sets') or []
        sets = [fs for fs in sets
                if not wanted_sets or fs['name'] in wanted_sets]
        for when in dates:
            for arm in arms:
                if not arm.runs_topic(topic):
                    continue
                for fs in sets:
                    for horizon in horizon_list:
                        for budget in budget_list:
                            cell = Cell(topic=topic, as_of=when, arm=arm.tag,
                                        feature_set=fs['name'],
                                        axes=list(fs['axes']),
                                        horizon=horizon, budget=budget,
                                        scenarios=k, panel=panel)
                            end = cell.window_end()
                            if end and date.fromisoformat(end) > horizon_cap:
                                continue
                            out.append(cell)
    return out


def unscoreable(grid: Dict[str, Any], *, topics: Optional[Sequence[str]] = None,
                horizons: Optional[Sequence[int]] = None,
                today: Optional[str] = None) -> List[str]:
    """The (topic, as-of, horizon) combinations dropped because their
    realized window has not closed yet — reported rather than silently
    skipped, so a shrinking grid is always visible."""
    horizon_list = [int(h) for h in (horizons or grid['horizons'])]
    cap = date.fromisoformat(today) if today else date.today()
    dropped = []
    for topic in (topics or grid['topics']):
        window = (grid.get('windows') or {}).get(topic) or {}
        for when in window.get('as-of') or []:
            try:
                start = date.fromisoformat(when)
            except ValueError:
                continue
            for horizon in horizon_list:
                end = start + timedelta(days=horizon * BEAT_DAYS.get(topic, 7))
                if end > cap:
                    dropped.append(f'{topic} {when} h{horizon} '
                                   f'(window closes {end.isoformat()})')
    return dropped


def auto_windows(topic: str, start: str, stop: str, every_days: int = 28) -> List[str]:
    """Evenly spaced as-of dates in [start, stop] — what `--auto-windows`
    fills a topic's window list with, for a campaign that sweeps a period
    rather than a hand-picked set of dates."""
    first, last = date.fromisoformat(start), date.fromisoformat(stop)
    out, cursor = [], first
    while cursor <= last:
        out.append(cursor.isoformat())
        cursor += timedelta(days=every_days)
    return out


def summarize(cell_list: Sequence[Cell]) -> Dict[str, Any]:
    """Counts a generate step prints and `cells.json` records."""
    per = lambda key: {
        value: sum(1 for c in cell_list if getattr(c, key) == value)
        for value in sorted({getattr(c, key) for c in cell_list},
                            key=lambda v: (isinstance(v, str), v))}
    return {
        'cells': len(cell_list),
        'per-topic': per('topic'),
        'per-arm': per('arm'),
        'per-horizon': per('horizon'),
        'per-budget': per('budget'),
        'per-feature-set': per('feature_set'),
        'as-of': sorted({c.as_of for c in cell_list}),
    }
