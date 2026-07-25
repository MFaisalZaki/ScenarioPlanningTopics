"""The toy topic — competitive product launches between firms.

    from polyscene import ScenarioEngine
    from toy import ToyTopic

    engine = ScenarioEngine(ToyTopic(), horizon=5)
    print(engine.outcome(budget=60).narrate())
"""

from .narration import ToyScenario
from .topic import ToyTopic

__all__ = ['ToyTopic', 'ToyScenario']
