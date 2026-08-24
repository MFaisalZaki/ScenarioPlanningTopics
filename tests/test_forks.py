"""Solver-chosen cuts: fork a telling where the raised axes differ.

The goal-open hops diamond at horizon 2 makes the whole answer
knowable by hand: with (at d) and (at e) declared as the two fates,
the closed tellings are exactly the four two-beat walks a→{b,c}→{d,e}
(horizon 2 exactly, because no-repeated-states forbids an idle tail).
Under spread=('fate',) a seed closing on one fate has exactly ONE
fork — the deepest road to the other fate; the second road shares
that fate's fingerprint and is no new story. A world whose only fate
is the seed's own has no fork at all (proven). The arc axis needs
schemas of differing weight, which hops cannot stage — it is
exercised against the real domain.
"""

import os

import pytest
from unified_planning.io import PDDLReader
from polyscene import ScenarioEngine, beats

from conftest import FIXTURES, WINEDARK, HopsTopic
from test_close import FatedHops


class TwoFated(HopsTopic):
    encodings = (WINEDARK,)

    def ground(self):
        return PDDLReader().parse_problem(
            self.domain, os.path.join(FIXTURES, 'hops-open.pddl'))

    def facts(self, task):
        return ('fateNeed(d, variable((@q("at"), constant(@q("d"))))). '
                'fateNeed(e, variable((@q("at"), constant(@q("e"))))).')


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_the_solver_cuts_as_late_as_the_raised_axes_allow():
    engine = ScenarioEngine(TwoFated(spread=('fate',)), horizon=2)
    seed = engine.outcome(budget=30, k=1)[0]
    fk = engine.forks(seed, budget=30, k=10)

    # one fork: the deepest road to the other fate — the second road
    # shares that fate's fingerprint and is no new story. Proven dry.
    assert len(fk) == 1
    assert fk.exhausted
    seed_end = beats(seed)[-1][1][1]
    assert beats(fk[0])[-1][1][1] == ({'d', 'e'} - {seed_end}).pop()
    assert beats(fk[0])[:1] == beats(seed)[:1]


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_no_new_fingerprint_means_no_fork():
    # the world's only terminal line is the seed's own fate: under
    # spread=('fate',) every telling retells the seed's fingerprint,
    # and the emptiness is the solver's proof
    engine = ScenarioEngine(FatedHops(close='h', spread=('fate',)), horizon=4)
    seed = engine.outcome(budget=30, k=1)[0]
    fk = engine.forks(seed, budget=30, k=5)
    assert len(fk) == 0
    assert fk.exhausted
