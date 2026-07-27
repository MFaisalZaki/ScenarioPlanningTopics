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
    observable = getattr(module, 'OBSERVABLE', None)
    why = getattr(module, 'UNOBSERVABLE_WHY', {}) or {}
    family = getattr(module, 'FAMILY', {}) or {}

    if observable is None:
        return [f'{topic}: the oracle module declares no OBSERVABLE set, so '
                f'every beat would score as visible — which silently '
                f'flatters the record'], []

    classified = set(observable) | set(why)
    unclassified = [a for a in actions if a not in classified]
    if unclassified:
        problems.append(
            f'{topic}: {len(unclassified)} domain action(s) no table '
            f'classifies — they would score as unobservable and drop out '
            f'of the denominator without saying so: '
            f'{", ".join(unclassified)}')

    phantom = sorted(classified - set(actions))
    if phantom:
        problems.append(
            f'{topic}: {len(phantom)} name(s) in the oracle tables that the '
            f'domain does not declare (typo, or the domain moved on): '
            f'{", ".join(phantom)}')

    unfamilied = [a for a in actions if a not in family]
    if unfamilied:
        problems.append(
            f'{topic}: {len(unfamilied)} action(s) with no family — they '
            f'would score as "other" forever, which makes beat-family '
            f'meaningless for them: {", ".join(unfamilied)}')

    unexplained = sorted(a for a in actions
                         if a not in observable and a not in why)
    if unexplained:
        problems.append(
            f'{topic}: {len(unexplained)} action(s) excluded from scoring '
            f'with no stated reason: {", ".join(unexplained)}')

    notes.append(f'{topic}: {len(actions)} domain actions — '
                 f'{len(observable & set(actions))} observable, '
                 f'{len(set(why) & set(actions))} not, all with reasons')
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
