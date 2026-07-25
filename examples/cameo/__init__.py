"""The CAMEO topic — geopolitics, grounded in the GDELT news record.

    from polyscene import ScenarioEngine
    from cameo import CameoTopic

    engine = ScenarioEngine(CameoTopic(['USA', 'CHN', 'RUS']), horizon=5)
    print(engine.outcome(budget=300).narrate())
"""

from .narration import CameoScenario
from .topic import CameoTopic

__all__ = ['CameoTopic', 'CameoScenario']
