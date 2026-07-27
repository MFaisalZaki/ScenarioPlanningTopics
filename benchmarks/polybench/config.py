"""Experiment configuration: limits, the grid, and the arms.

An experiment is a directory, the same shape aspbench uses so the two
harnesses read alike:

    <exp-dir>/exp-details.json     limits + the grid to sweep
    <exp-dir>/arms/*.json          one generator configuration per file

An ARM is what a planner configuration is to aspbench: one way of
producing scenarios for a cell. `polyscene` is the system under test;
`random` and `base-rate` are the null models it has to beat, and they
are arms rather than a post-hoc afterthought precisely so they run the
same cells, under the same limits, scored by the same oracle.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

DEFAULT_EXP_DETAILS: Dict[str, Any] = {
    'name': 'default',
    'cfgs': {
        'timelimit': '01:00:00',
        'memorylimit': '16GB',
        # Head-room the scheduler gets on top of the cell's own limits, so
        # the runner hits its limit first and records TIMEOUT/MEMOUT
        # rather than the job vanishing into a slurm cancellation with no
        # result file.
        'slurm-time-headroom': '00:10:00',
        'slurm-memory-headroom': '2GB',
        'slurm': {
            'cpus-per-task': 1,
            'partition': None,
            'account': None,
            'qos': None,
            'max-parallel-jobs': 50,
            'max-array-size': 1000,
            'extra-directives': [],
        },
    },
    # ------------------------------------------------------------------
    # THE GRID. One cell per (topic, as-of, arm, horizon, budget), and
    # one slurm task per cell.
    #
    # `budgets` is the increasing-budget axis the accuracy question is
    # asked along: a cell that misses at 30s and hits at 600s is telling
    # you the story was reachable and the solver had not got there yet,
    # which is a different finding from a board that never admits it.
    # ------------------------------------------------------------------
    'grid': {
        'topics': ['outbreak'],
        'horizons': [4, 6, 8, 10, 12],
        'budgets': [30, 120, 600],
        'scenarios': 8,               # k: how many tellings per cell
        # The feature axes each cell spreads on: every entry is one
        # FEATURE SET, swept as its own arm-independent dimension,
        # because "which axes are worth spreading on" is the open
        # question the roadmap names.
        #
        # This list is the DEFAULT. A topic that names its own
        # `feature-sets` under `windows.<topic>` overrides it, and one
        # generally must: an axis is a name in that topic's own program,
        # so asking macrofin to spread on `terminal_transmission` fails
        # the engine's featureAxis check rather than merely thinning the
        # sweep.
        'feature-sets': [
            {'name': 'terminal',
             'axes': ['terminal_transmission', 'terminal_stringency']},
            {'name': 'response',
             'axes': ['containment_mode', 'closure_beats', 'easing_beats']},
            {'name': 'wide',
             'axes': ['terminal_transmission', 'containment_mode',
                      'spread_reach', 'net_transmission_drift']},
        ],
        # the as-of dates each topic is grounded at. Per topic, because a
        # date that means something to one board means nothing to another.
        'windows': {
            'outbreak': {
                'panel': ['KR', 'IT', 'VN', 'TH', 'SG', 'US'],
                'as-of': ['2020-02-15', '2020-03-01', '2020-03-15',
                          '2020-04-01', '2020-05-01', '2020-06-15',
                          '2020-09-01', '2021-01-15'],
                'feature-sets': [
                    {'name': 'terminal',
                     'axes': ['terminal_transmission', 'terminal_stringency']},
                    {'name': 'response',
                     'axes': ['containment_mode', 'closure_beats',
                              'easing_beats']},
                    {'name': 'wide',
                     'axes': ['terminal_transmission', 'containment_mode',
                              'spread_reach', 'net_transmission_drift']},
                ],
            },
            'cameo': {
                'panel': ['USA', 'CHN', 'RUS', 'UKR', 'IRN', 'ISR'],
                # A cameo beat is a WEEK, and both the board and the
                # record read daily GDELT — so an as-of date is usable
                # only where the cache (or the network) covers the week
                # BEFORE it and every week of the horizon after it.
                # `--auto-windows cameo=START:STOP:7` fills a campaign;
                # these are a starting set.
                'as-of': ['2026-02-07', '2026-02-28', '2026-03-21',
                          '2026-04-11', '2026-05-01'],
                'feature-sets': [
                    {'name': 'relation',
                     'axes': ['focal_terminal_relation', 'net_stance_drift']},
                    {'name': 'tone',
                     'axes': ['coercive_beats', 'conciliatory_beats',
                              'net_stance_drift']},
                ],
            },
            'macrofin': {
                'panel': ['ES', 'IT', 'DE', 'GB', 'US'],
                # a beat is a QUARTER here, so a horizon-8 window spans
                # two years and the as-of dates have to be spaced to match
                'as-of': ['2008-Q2', '2009-Q4', '2011-Q2', '2011-Q4',
                          '2012-Q2', '2014-Q4', '2018-Q2'],
                'feature-sets': [
                    {'name': 'funding',
                     'axes': ['terminal_funding_state', 'terminal_condition']},
                    {'name': 'drift',
                     'axes': ['net_confidence_drift', 'opening_condition',
                              'terminal_condition']},
                ],
            },
        },
    },
    # ------------------------------------------------------------------
    # SCORING. What it means for a generated scenario to have "occurred".
    #
    # Every mode is computed for every scenario and written to the result,
    # so the threshold sweep happens at ANALYSIS time and a re-scoring
    # never costs a re-run.
    # ------------------------------------------------------------------
    'scoring': {
        'modes': ['beat-exact', 'beat-class', 'beat-family',
                  'terminal', 'feature'],
        'primary': 'beat-class',
        'thresholds': [0.25, 0.5, 0.75, 1.0],
        'primary-threshold': 0.5,
    },
}


@dataclass
class Arm:
    """One way of producing scenarios for a cell.

    `generator` picks the implementation in `runner`: `polyscene` is the
    engine, `random` and `base-rate` are the null models. Everything else
    is passed through, so an arm can pin solver flags (`clingo-args`) and
    a sweep can compare configurations of the engine against each other
    as well as against chance.
    """

    tag: str
    generator: str = 'polyscene'
    params: Dict[str, Any] = field(default_factory=dict)
    topics: Optional[List[str]] = None      # restrict this arm to some topics
    path: Optional[str] = None

    @classmethod
    def from_file(cls, path: str) -> 'Arm':
        with open(path, 'r') as handle:
            raw = json.load(handle)
        tag = raw.get('arm-tag') or os.path.splitext(os.path.basename(path))[0]
        return cls(
            tag=tag,
            generator=raw.get('generator', 'polyscene'),
            params=raw.get('params') or {},
            topics=raw.get('topics'),
            path=os.path.abspath(path),
        )

    def runs_topic(self, topic: str) -> bool:
        return not self.topics or topic in self.topics


@dataclass
class Experiment:
    """Parsed ``exp-details.json`` plus the arms beside it."""

    name: str
    details: Dict[str, Any]
    arms: List[Arm]
    path: str

    # -- resource limits, normalised ------------------------------------
    @property
    def time_limit_seconds(self) -> int:
        return parse_time(self._cfg('timelimit', '01:00:00'))

    @property
    def memory_limit_mb(self) -> int:
        return parse_memory(self._cfg('memorylimit', '16GB'))

    @property
    def slurm_time(self) -> str:
        head = parse_time(self._cfg('slurm-time-headroom', '00:10:00'))
        return format_time(self.time_limit_seconds + head)

    @property
    def slurm_memory(self) -> str:
        head = parse_memory(self._cfg('slurm-memory-headroom', '2GB'))
        return f'{self.memory_limit_mb + head}M'

    @property
    def slurm(self) -> Dict[str, Any]:
        merged = dict(DEFAULT_EXP_DETAILS['cfgs']['slurm'])
        merged.update(self.details.get('cfgs', {}).get('slurm') or {})
        return merged

    @property
    def grid(self) -> Dict[str, Any]:
        merged = json.loads(json.dumps(DEFAULT_EXP_DETAILS['grid']))
        merged.update(self.details.get('grid') or {})
        return merged

    @property
    def scoring(self) -> Dict[str, Any]:
        merged = dict(DEFAULT_EXP_DETAILS['scoring'])
        merged.update(self.details.get('scoring') or {})
        return merged

    def _cfg(self, key: str, fallback):
        return (self.details.get('cfgs') or {}).get(key, fallback)

    @classmethod
    def load(cls, exp_dir: str) -> 'Experiment':
        exp_dir = os.path.abspath(os.path.expanduser(exp_dir))
        details_file = (exp_dir if os.path.isfile(exp_dir)
                        else os.path.join(exp_dir, 'exp-details.json'))
        if os.path.isfile(exp_dir):
            exp_dir = os.path.dirname(exp_dir)
        if not os.path.isfile(details_file):
            raise FileNotFoundError(f'experiment details not found: {details_file}')
        with open(details_file, 'r') as handle:
            details = json.load(handle)

        arms_dir = os.path.join(exp_dir, 'arms')
        if not os.path.isdir(arms_dir):
            raise FileNotFoundError(f'arm configurations not found: {arms_dir}')
        arms = [Arm.from_file(os.path.join(arms_dir, name))
                for name in sorted(os.listdir(arms_dir)) if name.endswith('.json')]
        if not arms:
            raise ValueError(f'no arm configuration (*.json) in {arms_dir}')

        tags = [a.tag for a in arms]
        duplicates = {t for t in tags if tags.count(t) > 1}
        if duplicates:
            raise ValueError(f'duplicate arm tags would overwrite each '
                             f'other: {sorted(duplicates)}')

        return cls(name=details.get('name', os.path.basename(exp_dir)),
                   details=details, arms=arms, path=exp_dir)


# ----------------------------------------------------------------------
# Limit parsing (same vocabulary as aspbench, deliberately)
# ----------------------------------------------------------------------

_MEMORY_RE = re.compile(r'^\s*([0-9]*\.?[0-9]+)\s*([kmgt]?b?)\s*$', re.IGNORECASE)
_MEMORY_UNITS = {'': 1, 'b': 1 / (1024 ** 2), 'k': 1 / 1024, 'kb': 1 / 1024,
                 'm': 1, 'mb': 1, 'g': 1024, 'gb': 1024,
                 't': 1024 ** 2, 'tb': 1024 ** 2}


def parse_memory(value) -> int:
    """``"8GB"`` / ``"8192"`` / ``8192`` -> mebibytes. A bare number is MiB."""
    if isinstance(value, (int, float)):
        return int(value)
    match = _MEMORY_RE.match(str(value))
    if not match:
        raise ValueError(f'cannot parse memory limit: {value!r} (try "8GB")')
    amount, unit = float(match.group(1)), match.group(2).lower()
    return max(1, int(round(amount * _MEMORY_UNITS[unit])))


def parse_time(value) -> int:
    """``"00:30:00"`` / ``"30m"`` / ``"1800"`` / ``1800`` -> seconds."""
    if isinstance(value, (int, float)):
        return int(value)
    text = str(value).strip().lower()
    if ':' in text:
        parts = [float(p) for p in text.split(':')]
        if len(parts) == 2:
            return int(parts[0] * 60 + parts[1])
        if len(parts) == 3:
            return int(parts[0] * 3600 + parts[1] * 60 + parts[2])
        if len(parts) == 4:
            return int(parts[0] * 86400 + parts[1] * 3600
                       + parts[2] * 60 + parts[3])
        raise ValueError(f'cannot parse time limit: {value!r}')
    match = re.match(r'^([0-9]*\.?[0-9]+)\s*([smhd]?)$', text)
    if not match:
        raise ValueError(f'cannot parse time limit: {value!r} (try "00:30:00")')
    amount = float(match.group(1))
    return int(amount * {'': 1, 's': 1, 'm': 60,
                         'h': 3600, 'd': 86400}[match.group(2)])


def format_time(seconds: int) -> str:
    """Seconds -> the ``HH:MM:SS`` (or ``D-HH:MM:SS``) slurm wants."""
    days, rest = divmod(int(seconds), 86400)
    hours, rest = divmod(rest, 3600)
    minutes, secs = divmod(rest, 60)
    if days:
        return f'{days}-{hours:02d}:{minutes:02d}:{secs:02d}'
    return f'{hours:02d}:{minutes:02d}:{secs:02d}'


# ----------------------------------------------------------------------
# Starter experiment
# ----------------------------------------------------------------------

STARTER_ARMS = {
    # the system under test
    'polyscene.json': {
        'arm-tag': 'polyscene',
        'generator': 'polyscene',
        'params': {},
    },
    # ...and the same engine under a different solver configuration.
    #
    # `trendy` is here rather than `bb,dec` because the measurement did
    # not generalize: bb,dec is 4.3x faster than the engine's bb,lin at
    # horizon 8 and reaches the same optimum, but at horizon 12 it fails
    # to PROVE that optimum inside 300s where bb,lin proves it in 232s.
    # `--configuration=trendy` keeps bb,lin's proof and halves its time
    # on the hard end (107s vs 232s at h12), while costing nothing at
    # h8. Which of the two wins is instance-dependent, so it is an ARM
    # the sweep decides rather than a patch to the engine.
    'polyscene-trendy.json': {
        'arm-tag': 'polyscene-trendy',
        'generator': 'polyscene',
        'params': {'clingo-args': ['-t', '1', '--opt-strategy=bb,lin',
                                   '--configuration=trendy']},
    },
    # the null models: what the same board yields with the story
    # machinery switched off. Without these a hit rate is unreadable —
    # k tries at a horizon-h window hit SOMETHING by chance, and how
    # often is exactly what these measure.
    'random.json': {
        'arm-tag': 'random',
        'generator': 'random',
        'params': {'seed': 20260727},
    },
    'base-rate.json': {
        'arm-tag': 'base-rate',
        'generator': 'base-rate',
        'params': {'seed': 20260727},
    },
}


def write_default_experiment(exp_dir: str, time_limit: Optional[str] = None,
                             memory_limit: Optional[str] = None,
                             topics: Optional[List[str]] = None) -> str:
    """Write a starter experiment directory; used by ``polybench init``."""
    os.makedirs(os.path.join(exp_dir, 'arms'), exist_ok=True)
    details = json.loads(json.dumps(DEFAULT_EXP_DETAILS))
    if time_limit:
        details['cfgs']['timelimit'] = time_limit
    if memory_limit:
        details['cfgs']['memorylimit'] = memory_limit
    if topics:
        details['grid']['topics'] = list(topics)
    details['name'] = os.path.basename(os.path.abspath(exp_dir))
    details_file = os.path.join(exp_dir, 'exp-details.json')
    with open(details_file, 'w') as handle:
        json.dump(details, handle, indent=4)
        handle.write('\n')

    for name, body in STARTER_ARMS.items():
        path = os.path.join(exp_dir, 'arms', name)
        if os.path.exists(path):
            continue
        with open(path, 'w') as handle:
            json.dump(body, handle, indent=4)
            handle.write('\n')
    return details_file
