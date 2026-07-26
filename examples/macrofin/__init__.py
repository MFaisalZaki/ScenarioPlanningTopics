"""The macro-financial topic: a funding squeeze, told as a story.

    from macrofin import MacrofinTopic
    from polyscene import ScenarioEngine

    engine = ScenarioEngine(MacrofinTopic(), horizon=7)
    print(engine.outcome(budget=60, k=1).narrate())
"""

from .topic import MacrofinTopic
from .narration import MacrofinScenario

__all__ = ['MacrofinTopic', 'MacrofinScenario']
