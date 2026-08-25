"""The braintrust topic: a Pixar-shaped fable told under the craft pack.

Two things live in this folder and this class wires them together:

- ``craft/`` — the GENERIC half: rules of good storytelling from the
  craft literature (the Pixar story rules, Kenn Adams' story spine,
  Aristotle's Poetics), written engine-shaped: no fluent, action class
  or constant of any world is named, everything world-shaped arrives
  as data through the story-bible contract in craft-interface.lp.

- the fable — the demonstration world: Scrap the harbour tug, her cup
  and her old ferry, sized so every craft rule has something to bite.

Swap the fable for another world and the craft pack goes along
unchanged — that is the topic's whole claim, and the pack's road into
``src/polyscene/`` once a second world has proved it.
"""

import os

from unified_planning.io import PDDLReader

from polyscene import Topic

from .narration import FableScenario


class FableTopic(Topic):

    HERE = os.path.dirname(os.path.abspath(__file__))
    CRAFT = os.path.join(HERE, 'craft')

    name = 'fable'

    #: the voice: story prose, the close read off the model, and the
    #: spine phases printed as the section marks they are
    scenario_class = FableScenario

    #: the world model
    domain  = os.path.join(HERE, 'fable.pddl')
    problem = os.path.join(HERE, 'fable-init.pddl')

    #: the craft pack first (the generic rules), then the world's own
    #: plumbing, then its tables — clingo resolves globally, so this is
    #: a reading order, not a requirement
    encodings = [os.path.join(CRAFT, 'craft-interface.lp'),
                 os.path.join(CRAFT, 'craft-tuning.lp'),
                 os.path.join(CRAFT, 'spine.lp'),
                 os.path.join(CRAFT, 'fortune.lp'),
                 os.path.join(CRAFT, 'hero.lp'),
                 os.path.join(HERE, 'fable.lp'),
                 os.path.join(HERE, 'fable-facts.lp')]

    #: this topic's own vocabulary tables, for Topic.check()
    fluent_predicates = ('tieFluent',)
    class_predicates = ('directedPos',)

    def __init__(self, spread=(), ask=None):
        """`ask` pins the resolution quadrant the telling must close in
        (sweet | bittersweet | hollow | tragic) — Coats' rule 7 as
        backcasting: name the ending's flavour, get the soundest story
        that earns it. None leaves the quadrant to the objectives and
        the spread."""
        super().__init__(spread=spread)
        assert ask in (None, 'sweet', 'bittersweet', 'hollow', 'tragic'), ask
        self.ask = ask

    # --- the instance -----------------------------------------------------
    def ground(self):
        return PDDLReader().parse_problem(self.domain, self.problem)

    def facts(self, task):
        """The static tables live in fable-facts.lp; the one per-run
        fact is the asked resolution, when a run asks."""
        return f'askResolution({self.ask}).' if self.ask else ''
