"""The braintrust topic — the craft of story as a generic program.

The ``craft/`` pack encodes rules of good storytelling from the
literature (the Pixar story rules, Kenn Adams' story spine,
Aristotle's Poetics) the way the engine's foresight pack encodes the
CSF handbook: generically, as data-driven rules that name nothing of
any world. The fable — Scrap the harbour tug, her cup and her old
ferry — is the demonstration world the pack is proved on.

    from polyscene import ScenarioEngine
    from braintrust import FableTopic

    engine = ScenarioEngine(FableTopic(spread=('resolution', 'arc')),
                            horizon=12)
    seed = engine.outcome(budget=90, k=1)[0]
    print(seed.narrate())

    # rule 7 as backcasting: ask for the Pixar house ending
    engine = ScenarioEngine(FableTopic(ask='bittersweet'), horizon=12)

See README.md for the literature map — which craft rules were
encodable, which the engine already owned, and which resist logic.
"""

from .narration import FableScenario
from .topic import FableTopic

__all__ = ['FableTopic', 'FableScenario']
