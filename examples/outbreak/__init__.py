"""The outbreak-response topic: an epidemic and its response, told as a story.

    from outbreak import OutbreakTopic
    from polyscene import ScenarioEngine

    engine = ScenarioEngine(OutbreakTopic(), horizon=8)
    print(engine.outcome(budget=60, k=1).narrate())
"""

from .topic import OutbreakTopic
from .narration import OutbreakScenario
from .grounder import OutbreakGrounder

__all__ = ['OutbreakTopic', 'OutbreakScenario', 'OutbreakGrounder']
