"""The Wine-Dark topic: Homer's Odyssey as a world the engine can tell.

This is the story half of the contract — the PDDL domain whose schemas
are the poem's own beats, the instance that opens where the poem does
(Troy fallen, the fleet leaving), the `winedark.lp` rules that make it
a world (the closing constraint, the no-repeated-states constraint,
the diversity axes, the retell seam forks() drives), and the static
vocabulary tables those rules read.

Nothing here is engine machinery; nothing in the engine knows any of it.
"""

import os

from unified_planning.io import PDDLReader

from polyscene import Topic

from .narration import WineDarkScenario


class WineDarkTopic(Topic):

    HERE = os.path.dirname(os.path.abspath(__file__))

    name = 'wine-dark'

    #: the voice: story prose, the fate read off the model, and the
    #: state-description engine the ink knots draw context from
    scenario_class = WineDarkScenario

    #: the world model — domain and instance share this one file, and
    #: the game layer lives in its `;; @` comment directives
    domain  = os.path.join(HERE, 'wine-dark.pddl')
    problem = os.path.join(HERE, 'wine-dark-init.pddl')

    #: the rules that make it a world rather than a state machine, and
    #: the vocabulary tables those rules consume — static data, edited
    #: by hand when the domain changes
    encodings = [os.path.join(HERE, 'winedark.lp'),
                 os.path.join(HERE, 'winedark-facts.lp')]

    #: this topic's own vocabulary tables, so polyscene's `Topic.check()`
    #: catches a typo in a literal citation of them too
    fluent_predicates = ('tieFluent', 'ladderAxis')
    class_predicates = ('directedPos', 'deedAxis')

    def __init__(self, spread=()):
        super().__init__(spread=spread)

    # --- the instance -----------------------------------------------------
    def ground(self, state=None):
        if state is None:
            return PDDLReader().parse_problem(self.domain, self.problem)

        rettask = PDDLReader().parse_problem(self.domain)
        assert False, "TODO: reconsturct the task from a state."
        return rettask

    def facts(self, task):
        """Nothing to compute: this topic's facts are static data in
        winedark-facts.lp, loaded with the encodings."""
        return ''
