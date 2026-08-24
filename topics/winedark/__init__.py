"""The Wine-Dark topic — Homer's Odyssey as a world the engine can tell.

The *Iliad* and *Odyssey* merged into one continuous, fully editable
timeline: sixty-odd schemas, twelve episodes from Troy to Ithaca, four
meters, and terminal lines a telling must actually CLOSE on.

    from polyscene import ScenarioEngine
    from winedark import WineDarkTopic

    engine = ScenarioEngine(WineDarkTopic(spread=('fate', 'arc')),
                            horizon=12)
    seed = engine.outcome(budget=300, k=1)[0]
    print(seed.narrate())

    # and the question the topic exists to ask — what ELSE could have
    # happened, from as deep a cut as a different story allows
    for other in engine.forks(seed, budget=300, k=3):
        print(other.telling())

See README.md for the world, the axes, and the rewind game the tellings
are grown for.
"""

from .narration import WineDarkScenario
from .topic import WineDarkTopic

__all__ = ['WineDarkTopic', 'WineDarkScenario']
