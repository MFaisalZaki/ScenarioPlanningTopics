"""The CAMEO topic: last week's news as a world the engine can tell.

This is the geopolitics half of the contract — the PDDL domain whose 65
actions abstract the CAMEO event taxonomy, the `geopolitics.lp` rules
that make it a world (the escalation ladder, the doctrine family, the
narration ledger), a GDELT grounder that fills the opening state from
the record, and the observed counts the rules read as data.

Nothing here is engine machinery; nothing in the engine knows any of it.
"""

import os

from polyscene import Topic

from .grounder import GdeltGrounder
from .narration import CameoScenario
from .tables import OBSERVABLE, LADDER_LEVEL, SEVERITY

HERE = os.path.dirname(os.path.abspath(__file__))


class CameoTopic(Topic):

    name = 'cameo'

    #: the world model — 65 actions abstracting the CAMEO taxonomy
    domain = os.path.join(HERE, 'domain.pddl')

    #: the rules that make it a world rather than a state machine
    encodings = [os.path.join(HERE, 'geopolitics.lp')]

    #: the voice: news-style prose, roles, drivenBy clauses
    scenario_class = CameoScenario

    #: this topic's own vocabulary tables, so `Topic.check()` catches a
    #: typo in them too — the engine's own read-backs (holds1/holds2,
    #: event1..4, numval) it finds without being told
    fluent_predicates = ('tieRel', 'ladderRank', 'pressureMark', 'tieFluent')
    class_predicates = ('thawClass', 'talkClass', 'settlingClass',
                        'concessionClass', 'gateWeight', 'sustainedClass',
                        'symmetricClass', 'brokerSymClass', 'dyadExempt')

    def __init__(self, countries, as_of=None, history_weeks=26, spread=(),
                 focal=None):
        """The window.

        `countries` is the grounded cast (ISO-3 codes or full names) and
        `as_of` anchors the week historically (reproducible from the
        cache). `history_weeks` is how many past windows the grounder
        walks for the data-derived rates — the per-root rarity weights
        and the ladder drift gate; 0 skips the walk and prices rarity
        from the instance week alone.

        `spread` is the base Topic's: the feature axes this window's
        tellings must differ on — the engine's own plus this topic's
        (coercive_beats, conciliatory_beats, net_stance_drift,
        opening_sign, terminal_sign).

        `focal` NOMINATES the protagonist — one country (ISO-3 or full
        name), and the story is that country's. It rides the topic's
        own `focalCountry` input (geopolitics.lp), so naming it
        short-circuits the record-gated election entirely: `namedFocal`
        fires and the nominee/choice rules go inert. A caller that
        wants a spread of protagonists grounds once per nominee — the
        role is fixed at ground time, not per solve.

        Left None, the roles are not inputs at all: the solver elects
        the protagonist, the opposition and the supporting cast itself,
        record-gated (geopolitics.lp). The opposition and the
        supporting cast stay elected either way — nominating the focal
        says whose story it is, not who opposes them. The assumption
        license needs no argument either: `abduction.lp` stands while
        the engine loads it, and a premise is stated only if no
        premise-free story matches the story tiers."""
        super().__init__(spread=spread)
        self.history_weeks = history_weeks
        self.focal = focal
        self.grounder = GdeltGrounder(countries, as_of=as_of)

    # --- the instance -----------------------------------------------------

    def ground(self):
        """The window as a finished board: the grounder downloads the
        GDELT exports, classifies every dyad onto the escalation ladder,
        adds the curated tables the event stream cannot see, and writes
        all of it into the init state of a task parsed from the domain
        PDDL — so solving, validation and narration see the same world
        by construction.

        A nominated `focal` is written in as the one extra fact the
        board carries beyond the record: the task-vocabulary spelling
        wrapped in @q, like every other driver fact."""
        task = self.grounder.ground(self.domain,
                                    history_weeks=self.history_weeks)
        if self.focal:
            name = self.grounder.pddl_name(self.grounder.to_code(self.focal))
            task.extra_facts = list(getattr(task, 'extra_facts', None) or [])
            task.extra_facts.append(f'focalCountry(constant(@q("{name}"))).')
        return task

    def facts(self, task):
        """The observed records, dumped raw — task-vocabulary values
        go out in their own spelling wrapped in @q (runtime.lp),
        which respells them to the encoding's underscores at
        grounding; the encodings read them as data: the news-feed
        table (OBSERVABLE) as observable/3 and task.event_record as
        observed/4 (the frequency and motive families), the ladder
        and severity tables as escalationLevel/2 + severity/2,
        task.freq_record as
        rootRate/2, task.transition_record's net ladder drift as
        driftRate/2, and task.motive_record as motive/3. (The opening
        state itself needs no facts anymore: the grounder infers it
        and writes it into the task init before compilation.)"""
        lines = [f'observable(@q("{base}"), "{root}", @q("{kind}")).'
                 for base, (root, kind) in sorted(OBSERVABLE.items())]

        # the ladder-level and severity tables, as facts (the
        # encoding's ladder machinery and frequency family read them
        # like observable/3)
        lines += [f'escalationLevel(@q("{n}"), {l}).'
                  for n, l in sorted(LADDER_LEVEL.items())]
        lines += [f'severity(@q("{n}"), {d}).'
                  for n, d in sorted(SEVERITY.items())]

        countries = [str(o.name) for o in task.objects(task.user_type('country'))]
        name_of = {self.grounder.to_code(c): c for c in countries}

        lines += [f'observed(constant(@q("{name_of[a]}")), '
                  f'constant(@q("{name_of[b]}")), "{root}", {n}).'
                  for (a, b, root), n in sorted((getattr(task, 'event_record', None) or {}).items())
                  if a in name_of and b in name_of]

        roots = sorted({r for r, _ in OBSERVABLE.values()})

        # the frequency family's data-derived base rates: per-root
        # rarity of the record (task.freq_record), completed over the
        # domain's own roots — a root the record never shows prices
        # at the cap
        rate = getattr(task, 'freq_record', None) or {}
        if rate:
            lines += [f'rootRate("{root}", {rate.get(root, 8)}).'
                      for root in roots]

        # the same rarity read per dyad (task.dyad_freq_record, priced
        # by the grounder against what the board's own split predicts
        # for a pair this size). Directions are pooled, because the
        # verdict rules read a dyad symmetrically, so the fact goes out
        # for both orders and a beat matches whichever way it is told.
        # A (pair, root) the walk never saw is simply absent and the
        # class falls back to the board-wide rootRate/2. Read only
        # under -c dyad_rarity=1 (geopolitics.lp); inert otherwise, so
        # the dump stays comparable with runs made before the switch.
        dyad_rate = getattr(task, 'dyad_freq_record', None) or {}
        lines += [f'rootRateOn("{root}", '
                  f'constant(@q("{name_of[x]}")), '
                  f'constant(@q("{name_of[y]}")), {w}).'
                  for (a, b, root), w in sorted(dyad_rate.items())
                  if a in name_of and b in name_of
                  for x, y in ((a, b), (b, a))]

        # the ladder's net weekly drift in the walked record: thaw
        # and souring nearly balance in the archive, so the encoding
        # gates a story's net ladder drift (either direction) against
        # this rate — dumped as |down - up| over all counted
        # pair-week transitions
        order = ('neutral', 'tense', 'hostile', 'in-conflict')
        ladder_rows = getattr(task, 'transition_record', None) or {}
        if ladder_rows:
            down = up = m = 0
            for frm, row in ladder_rows.items():
                for to, n in row.items():
                    if frm not in order or to not in order:
                        continue
                    m += n
                    if order.index(to) < order.index(frm):
                        down += n
                    elif order.index(to) > order.index(frm):
                        up += n
            lines.append(f'driftRate({abs(down - up)}, {m}).')

        # the motive table: directed end-state stakes the motive family
        # prices at the window's close — the variable term is emitted
        # whole, so any fluent arity joins the compiled vocabulary
        # directly
        for c, fluent, args, w in (getattr(task, 'motive_record', None) or []):
            var = ', '.join(f'constant(@q("{a}"))' for a in args)
            lines.append(f'motive(constant(@q("{c}")), '
                         f'variable((@q("{fluent}"), {var})), {int(w)}).')

        # raw fact strings riding on the task verbatim — how tests
        # set per-run standing-question facts the encodings read
        lines += [str(f) for f in (getattr(task, 'extra_facts', None) or [])]
        return '\n'.join(lines)
