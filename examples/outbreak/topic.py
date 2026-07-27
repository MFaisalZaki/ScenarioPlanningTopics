"""The outbreak topic: an epidemic and its response, as a world the engine
can tell.

The third full-size topic. Where the CAMEO topic reads a week of news and
tells a story about states, and macrofin reads a panel of financial
conditions and tells a story about an economy under funding pressure,
this one reads a case series and a policy panel and tells a story about
an outbreak: where the pathogen goes, what is done about it, who helps,
who shuts the door, and whether it is still burning at the close.

Four members, the same four every topic fills:

    domain      domain.pddl   ~48 actions from three real taxonomies
    encodings   outbreak.lp   the driver menu, four charge families,
                              the elections, nine feature axes
    ground()    here          the opening board
    facts()     here          the record the rules read as data

WHY THERE IS A HAND-WRITTEN BOARD AS WELL AS A GROUNDER. The offline
board is the default and it is deliberately network-free — the same
choice `examples/toy/` and `examples/macrofin/` make, for the same
reason: the question a reader has first is whether the ENGINE tells this
kind of story, and that is answered on a board of four countries in
seconds rather than after a 90 MB download.

The board below is synthetic but its SHAPE is not: every field on it
corresponds to a published series, and the pointer is in the comment, so
`OutbreakGrounder` has a specification rather than a blank page:

    epidemic ladder     JHU-style confirmed-case series (incidence per
                        capita and its growth) against WHO's own
                        transmission-classification scale
    capacity ladder     case burden against health-system capacity
                        (WHO/World Bank hospital beds per 1,000)
    standing measures   OxCGRT C1-C6, H2, H3, H6, H7 policy levels
    border ladder       OxCGRT C8 international travel controls
    linked / supplies   travel corridors and countermeasure supply
    stockpile           OxCGRT H4/H5 investment against population
    burdenWeight        incidence, growth and capacity as one score
    actionRate          OxCGRT indicator-transition counts for the
                        response classes; WHO Disease Outbreak News
                        frequencies for the pathogen's own register

Nothing here is engine machinery; nothing in the engine knows any of it.
"""

import os
import re

from unified_planning.model import Object
from unified_planning.io import PDDLReader

from polyscene import Topic

from .grounder import OutbreakGrounder
from .narration import OutbreakScenario
from .tables import ACTION_RATE

HERE = os.path.dirname(os.path.abspath(__file__))


class OutbreakTopic(Topic):

    name = 'outbreak'

    #: the world model — the epidemic ladder, the border ladder, the
    #: capacity ladder, the standing measures, and one number
    domain = os.path.join(HERE, 'domain.pddl')

    #: the rules that make it a world rather than a state machine
    encodings = [os.path.join(HERE, 'outbreak.lp')]

    #: the voice: the language of an outbreak situation report
    scenario_class = OutbreakScenario

    #: this topic's own vocabulary tables, so `Topic.check()` catches a
    #: typo in them too — the engine's read-backs it finds by itself
    fluent_predicates = ('tieRel', 'transmissionRank', 'borderRank',
                         'capacityRung', 'measureFluent')
    class_predicates = ('ladderLevel', 'phsmFamily', 'phsmDirection',
                        'reliefClass', 'signalClass', 'responseClass',
                        'spreadClass', 'borderTighten', 'borderEase',
                        'sustainedClass', 'symmetricClass', 'gateWeight',
                        'dyadExempt')

    # ------------------------------------------------------------------
    # The domain's named thresholds. The upstream compiler cannot mix two
    # fluents on one side of a numeric comparison, so `(>= (stockpile ?c)
    # (campaign-floor))` will not compile while `(>= (stockpile ?c) 4)`
    # will. The names live in the PDDL where they are read; the values
    # live here where they are tuned; the substitution happens textually
    # before parsing. Documented as a seam rather than hidden — the same
    # seam macrofin carries as its own DOCTRINE and the CAMEO topic as
    # GdeltGrounder.DOCTRINE.
    #
    # EVERY FLOOR EXCEEDS THE COST IT GUARDS, on purpose: the smallest a
    # stockpile can be left at is 1. See `outbreak.lp` on why that makes
    # the engine's kick_when_down charge structurally quiet here.
    # ------------------------------------------------------------------
    DOCTRINE = {
        'response-floor':     2,  # what a containment operation needs on hand
        'campaign-floor':     4,  # what a vaccination campaign needs on hand
        'care-floor':         3,  # what a hospital surge needs on hand
        'donor-floor':        5,  # what a donor needs before it can give
        'response-cost':      1,  # what one response operation costs
        'campaign-cost':      3,  # what a vaccination campaign costs
        'care-cost':          2,  # what a hospital surge costs
        'donation-relief':    2,  # what a bilateral consignment moves
        'mission-relief':     3,  # what a deployed WHO mission puts in
        'allocation-relief':  3,  # what a WHO allocation puts in
    }

    # ------------------------------------------------------------------
    # THE OPENING BOARD.
    #
    # A zoonotic emergence in the country with the reservoir and the
    # least to respond with; a neighbour down a busy corridor that has
    # already caught it; a well-resourced supplier that is not, itself,
    # at risk; and a fourth country one hop further out. It is the
    # standard configuration of the outbreak-response literature, and it
    # is set up so that the interesting preconditions actually bind.
    #
    # THE WINDOW OPENS ON A LIVE EPIDEMIC, not on a smouldering cluster,
    # and that is a considered choice rather than a dramatic one. An
    # earlier version of this board opened Serrana at `clusters`, and
    # every telling it produced converged on the same arc: test, trace,
    # contain, resurge. The heavy measures never appeared, because
    # `suppress-transmission` needs community transmission to act on, and
    # with it out of reach so were the doctrine charges that read it --
    # the prevention paradox, the barn door, flying blind. The board was
    # quietly deciding the story. Sustained transmission at the open is
    # also what the source material describes: a WHO Disease Outbreak
    # News item exists because an outbreak is already under way.
    # ------------------------------------------------------------------

    #: countermeasures and responders on hand, per country. The engine's
    #: `capacity`. Only Ostara clears `donor-floor` at the open, which is
    #: what makes generosity scarce and therefore worth telling about.
    STOCKPILE = {'serrana': 3, 'kavenne': 6, 'ostara': 9, 'melport': 5}

    #: the epidemic ladder, per country — one rung each, single-valued.
    #: WHO's transmission classification: no cases / sporadic imported
    #: cases / clusters of cases / community transmission.
    TRANSMISSION = {'serrana': 'community', 'kavenne': 'clusters',
                    'ostara': 'clear', 'melport': 'clear'}

    #: the health-system ladder
    CAPACITY = {'serrana': 'capacity-strained', 'kavenne': 'capacity-ample',
                'ostara': 'capacity-ample', 'melport': 'capacity-ample'}

    #: where the pathogen's animal reservoir sits. This is the one place a
    #: fresh emergence can happen, which is what makes `emerge` scarce.
    RESERVOIRS = ['serrana']

    #: live travel corridors (symmetric). The pathogen moves down these
    #: and nowhere else, so the graph IS the epidemic's geography.
    LINKS = [('serrana', 'kavenne'), ('kavenne', 'ostara'),
             ('kavenne', 'melport'), ('ostara', 'melport')]

    #: standing health partnerships (symmetric). `deploy-team` needs one,
    #: so Ostara is the only country that can put field epidemiologists
    #: into Serrana: the same shape as macrofin's scarce swap line and
    #: the CAMEO topic's "only China can broker".
    PARTNERSHIPS = [('ostara', 'serrana'), ('kavenne', 'melport')]

    #: (supplier, buyer) — who makes the tests, PPE and doses the other
    #: one uses. Directed, because supply is. Note Melport supplies
    #: Serrana WITHOUT a partnership, which is what puts it on the
    #: antagonist ticket: a supplier is not a friend.
    SUPPLIES = [('ostara', 'kavenne'), ('melport', 'serrana'),
                ('melport', 'ostara')]

    #: the election's input: incidence, growth and health-system capacity
    #: as one score. Burden is a LEVEL, not a volume — which is why this
    #: election does not have the CAMEO topic's hegemon problem, where the
    #: biggest news producer wins by construction. The most populous
    #: country on the board is not automatically the worst hit.
    BURDEN = {'serrana': 10, 'kavenne': 5, 'melport': 2, 'ostara': 1}

    #: end-state stakes: what each principal plays for (positive) or
    #: against (negative), priced by the engine's @2 tier at the close.
    #:
    #: THE PATHOGEN GETS NONE, deliberately. It is an agent because the
    #: contest needs one, not because it wants anything, and giving it a
    #: stake in its own transmission would put the @2 tier in the absurd
    #: position of scoring the epidemic's success against the response's.
    #: The consequence is stated rather than hidden: the engine's own_goal
    #: charge can never fire on the antagonist in this topic.
    MOTIVES = [
        ('serrana', ('contained', 'serrana'),                    30),
        ('serrana', ('community', 'disease-x', 'serrana'),       -30),
        ('serrana', ('capacity-overwhelmed', 'serrana'),         -20),
        ('kavenne', ('contained', 'kavenne'),                     20),
        ('kavenne', ('community', 'disease-x', 'kavenne'),       -30),
        ('kavenne', ('community', 'disease-x', 'serrana'),       -15),
        ('melport', ('community', 'disease-x', 'melport'),       -30),
        ('melport', ('community', 'disease-x', 'kavenne'),       -15),
        ('ostara',  ('community', 'disease-x', 'ostara'),        -30),
        ('ostara',  ('community', 'disease-x', 'kavenne'),       -15),
        ('who',     ('contained', 'serrana'),                     15),
        ('who',     ('mission', 'who', 'serrana'),                10),
    ]

    #: the record's net transmission churn: K net rung shifts per M
    #: counted pair-periods. Bounds how far a story may drift, net, in
    #: either direction — an epidemic that walks up and down the
    #: classification scale faster than any recorded one is not a
    #: scenario. From the case archive in a data-grounded run.
    DRIFT = (1, 6)

    def __init__(self, countries=None, as_of='2020-03-01', spread=()):
        """Two ways to get a board.

        `countries` given (ISO-2 codes) grounds the panel in real data:
        `OutbreakGrounder` fetches the OxCGRT policy panel, a JHU-style
        confirmed-case series and WHO's Disease Outbreak News as of the
        `as_of` DATE and classifies the board from them. The date is the
        point — see the grounder's docstring — because a vintage-correct
        board is what backtesting needs and a live feed is not.

        `countries` omitted keeps the hand-written board below: no
        network, no cache, runs in seconds, and it is what the README
        walks through.

        `spread` is the base Topic's: the feature axes this run's
        tellings must differ on — the engine's seven plus this topic's
        nine (closure_beats, easing_beats, net_transmission_drift,
        opening_transmission, terminal_transmission, containment_mode,
        support_source, spread_reach, terminal_stringency).

        The roles are not inputs either way. The solver elects the
        protagonist, the opposition and the supporting cast itself, gated
        by the board (outbreak.lp): the worst-hit country, whatever is
        actually working against it, and whoever has skin in the game."""
        super().__init__(spread=spread)
        self.as_of = as_of
        self.grounder = (OutbreakGrounder(countries, as_of=as_of)
                         if countries else None)

    # --- the instance -----------------------------------------------------

    @property
    def countries(self):
        return sorted(self.STOCKPILE)

    @property
    def institutions(self):
        return ['who']

    @property
    def pathogens(self):
        return ['disease-x']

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

        task = self.parse(self.domain, self.DOCTRINE)
        task.name = 'outbreak'

        country_t = task.user_type('country')
        inst_t = task.user_type('institution')
        path_t = task.user_type('pathogen')
        obj = {c: Object(c, country_t) for c in self.countries}
        obj.update({i: Object(i, inst_t) for i in self.institutions})
        obj.update({p: Object(p, path_t) for p in self.pathogens})
        task.add_objects(list(obj.values()))

        hold = lambda fluent, *names: task.set_initial_value(
            task.fluent(fluent)(*(obj[n] for n in names)), True)

        pathogen = self.pathogens[0]

        for c, x in self.STOCKPILE.items():
            task.set_initial_value(task.fluent('stockpile')(obj[c]), x)
        for c, rung in self.TRANSMISSION.items():
            hold(rung, pathogen, c)
        for c, rung in self.CAPACITY.items():
            hold(rung, c)

        for c in self.RESERVOIRS:
            hold('reservoir', c)

        # corridors and partnerships are symmetric on the board even
        # though the fluents are directed: both ends know they are in one
        for a, b in self.LINKS:
            hold('linked', a, b)
            hold('linked', b, a)
            # the border ladder opens at C8 = 0 on every live corridor,
            # in both directions. A control on a route nobody travels is
            # not a measure, so unlinked pairs carry no rung at all.
            hold('border-open', a, b)
            hold('border-open', b, a)
        for a, b in self.PARTNERSHIPS:
            hold('partners', a, b)
            hold('partners', b, a)
        # supply is directed, because it is
        for a, b in self.SUPPLIES:
            hold('supplies', a, b)

        # WHO coordinates a response; nobody else on the board does
        hold('coordinator', 'who')

        return task

    @staticmethod
    def parse(domain, doctrine):
        """The domain, with its named thresholds inlined: drop the
        declarations, substitute the values, parse.

        Shared with the grounder so the two paths cannot drift — there is
        exactly one place in this topic that turns `domain.pddl` into a
        task."""
        text = open(domain).read()
        for name, v in doctrine.items():
            text = re.sub(r'^\s*\(%s\)\s*(?:;.*)?\n' % re.escape(name),
                          '', text, flags=re.M)
            text = text.replace(f'({name})', str(v))
        return PDDLReader().parse_problem_string(text, None)

    def facts(self, task):
        """The record the rules read as data, all of it raw counts and
        levels — every piece of smoothing and weighting is the encoding's
        business, which keeps the Python↔ASP boundary thin.

        Task-vocabulary values go out wrapped in `@q(...)`, the engine's
        spelling bridge, which respells the domain's dashes to the
        encoding's underscores at grounding time."""
        lines = []

        # the per-class rarity weights (novelty family). In a data-run
        # these come from the record: OxCGRT indicator-transition counts
        # for the response classes, WHO Disease Outbreak News frequencies
        # for the pathogen's. A class the record never shows prices at
        # the cap.
        rates = getattr(task, 'rate_record', None) or ACTION_RATE
        lines += [f'actionRate(@q("{n}"), {w}).' for n, w in sorted(rates.items())]

        # the election's input, and the stake table. Both come from the
        # grounder when there is one and from the curated tables above
        # when there is not — everything downstream of here reads the
        # same facts either way.
        burden = getattr(task, 'burden_record', None) or self.BURDEN
        motives = getattr(task, 'motive_record', None) or self.MOTIVES

        lines += [f'burdenWeight(constant(@q("{c}")), {n}).'
                  for c, n in sorted(burden.items())]

        # the record's net transmission churn, as the engine's drift gate
        k, m = getattr(task, 'drift_record', None) or self.DRIFT
        lines.append(f'driftRate({k}, {m}).')

        # the stake table: motive(Actor, Variable, Worth). The variable
        # term is emitted whole, so any fluent arity joins the compiled
        # vocabulary directly.
        for who, (fluent, *args), worth in motives:
            var = ', '.join(f'constant(@q("{a}"))' for a in args)
            lines.append(f'motive(constant(@q("{who}")), '
                         f'variable((@q("{fluent}"), {var})), {worth}).')

        return '\n'.join(lines)
