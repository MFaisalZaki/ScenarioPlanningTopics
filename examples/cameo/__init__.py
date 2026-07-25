"""The CAMEO topic — geopolitics, grounded in the GDELT news record.

    from polyscene import ScenarioEngine
    from cameo import CameoTopic

    engine = ScenarioEngine(CameoTopic(['USA', 'CHN', 'RUS']), horizon=5)
    for story in engine.outcome(budget=300):
        print(story.narrate())
"""

from .narration import CameoScenario
from .topic import CameoTopic

__all__ = ['CameoTopic', 'CameoScenario']
