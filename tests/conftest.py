"""The bare engine for every test: defaults.lp is stripped, so each
rule group is exercised in isolation on handwritten toy worlds —
standing-question facts (and story-pinning constraints, force_beat)
go in per test via task.extra_facts."""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from unified_planning.io import PDDLReader
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None

from cameo_scenario_generator import CAMEOScenarioGenerator

CAMEOScenarioGenerator.ENCODINGS = tuple(
    e for e in CAMEOScenarioGenerator.ENCODINGS if e != 'defaults.lp')

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')

# every root the news-feed table scores, and the prior's level column —
# what the driver emits dense rootPrior rows over
ROOTS = sorted({r for r, _, _ in CAMEOScenarioGenerator.OBSERVABLE.values()})
LEVELS = ('neutral', 'tense', 'hostile', 'in-conflict', 'any')


def toy_task(record=None, domain='cameo-v8', **attrs):
    """The alden/borvia/cedra toy world, with an event record and any
    task attributes (prior_record, extra_facts, allow_lulls, ...)."""
    task = PDDLReader().parse_problem(
        os.path.join(SRC, domain, 'domain.pddl'),
        os.path.join(SRC, 'cameo-v7', 'problem.pddl'))
    if record is not None:
        task.event_record = record
    for k, v in attrs.items():
        setattr(task, k, v)
    return task


def set_pair(task, fluent, a, b, val=True, sym=True):
    """Init-state surgery on a dyadic boolean fluent, symmetric by
    default (the domains maintain both directions)."""
    f = task.fluent(fluent)
    A, B = task.object(a), task.object(b)
    task.set_initial_value(f(A, B), val)
    if sym:
        task.set_initial_value(f(B, A), val)


def force_beat(t, base=None, a=None, b=None):
    """Constraint facts pinning beat t: it happens, and optionally
    its lifted action name and its scored pair (compiled spelling —
    the constraints read the encoding's own eventName/actionBase/
    costPair vocabulary, so or-branch variants fold correctly)."""
    facts = [f':- not acted({t}).']
    if base is not None:
        facts.append(f':- eventName({t}, N), actionBase(N, B), '
                     f'B != "{base}".')
    if a is not None:
        facts.append(f':- not costPair({t}, constant("{a}"), '
                     f'constant("{b or a}")).')
    return facts


def flat_priors(m=986, **overrides):
    """A prior record pricing every (root, level) at its K=0 floor,
    with named overrides: flat_priors(**{'10|neutral': 99}) sets that
    row's K. With M=986 and 15 scored roots the floor row prices 300
    (p0 = 1/1001, rounding absorbs the +1) and a K=99 row prices 100
    (p0 = 100/1001)."""
    roots = {tuple(k.split('|')): v for k, v in overrides.items()}
    return {'roots': roots, 'levels': {level: m for level in LEVELS},
            'quiet': (0, 0)}


def events(outcome):
    """[(lifted action name, (params...)), ...] of a Scenario."""
    base = lambda n: re.sub(r'_\d+$', '', str(n)).replace('_', '-')
    return [(base(ai.action.name),
             tuple(str(p) for p in ai.actual_parameters))
            for ai in outcome.plan.actions]
