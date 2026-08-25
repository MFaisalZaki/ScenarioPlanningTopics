"""Shared fixtures for the topic suites.

The topics are not installed packages — they live under `topics/`, and
every driver reaches them by putting that directory on the path. The
tests do the same (`test_grounder_coverage.py` does it inline), so a
suite imports a topic exactly the way its own `main.py` does.

The hops world is the tests' own instrument: a four-layer diamond
(`fixtures/hops.pddl`) small enough that the whole telling pool is
knowable by hand, which is what makes an exhaustion claim checkable.
"""

import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'topics'))

from unified_planning.io import PDDLReader  # noqa: E402
from unified_planning.plans import ActionInstance  # noqa: E402
from polyscene import Topic  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures')

#: the wine-dark topic's own rules, loaded over the hops fixture: the
#: file names no schema, object or fluent of its world, so it stays
#: loadable against any of them — which is what these suites test
WINEDARK = os.path.join(REPO, 'topics', 'winedark', 'winedark.lp')


def ai(task, name, *args):
    """A ground ActionInstance from words — the tests' one spelling of
    a beat, shared by every suite that lays plans by hand."""
    em = task.environment.expression_manager
    return ActionInstance(task.action(name),
                          tuple(em.ObjectExp(task.object(a)) for a in args))


class HopsTopic(Topic):
    """The four-layer diamond world (tests/fixtures/): eight four-beat
    walks to the goal, the whole telling pool knowable by hand."""
    name = 'hops'
    domain = os.path.join(FIXTURES, 'hops.pddl')
    encodings = ()

    def ground(self):
        return PDDLReader().parse_problem(
            self.domain, os.path.join(FIXTURES, 'hops-init.pddl'))

    def facts(self, task):
        return ''


class BareHops(HopsTopic):
    """Hops with winedark.lp loaded and no facts: no fates, no tables —
    every topic rule guarded quiet, but the retell machinery live."""
    encodings = (WINEDARK,)
