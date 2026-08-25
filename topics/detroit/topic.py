"""The Detroit topic: three playable androids, one November, elected
one telling at a time.

What this topic wires together:

- ``detroit.pddl`` — the game's narrative machine in miniature: the
  three storylines' load-bearing beats over one shared state, so the
  celebrated cross-character consequences (Markus's conduct deciding
  Kara's border) are just fluents doing what fluents do.
- ``detroit.lp`` — the protagonist ELECTION: the first topic to use
  the seam the engine always declared (roles.lp: "the domain elects
  or is told them"). A spread on the engine's own `protagonist` axis
  retells the same November as three different heroes' stories.
- the braintrust craft pack (``../braintrust/craft/``) — its third
  world, unchanged: the spine, the fortune track (which follows the
  ELECTED hero's motives), the luck law, the want/need quadrant.
"""

import os

from unified_planning.io import PDDLReader

from polyscene import Topic

from .narration import DetroitScenario

HEROES = ('connor', 'markus', 'kara')


class DetroitTopic(Topic):

    HERE = os.path.dirname(os.path.abspath(__file__))
    CRAFT = os.path.join(os.path.dirname(HERE), 'braintrust', 'craft')

    name = 'detroit'

    domain  = os.path.join(HERE, 'detroit.pddl')
    problem = os.path.join(HERE, 'detroit-init.pddl')

    #: the craft pack first, then the world's own rules and tables
    encodings = [os.path.join(CRAFT, 'craft-interface.lp'),
                 os.path.join(CRAFT, 'craft-tuning.lp'),
                 os.path.join(CRAFT, 'spine.lp'),
                 os.path.join(CRAFT, 'fortune.lp'),
                 os.path.join(CRAFT, 'hero.lp'),
                 os.path.join(HERE, 'detroit.lp'),
                 os.path.join(HERE, 'detroit-facts.lp')]

    fluent_predicates = ('ladderAxis',)
    class_predicates = ('directedPos', 'deedAxis')

    def __init__(self, spread=(), hero=None, ask=None):
        """`hero` pins the election to one playable character
        ('connor' | 'markus' | 'kara'); None leaves it to the solver
        (and to a spread on the `protagonist` axis). `ask` pins the
        resolution quadrant, as in the fable."""
        super().__init__(spread=spread)
        assert hero in (None, *HEROES), hero
        assert ask in (None, 'sweet', 'bittersweet', 'hollow', 'tragic'), ask
        self.hero = hero
        self.ask = ask
        #: the voice, built per run so the ink renderer knows whose
        #: hands are on the controller
        self.scenario_class = DetroitScenario.for_hero(hero)

    # --- the instance -----------------------------------------------------
    def ground(self):
        return PDDLReader().parse_problem(self.domain, self.problem)

    def facts(self, task):
        """The static tables live in detroit-facts.lp; per run go the
        playable menu the election draws from, and the asked
        resolution when a run asks."""
        menu = (self.hero,) if self.hero else HEROES
        lines = [f'playable(constant(@q("{h}"))).' for h in menu]
        if self.ask:
            lines.append(f'askResolution({self.ask}).')
        return '\n'.join(lines)
