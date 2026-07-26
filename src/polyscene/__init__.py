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

The engine attaches no probability to what it tells: a scenario is a
realistic, internally consistent future, not a forecast — realism is a
gate, and structure picks the story among the admissible.
"""

from .engine import ScenarioEngine
from .scenario import Scenario, ScenarioSet
from .topic import Topic

__all__ = ['ScenarioEngine', 'Scenario', 'ScenarioSet', 'Topic']
__version__ = '0.1.0'
