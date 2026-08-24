"""A telling must CLOSE: the terminal-line constraint in winedark.lp.

The design presents complete storylines only, so the topic encoding
rejects any telling that reaches its horizon short of every terminal
line. Tested on the hops fixture with winedark.lp loaded and a fate
table injected: a reachable fate solves, an unreachable one is UNSAT —
not an error, just no story. (The constraint is guarded on fateLine,
so the fixture worlds that declare no fates keep solving; every other
test in this suite is that case.)
"""

import pytest
from polyscene import ScenarioEngine

from conftest import WINEDARK, HopsTopic


class FatedHops(HopsTopic):
    encodings = (WINEDARK,)

    def __init__(self, close='h', **kw):
        super().__init__(**kw)
        self.close = close

    def facts(self, task):
        # a fate is its needs: the line set derives from fateNeed/2,
        # and the identity term only groups them — any term serves
        return ('fateNeed(closed, variable((@q("at"), constant(@q("%s"))))).'
                % self.close)


# winedark.lp reads holds2("at", ...) — hops declares at/1, and
# Topic.check() rightly warns about the dead citation; not under test
@pytest.mark.filterwarnings('ignore::UserWarning')
def test_a_reachable_fate_closes_the_telling():
    engine = ScenarioEngine(FatedHops(close='h'), horizon=4)
    assert len(engine.outcome(budget=30, k=1)) == 1


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_a_telling_that_cannot_close_is_not_told():
    # every walk must leave b by beat 2, so no telling holds (at b) at
    # the close: UNSAT, and honestly empty
    engine = ScenarioEngine(FatedHops(close='b'), horizon=4)
    assert len(engine.outcome(budget=30, k=1)) == 0


@pytest.mark.filterwarnings('ignore::UserWarning')
def test_the_model_itself_says_which_fate_closed():
    # fateClosed/2 is shown, so a telling carries its own close — the
    # narrator reads this instead of re-evaluating the formula
    engine = ScenarioEngine(FatedHops(close='h'), horizon=4)
    seed = engine.outcome(budget=30, k=1)[0]
    assert any(s.match('fateClosed', 2) for s in seed.shown)
