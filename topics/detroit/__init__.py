"""The Detroit topic — *Detroit: Become Human*'s narrative machine,
recreated in miniature.

Three playable androids over one shared November: the topic ELECTS
its protagonist per telling (the first to use the engine's election
seam), the public-opinion ladder couples the storylines exactly as
the game's did, and the braintrust craft pack judges every telling —
its third world, unchanged.

    from polyscene import ScenarioEngine
    from detroit import DetroitTopic

    # the same month, three heroes: spread on the engine's own axis
    engine = ScenarioEngine(
        DetroitTopic(spread=('protagonist', 'ending', 'resolution')),
        horizon=14)
    for telling in engine.outcome(budget=120, k=3):
        print(telling.telling())

    # or pin the election, and render one character's flowchart
    engine = ScenarioEngine(DetroitTopic(hero='kara'), horizon=14)

See README.md for what "recreating the game" does and does not mean
here, and for the mapping between its signature features and the
engine's own machinery.
"""

from .narration import DetroitScenario
from .topic import DetroitTopic

__all__ = ['DetroitTopic', 'DetroitScenario']
