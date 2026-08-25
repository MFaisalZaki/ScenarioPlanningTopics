"""polyscene — a generic scenario generator.

An ASP engine that finds the widest sound story a world admits, and a
`Topic` you extend to say what the world IS. The engine is
domain-independent: it knows how to tell a sound story about some world,
not which. Supply a topic and it becomes a scenario planner for that
domain.

    from polyscene import ScenarioEngine, Topic

    class MyTopic(Topic):
        name = 'my-world'
        domain = 'domain.pddl'
        encodings = ['my-world.lp']
        def ground(self): ...
        def facts(self, task): ...

    engine = ScenarioEngine(MyTopic(), horizon=5)
    print(engine.outcome(budget=300).narrate())

`outcome` returns a ScenarioSet: a sequence of scenarios that can also
state the opening board once and tabulate how its tellings differ — one
telling by default, many for a topic built with `spread=[axes]`.

`outcome` promises distinct tellings and nothing about shared states —
two of them may part at beat one. Where the question is instead "what
ELSE could have happened from here", `forks` gives the other promise:
every telling out of a fork has lived the same prefix, and the solver
picks the cut.

    seed  = engine.outcome(budget=300, k=1)[0]
    other = engine.forks(seed, budget=300, k=3)   # same past, new future

`weave` reads a run's tellings together as one story graph — every
stretch of world two of them share, and every place different pasts
re-converge on one board.

The engine attaches no probability to what it tells: a scenario is a
realistic, internally consistent future, not a forecast — realism is a
gate, and structure picks the story among the admissible.
"""

from .engine import ScenarioEngine
from .scenario import Scenario, ScenarioSet
from .topic import Topic

# importing the weave attaches ScenarioSet.graph, so a run's own set
# can be asked to read its tellings together without a second import
from .weave import beats, graph, shared_prefixes

__all__ = ['ScenarioEngine', 'Scenario', 'ScenarioSet', 'Topic',
           'beats', 'graph', 'shared_prefixes']
__version__ = '0.1.0'
