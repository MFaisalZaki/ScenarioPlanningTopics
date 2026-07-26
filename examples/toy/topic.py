"""The toy topic: competitive product launches between firms.

The genericity proof, in Python. Everything that makes a story sound —
the causal chain, the escalation ladder, the implausibility families, the
objective stack — comes from polyscene unchanged. This file supplies only
what a world has to: an action space, a page of rules, an opening board,
and a voice.

Compare `examples/cameo/topic.py`. Same four members, same shape, a
domain with nothing whatever to do with geopolitics.

Unlike the CAMEO topic there is no grounder here: the opening board is
written by hand rather than inferred from a news record, which keeps the
example runnable with no network and no cache.
"""

import os

from unified_planning.model import Object
from unified_planning.io import PDDLReader

from polyscene import Topic

from .narration import ToyScenario

HERE = os.path.dirname(os.path.abspath(__file__))


class ToyTopic(Topic):

    name = 'toy-launch'

    #: the action space: 7 market/PR moves over an intensity ladder
    domain = os.path.join(HERE, 'domain.pddl')

    #: the rules that make it a world — the interface fills, the budget
    #: pools, and a three-clause conciliation driver menu
    encodings = [os.path.join(HERE, 'toy-launch.lp')]

    #: the voice: trade-press prose
    scenario_class = ToyScenario

    #: the opening board. acme and globex are established rivals; hooli
    #: is a newcomer, a stranger to both — so a thaw between hooli and
    #: either incumbent has no standing relation to rest on, and the
    #: engine's thaw_from_nowhere must price it.
    SHARES = {'acme': 6, 'globex': 5, 'hooli': 2}
    FEUDS = [('acme', 'globex')]

    #: end-state stakes: what each firm plays FOR (positive) — the
    #: engine's @2 tier prices these at the window's close
    MOTIVES = [('acme', ('allied', 'acme', 'hooli'), 4),
               ('globex', ('feud', 'globex', 'acme'), 3)]

    #: the standing question. Naming both roles keeps the example
    #: deterministic; drop them and the engine elects from the board.
    PROTAGONIST = 'acme'
    ANTAGONIST = 'globex'

    def __init__(self, protagonist=PROTAGONIST, antagonist=ANTAGONIST,
                 spread=()):
        """`protagonist` / `antagonist` name the roles, or None to leave
        the question unasked (the engine then bids on whatever the board
        offers).

        `spread` is the base Topic's: the feature axes this run's
        tellings must differ on."""
        super().__init__(spread=spread)
        self.protagonist = protagonist
        self.antagonist = antagonist

    # --- the instance -----------------------------------------------------

    def ground(self):
        """The opening board, written straight into the task's init
        state: three firms, their market shares, and one standing feud.

        The engine starts from a finished board — exactly as the CAMEO
        topic does, except that topic infers its board from GDELT and
        this one states it."""
        task = PDDLReader().parse_problem_string(open(self.domain).read(), None)
        task.name = 'toy-launch'
        firm_t = task.user_type('firm')
        firms = {f: Object(f, firm_t) for f in self.SHARES}
        task.add_objects(list(firms.values()))

        for f, share in self.SHARES.items():
            task.set_initial_value(task.fluent('share')(firms[f]), share)
        # a feud is symmetric on the board even though the fluent is
        # directed: both firms know they are in it
        for a, b in self.FEUDS:
            task.set_initial_value(task.fluent('feud')(firms[a], firms[b]), True)
            task.set_initial_value(task.fluent('feud')(firms[b], firms[a]), True)
        return task

    def facts(self, task):
        """The instance data the rules read: the stake table, and the
        role questions if they were asked.

        Task-vocabulary values go out wrapped in `@q(...)`, the engine's
        spelling bridge. Everything else this topic needs — the intensity
        ladder, the rarity table, the budget pools — is static, so it
        lives in `toy-launch.lp` rather than here."""
        lines = []

        # the stake table: motive(Actor, Variable, Worth). The variable
        # term is emitted whole, so any fluent arity joins the compiled
        # vocabulary directly
        for who, (fluent, *args), worth in self.MOTIVES:
            var = ', '.join(f'constant(@q("{a}"))' for a in args)
            lines.append(f'motive(constant(@q("{who}")), '
                         f'variable((@q("{fluent}"), {var})), {worth}).')

        # the standing question, one fact each — roles.lp asks them
        if self.protagonist:
            lines.append(f'protagonist(constant(@q("{self.protagonist}"))).')
        if self.antagonist:
            if not self.protagonist:
                raise ValueError('an antagonist needs a protagonist to oppose')
            if self.antagonist == self.protagonist:
                raise ValueError('protagonist and antagonist must differ')
            lines.append(f'antagonist(constant(@q("{self.antagonist}"))).')

        return '\n'.join(lines)
