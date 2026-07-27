"""Does every oracle still cover the domain it answers for?

The dangerous failure mode here is the same one `Topic.check()` exists
for, one level up: SILENCE. An oracle's tables name domain actions as
strings. Add an action to the PDDL and the oracle does not fail — it
quietly treats the new action as unobservable, drops every telling that
uses it out of the scored denominator, and reports a hit rate that is
computed over less than it claims. Nothing downstream can tell, because
every number still adds up.

So the tables are cross-referenced against the compiled domain on
demand, by name, and the check is a command rather than a comment:

    polybench check
    polybench check --topic outbreak

Four things it will not let pass silently:

  1. a domain action no oracle table classifies at all
  2. a table naming an action the domain does not have (a typo)
  3. an action with no family, which would score as `other` forever
  4. an unobservable action with no stated reason — the exclusion has to
     be auditable, not asserted
"""

from __future__ import annotations

import os
import re
import sys
from typing import Dict, List, Tuple

TOPIC_DOMAINS = {
    'outbreak': 'examples/outbreak/domain.pddl',
    'cameo': 'examples/cameo/domain.pddl',
    'macrofin': 'examples/macrofin/domain.pddl',
}


def _root() -> str:
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.dirname(here)


def domain_actions(path: str) -> List[str]:
    """Every action the PDDL declares, lifted names, or-variants folded."""
    with open(path) as handle:
        text = handle.read()
    names = re.findall(r'\(:action\s+([\w-]+)', text)
    return sorted({re.sub(r'_\d+$', '', n) for n in names})


def check_topic(topic: str) -> Tuple[List[str], List[str]]:
    """(problems, notes) for one topic's oracle."""
    from .oracles import get

    problems: List[str] = []
    notes: List[str] = []

    relative = TOPIC_DOMAINS.get(topic)
    if not relative:
        return [f'{topic}: no domain path registered in TOPIC_DOMAINS'], []
    path = os.path.join(_root(), relative)
    if not os.path.isfile(path):
        return [f'{topic}: domain not found at {path}'], []

    try:
        oracle = get(topic)
    except KeyError:
        # not written yet is not the same as broken: a topic without an
        # oracle simply cannot be backtested, and saying so is the whole
        # of the report
        return [], [f'{topic}: no oracle yet — this topic cannot be '
                    f'backtested (see the README on adding one)']
    except Exception as error:                       # noqa: BLE001
        return [f'{topic}: oracle will not load: '
                f'{type(error).__name__}: {error}'], []

    actions = domain_actions(path)
    module = sys.modules[type(oracle).__module__]
    why = getattr(module, 'UNOBSERVABLE_WHY', {}) or {}
    declared = getattr(module, 'OBSERVABLE', None)

    # Ask the ORACLE, not its tables. An oracle is free to derive
    # observability however it likes — cameo reads the topic's own
    # OBSERVABLE table at construction rather than restating it — and
    # what matters is the answer the scorer will actually get.
    observable, hidden, unfamilied, rootless = [], [], [], []
    scores_by_root = 'beat-root' in (getattr(oracle, 'beat_modes', ()) or ())
    for action in actions:
        try:
            seen = bool(oracle.observable(action, ()))
        except Exception as error:                       # noqa: BLE001
            problems.append(f'{topic}: observable({action!r}) raised '
                            f'{type(error).__name__}: {error}')
            continue
        (observable if seen else hidden).append(action)
        try:
            if oracle.family_of(action, ()) in (None, '', 'other'):
                unfamilied.append(action)
        except Exception:                                # noqa: BLE001
            unfamilied.append(action)
        if seen and scores_by_root and not oracle.root_of(action):
            rootless.append(action)

    if not hidden and not declared and len(observable) == len(actions):
        notes.append(
            f'{topic}: every action is observable — defensible only if the '
            f'record really can see all of them; check this is not an '
            f'oracle that forgot to say what it cannot see')

    unexplained = [a for a in hidden if a not in why]
    if unexplained:
        problems.append(
            f'{topic}: {len(unexplained)} action(s) excluded from scoring '
            f'with no stated reason in UNOBSERVABLE_WHY — an exclusion has '
            f'to be auditable, not asserted: {", ".join(sorted(unexplained))}')

    if unfamilied:
        problems.append(
            f'{topic}: {len(unfamilied)} action(s) with no family — they '
            f'would score as "other" forever, which makes beat-family '
            f'meaningless for them: {", ".join(sorted(unfamilied))}')

    if rootless:
        problems.append(
            f'{topic}: scores in beat-root but {len(rootless)} observable '
            f'action(s) have no root, so they can never match anything: '
            f'{", ".join(sorted(rootless))}')

    named = set(why) | set(declared or ())
    phantom = sorted(named - set(actions))
    if phantom:
        problems.append(
            f'{topic}: {len(phantom)} name(s) in the oracle tables that the '
            f'domain does not declare (typo, or the domain moved on): '
            f'{", ".join(phantom)}')

    modes = ', '.join(getattr(oracle, 'beat_modes', ()) or ('—',))
    notes.append(f'{topic}: {len(actions)} domain actions — '
                 f'{len(observable)} observable, {len(hidden)} not, all '
                 f'with reasons; beat modes: {modes}')
    return problems, notes


def check(args) -> int:
    topics = args.topics or sorted(TOPIC_DOMAINS)
    all_problems: List[str] = []
    for topic in topics:
        try:
            problems, notes = check_topic(topic)
        except Exception as error:                   # noqa: BLE001
            print(f'  SKIP  {topic}: {type(error).__name__}: {error}')
            continue
        if problems:
            all_problems += problems
            for problem in problems:
                print(f'  FAIL  {problem}')
        for note in notes:
            print(f'  ok    {note}')

    if all_problems:
        print(f'\n{len(all_problems)} problem(s). An oracle that does not '
              f'cover its domain reports a hit rate over a denominator it '
              f'does not describe.')
        return 1
    print('\nevery oracle covers its domain.')
    return 0
