"""The Detroit topic: the election, and the game's signature couplings.

Four claims under test. The ELECTION: a spread on the engine's own
`protagonist` axis returns the same November as three different
heroes' stories. The FAMOUS DEPENDENCY: Kara's border crossing reads
the opinion ladder only Markus's conduct moves, so demanding her
crossing while forbidding his movement is UNSAT. The SONG: asking for
a sweet close forces the pacifist route (the storm always sours the
city, so sweet implies the song). And the ARMY: the violent win needs
Connor's tower — storm without wake-the-army is UNSAT.
"""

import pytest  # noqa: F401  (parity with the suite's import style)
from polyscene import ScenarioEngine

import conftest  # noqa: F401  (topics/ on path)
from detroit import DetroitTopic


class ProbedDetroit(DetroitTopic):
    """Detroit with schemas pinned told (REQUIRE) or barred (FORBID) —
    wind-tunnel pins small enough to live in the facts channel."""
    REQUIRE = ()
    FORBID = ()

    def facts(self, task):
        extra = ['#program check(t).']
        for i, c in enumerate(self.REQUIRE):
            extra.append(f'dprobe{i} :- query(t), eventName(@q("{c}"), _).')
            extra.append(f':- query(t), not dprobe{i}.')
        for c in self.FORBID:
            extra.append(f':- query(t), eventName(@q("{c}"), _).')
        return super().facts(task) + '\n' + '\n'.join(extra)


def test_the_election_returns_three_heroes():
    engine = ScenarioEngine(DetroitTopic(spread=('protagonist',)),
                            horizon=9)
    stories = engine.outcome(budget=60, k=3)
    heroes = {s.features.get('protagonist') for s in stories}
    assert heroes == {'connor', 'markus', 'kara'}


class BorderCrossing(ProbedDetroit):
    REQUIRE = ('cross-the-border',)


class BorderWithoutTheMovement(BorderCrossing):
    # the only beats that raise the opinion ladder
    FORBID = ('seize-the-airwaves', 'march-in-silence')


def test_karas_border_needs_markus_movement():
    # the game's celebrated cross-line dependency: the checkpoint reads
    # the ladder only Markus's conduct moves
    assert len(ScenarioEngine(BorderCrossing(), horizon=10)
               .outcome(budget=60, k=1)) == 1
    assert len(ScenarioEngine(BorderWithoutTheMovement(), horizon=10)
               .outcome(budget=60, k=1)) == 0


def test_a_sweet_close_is_the_song():
    # the storm always sours the city, so sweet implies the song
    stories = ScenarioEngine(DetroitTopic(ask='sweet'), horizon=10) \
        .outcome(budget=60, k=1)
    assert len(stories) == 1
    assert stories[0].features.get('did_raise_the_song') == 'yes'


class StormWithoutTheArmy(ProbedDetroit):
    REQUIRE = ('storm-the-camp',)
    FORBID = ('wake-the-army',)


def test_the_storm_needs_connors_army():
    engine = ScenarioEngine(StormWithoutTheArmy(), horizon=10)
    assert len(engine.outcome(budget=60, k=1)) == 0
