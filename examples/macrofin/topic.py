"""The macro-financial topic: a funding squeeze as a world the engine can tell.

The second full-size topic, and the first one built to be *backtestable*.
Where the CAMEO topic reads a week of news and tells a story about
states, this one reads a panel of financial conditions and tells a story
about an economy under funding pressure: who lends to it, who stops, who
backstops it, and where its market access stands at the close.

Four members, the same four every topic fills:

    domain      domain.pddl   ~40 actions from three real taxonomies
    encodings   macrofin.lp   the driver menu, four charge families,
                              the elections, nine feature axes
    ground()    here          the opening board
    facts()     here          the record the rules read as data

WHY THE BOARD IS WRITTEN BY HAND HERE. This is the first increment, and
it is deliberately network-free — the same choice `examples/toy/` makes,
for the same reason: the question it has to answer is whether the ENGINE
can tell this kind of story at all. If the contest spine cannot find an
answered exchange between a sovereign and a funding market, or the
numeric seam bites, that shows up on a board of six principals in
seconds, not after a grounder exists.

The board below is synthetic but its SHAPE is not: every field on it
corresponds to a published series, and the pointer is in the comment, so
the grounder that replaces `ground()` has a specification rather than a
blank page:

    condition ladder    BIS credit-to-GDP gap + Laeven-Valencia crisis dates
    buffer              IMF IFS reserves + BIS bank capital ratios
    confidence ladder   sovereign spreads / EMBI, BIS debt service ratios
    exposed             BIS consolidated banking statistics (bilateral)
    pegged / fx_debt    IMF AREAER + the currency composition of debt
    stressWeight        BIS credit gap + DSR, the election's input
    actionRate          IMF iMaPP action counts (17 instruments, monthly,
                        1990-) for the macroprudential classes;
                        Laeven-Valencia response frequencies for the rest

Nothing here is engine machinery; nothing in the engine knows any of it.
"""

import os
import re

from unified_planning.model import Object
from unified_planning.io import PDDLReader

from polyscene import Topic

from .grounder import MacrofinGrounder
from .narration import MacrofinScenario
from .tables import ACTION_RATE

HERE = os.path.dirname(os.path.abspath(__file__))


class MacrofinTopic(Topic):

    name = 'macrofin'

    #: the world model — the confidence ladder, the condition ladder,
    #: the fiscal-space ladder, and one number
    domain = os.path.join(HERE, 'domain.pddl')

    #: the rules that make it a world rather than a state machine
    encodings = [os.path.join(HERE, 'macrofin.lp')]

    #: the voice: the language of a financial-stability report
    scenario_class = MacrofinScenario

    #: this topic's own vocabulary tables, so `Topic.check()` catches a
    #: typo in them too — the engine's read-backs it finds by itself
    fluent_predicates = ('tieRel', 'confidenceRank', 'conditionRung')
    class_predicates = ('ladderLevel', 'mpFamily', 'mpDirection', 'reliefClass',
                        'signalClass', 'rescueClass', 'guaranteeClass',
                        'overhangClass', 'creditEvent', 'sustainedClass',
                        'symmetricClass', 'gateWeight', 'dyadExempt')

    # ------------------------------------------------------------------
    # The domain's named thresholds. The upstream compiler cannot mix two
    # fluents on one side of a numeric comparison, so `(>= (buffer ?c)
    # (defence-floor))` will not compile while `(>= (buffer ?c) 3)` will.
    # The names live in the PDDL where they are read; the values live
    # here where they are tuned; the substitution happens textually
    # before parsing. Documented as a seam rather than hidden — this is
    # the same seam the CAMEO topic carries as GdeltGrounder.DOCTRINE.
    # ------------------------------------------------------------------
    DOCTRINE = {
        'defence-floor':     3,  # the reserves an FX defence needs to be worth mounting
        'support-floor':     2,  # what lender-of-last-resort support needs on hand
        'recap-floor':       2,  # the capital a public recapitalization needs
        'rescue-floor':      5,  # what a peer needs before it can lend to anyone
        'honour-floor':      2,  # what paying a maturity through a squeeze costs
        'default-ceiling':   1,  # at or below this, the debt cannot be serviced
        'defence-cost':      2,  # what an FX defence burns
        'support-cost':      1,  # what liquidity support costs
        'recap-cost':        2,  # what a recapitalization costs
        'repricing-cost':    1,  # what wider spreads cost per beat
        'swap-relief':       3,  # what a swap line puts back
        'program-relief':    3,  # what an IMF program puts back
        'bilateral-relief':  2,  # what a peer's bilateral line puts back
    }

    # ------------------------------------------------------------------
    # THE OPENING BOARD.
    #
    # A small open economy in a credit boom, pegged to the reserve
    # currency with an open capital account and its debt in someone
    # else's money; three peers with claims on it; the funding market;
    # and the program provider. It is the standard configuration of the
    # emerging-market crisis literature, and it is set up so that the
    # interesting preconditions actually bind.
    # ------------------------------------------------------------------

    #: reserves + bank capital, per country. The engine's `capacity`.
    BUFFERS = {'alden': 9, 'dunmar': 6, 'caldis': 4, 'borvia': 4}

    #: the domestic condition ladder — one rung each, single-valued
    CONDITION = {'alden': 'calm', 'dunmar': 'calm', 'caldis': 'calm',
                 'borvia': 'boom'}

    #: the fiscal-space ladder
    SPACE = {'alden': 'space-ample', 'dunmar': 'space-ample',
             'caldis': 'space-tight', 'borvia': 'space-tight'}

    #: who issues the reserve currency. The swap line needs it, and that
    #: is what makes the swap line scarce.
    ANCHORS = ['alden']

    #: free capital mobility — one leg of the trilemma
    OPEN_ACCOUNT = ['alden', 'dunmar', 'caldis', 'borvia']

    #: borrowing in someone else's currency (Eichengreen–Hausmann)
    FX_DEBT = ['borvia']

    #: (country, anchor) — the peg, the second leg of the trilemma
    PEGS = [('borvia', 'alden')]

    #: (holder, obligor) — whose banks are on the hook for whom.
    #: BIS consolidated banking statistics supply exactly this matrix.
    #: Note alden is the ONLY anchor AND exposed to borvia, so it is the
    #: only principal on the board that can open a swap line to borvia:
    #: the same shape as the CAMEO topic's "only China can broker".
    EXPOSURES = [('alden', 'borvia'), ('caldis', 'borvia'),
                 ('dunmar', 'borvia')]

    #: standing financial partnerships (symmetric). The bilateral line
    #: needs one, so dunmar is the only peer that can extend one.
    PARTNERSHIPS = [('alden', 'dunmar'), ('dunmar', 'borvia')]

    #: the market's opening stance, per country. Everyone is funded at
    #: the open — the story is about that changing.
    CONFIDENCE = {'alden': 'funding-open', 'dunmar': 'funding-open',
                  'caldis': 'funding-open', 'borvia': 'funding-open'}

    #: the election's input: BIS credit gap + debt service ratio + the
    #: vulnerability marks, as one score. Stress is a LEVEL, not a
    #: volume — which is why this election does not have the CAMEO
    #: topic's hegemon problem, where the biggest news producer wins by
    #: construction.
    STRESS = {'borvia': 10, 'caldis': 3, 'dunmar': 2, 'alden': 1}

    #: end-state stakes: what each principal plays for (positive) or
    #: against (negative), priced by the engine's @2 tier at the close
    MOTIVES = [
        ('borvia',    ('resolved', 'borvia'),                     30),
        ('borvia',    ('in-default', 'creditors', 'borvia'),     -40),
        ('borvia',    ('restructured', 'borvia'),                -10),
        ('creditors', ('in-default', 'creditors', 'borvia'),     -25),
        ('creditors', ('funding-open', 'creditors', 'borvia'),    10),
        ('alden',     ('in-crisis', 'borvia'),                   -15),
        ('dunmar',    ('in-crisis', 'borvia'),                   -15),
        ('caldis',    ('in-crisis', 'caldis'),                   -25),
        ('imf',       ('program', 'imf', 'borvia'),               10),
    ]

    #: the record's net confidence churn: K net rung shifts per M counted
    #: pair-periods. Bounds how far a story may drift, net, in either
    #: direction. From the archive in a data-grounded run.
    DRIFT = (1, 8)

    def __init__(self, countries=None, as_of='2018-Q2', spread=()):
        """Two ways to get a board.

        `countries` given (ISO-2 codes) grounds the panel in real data:
        `MacrofinGrounder` fetches the BIS bulk statistics and the World
        Bank reserve series as of the `as_of` QUARTER and classifies the
        board from them. The quarter is the point — see the grounder's
        docstring — because a vintage-correct board is what backtesting
        needs and a live feed is not.

        `countries` omitted keeps the hand-written board below: no
        network, no cache, runs in seconds, and it is what the tutorial
        walks through. The same choice `examples/toy/` makes, for the
        same reason — the engine's behaviour is the thing being shown,
        not the data pipeline.

        `spread` is the base Topic's: the feature axes this run's
        tellings must differ on — the engine's seven plus this topic's
        nine (tightening_beats, loosening_beats, net_confidence_drift,
        opening_condition, terminal_condition, terminal_funding_state,
        resolution_mode, backstop_source, contagion_reach).

        The roles are not inputs either way. The solver elects the
        protagonist, the opposition and the supporting cast itself,
        gated by the board (macrofin.lp): the most stressed economy, the
        counterparty it depends on, and whoever has skin in the game."""
        super().__init__(spread=spread)
        self.as_of = as_of
        self.grounder = (MacrofinGrounder(countries, as_of=as_of)
                         if countries else None)

    # --- the instance -----------------------------------------------------

    @property
    def countries(self):
        return sorted(self.BUFFERS)

    @property
    def institutions(self):
        return ['creditors', 'imf']

    def ground(self):
        """The opening board, written straight into the task's init
        state.

        The engine starts from a finished board, so solving, validation
        and narration all see the same world by construction — and the
        grounded and hand-written paths produce the SAME KIND of task,
        which is the whole reason the rest of the topic never had to
        learn where its board came from."""
        if self.grounder:
            return self.grounder.ground(self.domain, self.DOCTRINE)

        # the named thresholds: drop the declarations, inline the values
        text = open(self.domain).read()
        for name, v in self.DOCTRINE.items():
            text = re.sub(r'^\s*\(%s\)\s*(?:;.*)?\n' % re.escape(name),
                          '', text, flags=re.M)
            text = text.replace(f'({name})', str(v))

        task = PDDLReader().parse_problem_string(text, None)
        task.name = 'macrofin'

        country_t = task.user_type('country')
        inst_t = task.user_type('institution')
        obj = {c: Object(c, country_t) for c in self.countries}
        obj.update({i: Object(i, inst_t) for i in self.institutions})
        task.add_objects(list(obj.values()))

        hold = lambda fluent, *names: task.set_initial_value(
            task.fluent(fluent)(*(obj[n] for n in names)), True)

        for c, x in self.BUFFERS.items():
            task.set_initial_value(task.fluent('buffer')(obj[c]), x)
        for c, rung in self.CONDITION.items():
            hold(rung, c)
        for c, rung in self.SPACE.items():
            hold(rung, c)

        for a in self.ANCHORS:
            hold('anchor', a)
        for c in self.OPEN_ACCOUNT:
            hold('open-account', c)
        for c in self.FX_DEBT:
            hold('fx-debt', c)
        for c, a in self.PEGS:
            hold('pegged', c, a)
        for a, b in self.EXPOSURES:
            hold('exposed', a, b)
        # partnerships are symmetric on the board even though the fluent
        # is directed: both sides know they are in one
        for a, b in self.PARTNERSHIPS:
            hold('partners', a, b)
            hold('partners', b, a)

        # the market's opening stance. `creditors` is the market because
        # it is the institution that carries a confidence rung — the
        # encoding derives that rather than being told it.
        for c, rung in self.CONFIDENCE.items():
            hold(rung, 'creditors', c)

        # the Fund runs programmes; the funding market does not
        hold('program-provider', 'imf')

        return task

    def facts(self, task):
        """The record the rules read as data, all of it raw counts and
        levels — every piece of smoothing and weighting is the
        encoding's business, which keeps the Python↔ASP boundary thin.

        Task-vocabulary values go out wrapped in `@q(...)`, the engine's
        spelling bridge, which respells the domain's dashes to the
        encoding's underscores at grounding time."""
        lines = []

        # the per-class rarity weights (novelty family). In a data-run
        # these come from iMaPP action counts for the macroprudential
        # classes and Laeven-Valencia response frequencies for the rest;
        # a class the record never shows prices at the cap.
        lines += [f'actionRate(@q("{n}"), {w}).'
                  for n, w in sorted(ACTION_RATE.items())]

        # the election's input, and the stake table. Both come from the
        # grounder when there is one and from the curated tables above
        # when there is not — everything downstream of here reads the
        # same facts either way.
        stress = getattr(task, 'stress_record', None) or self.STRESS
        motives = getattr(task, 'motive_record', None) or self.MOTIVES

        lines += [f'stressWeight(constant(@q("{c}")), {n}).'
                  for c, n in sorted(stress.items())]

        # the record's net confidence churn, as the engine's drift gate
        k, m = self.DRIFT
        lines.append(f'driftRate({k}, {m}).')

        # the stake table: motive(Actor, Variable, Worth). The variable
        # term is emitted whole, so any fluent arity joins the compiled
        # vocabulary directly.
        for who, (fluent, *args), worth in motives:
            var = ', '.join(f'constant(@q("{a}"))' for a in args)
            lines.append(f'motive(constant(@q("{who}")), '
                         f'variable((@q("{fluent}"), {var})), {worth}).')

        return '\n'.join(lines)
