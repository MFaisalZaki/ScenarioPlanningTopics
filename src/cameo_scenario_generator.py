"""Generate a realistic scenario of a grounded cameo task.

One control, one solve: compile the task with ASPPlanner, dump the
observed records as raw count facts, load the encodings (one file per
rule group — each file's header explains it; the encodings derive
the realism envelope themselves) —
and return the optimal model as a Scenario: a sound story every beat
of which the news record admits, the widest one the standing breadth
objective can find. The engine deliberately attaches no probability
to what it tells: realism is a gate, not a score.
"""

import os
import time
import clingo
import clingo.script

from unified_planning.shortcuts import CompilationKind
from aspplanners.plasp.planner import PLASPPlanner

from gdelt_grounding import GdeltGrounder
from scenario import Scenario

# runtime.lp embeds a #script (python) block — @base/@q/@pddl, the
# spelling boundary the driver facts and shown report ride on, plus
# the standalone-dump main; the pip clingo wheel gates it behind this
clingo.script.enable_python()


class CAMEOScenarioGenerator:

    HERE = os.path.dirname(os.path.abspath(__file__))
    DOMAINFILE = os.path.join(HERE, 'cameo', 'domain.pddl')  # the live model

    @staticmethod
    def _layered_encodings(root, layers):
        """The engine's .lp files, as paths relative to root: every
        layer in turn, alphabetical within each. Raises if a layer is
        missing — a renamed or emptied layer must fail loudly here
        rather than quietly assemble a program with a whole concern
        absent, which grounds fine and tells subtly unsound stories.

        Called from the class body below to build ENCODINGS, which is
        why the arguments are passed in rather than read off the class:
        the class does not exist yet at that point, and a comprehension
        cannot see class scope regardless."""
        return [os.path.join(layer, f)
                for layer in layers
                for f in sorted(os.listdir(os.path.join(root, layer)))
                if f.endswith('.lp')]

    # the encoding, in two layers, always loaded together (each file's
    # header explains it): core/ is the domain-independent engine,
    # cameo/ the topic that fills it with a world. Swapping the topic
    # layer retargets the engine with zero edits to core/ — see
    # encodings-v7/TOPIC.md for that contract.
    #
    # Load order is NOT load-bearing under clingo (constants, #defined,
    # #script registration and rule completion all resolve globally
    # before grounding, verified on both fixtures); engine-then-topic
    # is the dependency-sensible reading order, and it is the order the
    # sandbox dump's banners come out in.
    #
    # Subdirectories are listed explicitly rather than walked: a stray
    # .lp anywhere under here must not silently join the program, and a
    # renamed layer must fail loudly instead of loading nothing. The
    # fixtures (cameo/example/, toy/) are deliberately NOT loaded —
    # they are alternative instances, not part of the engine.
    ENCODINGS_DIR = os.path.join(HERE, 'encodings-v7')
    ENCODING_LAYERS = ('core', 'cameo')
    ENCODINGS = _layered_encodings(ENCODINGS_DIR, ENCODING_LAYERS)

    # incremental deepening: first stage at 5 beats (a month), then
    # this many more beats per stage until the horizon (outcome())
    STAGE_STRIDE = 4

    # how each action reads in the news feed: (CAMEO top-level root,
    # how the feed scores it). Kinds: 'dyadic' scores on the acting
    # pair, 'front' on the mobilizing country alone (any front),
    # 'pop-country' / 'country-pop' on the country of a domestic
    # (group, country) / (country, group) event, 'solo' on the lone
    # actor. Dumped as observable/3 facts.
    # attack/strike/join-war/liberate all read as root-19 war events;
    # every sanction variant — the occupier's squeeze included — is
    # root 17.
    OBSERVABLE = {
        'demand':            ('10', 'dyadic'),
        'press-demands':     ('10', 'dyadic'),
        'divert':            ('10', 'dyadic'),
        'condemn':           ('11', 'dyadic'),
        'condemn-aggression': ('11', 'dyadic'),
        'threaten':          ('13f', 'dyadic'),  # threats of FORCE
                                                 # only (138x/139) —
                                                 # diplomatic warnings
                                                 # stay root 13 and no
                                                 # longer license
                                                 # story threats
        'impose-sanctions':  ('17', 'dyadic'),
        'counter-sanctions': ('17', 'dyadic'),
        'sanction-dependent': ('17', 'dyadic'),
        'sanction-supplier': ('17', 'dyadic'),
        'mobilize':          ('15', 'front'),
        'back-ally':         ('15', 'dyadic'),
        'attack':            ('19', 'dyadic'),
        'strike':            ('19', 'dyadic'),
        'join-war':          ('19', 'dyadic'),
        'offensive':         ('19', 'dyadic'),
        'occupy':            ('19', 'dyadic'),
        'liberate':          ('19', 'dyadic'),
        'exploit-occupation': ('17', 'dyadic'),
        'skirmish':          ('19', 'dyadic'),
        'expel-diplomats':   ('16', 'dyadic'),
        'cut-aid':           ('16', 'dyadic'),
        'reject-mediation':  ('12', 'dyadic'),
        'arm-ally':          ('07', 'dyadic'),
        'summit':            ('03', 'dyadic'),
        'consult':           ('04', 'dyadic'),
        'mediate':           ('04', 'dyadic'),
        'mediate-conflict':  ('04', 'dyadic'),
        'ceasefire':         ('08', 'dyadic'),
        'surrender':         ('08', 'dyadic'),
        'deescalate':        ('08', 'dyadic'),
        'deescalate-relief': ('08', 'dyadic'),
        'concede-demand':    ('08', 'dyadic'),
        'negotiate':         ('05', 'dyadic'),
        'provide-aid':       ('07', 'dyadic'),
        'sustain-ally':      ('07', 'dyadic'),
        'forge-ties':        ('06', 'dyadic'),
        'form-alliance':     ('05', 'dyadic'),
        'defect-to':         ('16', 'dyadic'),
        'renounce-alliance': ('16', 'dyadic'),
        'protest':           ('14', 'pop-country'),
        'rise-up':           ('14', 'pop-country'),
        'yield-to-pressure': ('08', 'dyadic'),
        'crackdown':         ('17', 'country-pop'),
        'crush-uprising':    ('17', 'country-pop'),
        'backslide':         ('17', 'country-pop'),
        'concede':           ('08', 'country-pop'),
        'ease-repression':   ('08', 'country-pop'),
        'government-falls':  ('14', 'country-pop'),
        'demobilize':        ('08', 'front'),
        'recover':           ('06', 'solo'),
        'lift-sanctions':    ('08', 'dyadic'),
        'reward-reform':     ('08', 'dyadic'),
        'withdraw':          ('08', 'dyadic'),
    }

    # the escalation-ladder level per event class (unlisted = 0) and
    # the within-root severity offsets the root data cannot see (a
    # coup and a street protest are both root 14) — dumped as lvlf/2
    # and sev/2 facts; the encoding's ladder machinery (bolts,
    # dangling escalation, campaigns) and frequency family read them
    # as data, like observable/3
    LADDER_LEVEL = {
        'attack': 4, 'strike': 4, 'offensive': 4, 'occupy': 4,
        'join-war': 4, 'liberate': 4, 'crush-uprising': 4,
        'skirmish': 3,
        'impose-sanctions': 2, 'counter-sanctions': 2,
        'sanction-dependent': 2,
        'sanction-supplier': 2, 'threaten': 2, 'demand': 2,
        'press-demands': 2, 'mobilize': 2, 'arm-ally': 2, 'cut-aid': 2,
        'expel-diplomats': 2, 'crackdown': 2, 'exploit-occupation': 2,
        'reject-mediation': 1, 'renounce-alliance': 1, 'backslide': 1,
        'defect-to': 1, 'divert': 1,
    }
    SEVERITY = {
        'government-falls': 6, 'rise-up': 2,
        'join-war': 4, 'surrender': 5, 'occupy': 3, 'strike': 3,
        'attack': 2, 'liberate': 2, 'offensive': 1,
        'defect-to': 4, 'renounce-alliance': 2,
        'crush-uprising': 3, 'backslide': 1, 'exploit-occupation': 1,
        'concede-demand': 4, 'yield-to-pressure': 2,
        'form-alliance': 2, 'ceasefire': 1, 'lift-sanctions': 1,
        'reward-reform': 1, 'provide-aid': 1, 'sustain-ally': 1,
    }

    def __init__(self, countries: list, as_of: str, **args):
        """The product route: ground the live model (DOMAINFILE) from
        GDELT for these countries (ISO-3 codes or full names; as_of
        anchors the window) and compile the solver. Options in args:
        horizon (story length in beats — beats are weeks; default 5,
        practical ceiling ~13, one quarter), history_weeks (walk that
        many past windows for the data-derived rates — the per-root
        rarity weights and the ladder drift gate; default 26, 0
        skips the walk and prices rarity from the instance week
        alone), focal (the protagonist, ISO-3 code or full name:
        dumped as the focalCountry/1 fact roles.lp reads — the story
        maximizes how many counterparts the focal's standing moves
        with, and the report names whose week it was; None lets the
        solver elect one, record-gated to the week's heaviest-covered
        countries) and antagonist (the opposing force — one
        name or a list of them, same spelling: each needs the focal,
        each must clash with it at least once, and the focal-
        antagonist dyads carry as much of the telling as the
        families admit — roles.lp; None lets the solver cast
        one or more from the record's contested dyads). The assumption license
        (abduction.lp, loaded with the rest of encodings-v7/) stands by
        default: the solve searches premised and premise-free
        stories together, and a premise is stated only if no
        premise-free story matches the story tiers — posits are
        minimized above the ordinariness tiebreak. Rename abduction.lp
        out of encodings-v7/ to withdraw the license."""
        self.focal = args.get('focal')
        antagonist = args.get('antagonist')
        self.antagonists = ([antagonist] if isinstance(antagonist, str)
                            else list(antagonist or []))
        ally = args.get('ally')
        self.allies = ([ally] if isinstance(ally, str)
                       else list(ally or []))
        self.gdelt_grounder = GdeltGrounder(countries, as_of=as_of)
        task = self.gdelt_grounder.ground(
            self.DOMAINFILE,
            history_weeks=args.get('history_weeks', 26))
        self._compile(task, args.get('horizon', 5))

    def _compile(self, task, horizon):
        """The shared tail of both constructors: compile the task with
        PLASPPlanner and build the clingo control. Keeps the exact
        program handed to clingo as self.lp_program — directly
        runnable standalone (see the dump header)."""
        self.task = task
        self.horizon = horizon

        compilationlist  = []
        compilationlist += [["up_quantifiers_remover", CompilationKind.QUANTIFIERS_REMOVING]]
        compilationlist += [["up_disjunctive_conditions_remover", CompilationKind.DISJUNCTIVE_CONDITIONS_REMOVING]]

        self.planner = PLASPPlanner(self.task, 'seq', compilationlist)

        # scenario-core.lp substitutes an at-most-one pacing choice for the
        # vendored planner's exactly-one-action rule
        # (`1 {occurs(Action, t) : action(Action)} 1.`), so that rule is
        # stripped from sequential-horizon.lp here -- clingo offers no way to
        # load a file selectively, and this survives a dependency upgrade
        # where forking the file would not.
        #
        # The match is deliberately TOLERANT (any choice-rule head that
        # mentions occurs) rather than a literal-string match, so upstream
        # reflowing the rule cannot silently defeat it; and it FAILS LOUDLY
        # unless the match is unique, because a silent no-match would turn the
        # pacing layer off and yield exactly-one-action-per-step scenarios
        # that still solve and still look plausible.
        def _is_exactly_one_occurs(term):
            head = getattr(term, 'head', None) or ''
            return '{' in head and 'occurs' in head
        all_terms = list(self.planner.encoding_terms())
        to_strip = [t for t in all_terms if _is_exactly_one_occurs(t)]
        if len(to_strip) != 1:
            raise RuntimeError(
                "sequential-horizon strip: expected exactly ONE exactly-one "
                "occurs choice rule to remove, found {}. The vendored planner "
                "encoding (aspplanners sequential-horizon.lp) may have changed "
                "shape; the engine's pacing layer depends on this strip. "
                "Matched heads: {}".format(
                    len(to_strip), [str(t) for t in to_strip]))
        terms = [t for t in all_terms if not _is_exactly_one_occurs(t)]

        driver_facts = self._facts()
        base_terms = '\n'.join(map(str, terms))
        encoding_sections = []
        for name in self.ENCODINGS:
            with open(os.path.join(self.ENCODINGS_DIR, name)) as f:
                encoding_sections += ['', f'%% ------- {name} -------',
                                      f.read()]

        self.lp_program = '\n'.join((
            f'%% Complete logic program of CAMEOScenarioGenerator '
            f'(horizon {self.horizon}).',
            '%% Directly runnable — `clingo <this file>` (a python-enabled '
            'clingo build):',
            '%% the #script main in the runtime.lp section grounds base, '
            'step(1..horizon),',
            '%% check(horizon), raises the query(horizon) external and '
            'solves the full',
            '%% horizon in one shot (the driver additionally deepens in '
            'stages — same',
            '%% program, same optimum). Without a clingo binary, the pip',
            '%% wheel runs it too: python -c "from clingo.script import '
            'enable_python; \\',
            '%%   enable_python(); from clingo.application import *; \\',
            '%%   clingo_main(Application(), [\'<this file>\'])"',
            f'#const horizon={self.horizon}.',
            '',
            '%% ------- task facts (compiled by ASPPlanner) -------',
            self.planner.task_facts,
            '',
            '%% ------- driver facts (observed counts, option facts) -------',
            driver_facts,
            '',
            '%% ------- base encoding (exactly-one rule filtered out) -------',
            base_terms,
            *encoding_sections,
        ))

        # four solver threads: the v4 instances plateau early single-
        # threaded, and the portfolio reliably finds better incumbents
        # inside the same budget. bb,lin optimization: the default
        # hierarchical strategy grinds the top tier to proof and never
        # descends, so free lower-tier gains (a supporter election, an
        # extra exchange) went uncollected in every anytime incumbent
        self.ctl = clingo.Control([#'--models=0', 
                                   '-t', '1',
                                   '--opt-strategy=bb,lin'])
        self.ctl.add('base', [], self.planner.task_facts)
        self.ctl.add('base', [], driver_facts)
        self.ctl.add('base', [], base_terms)
        for name in self.ENCODINGS:
            self.ctl.load(os.path.join(self.ENCODINGS_DIR, name))

        # ONE grounding, several horizons: base, every step, and a
        # check instantiation per deepening stage (the check heads
        # are not all time-parameterized, so re-grounding check in a
        # later multi-shot step would redefine atoms — grounding all
        # stages together sidesteps that, and scenario-core.lp confines
        # the telling to the ACTIVE horizon). outcome() then deepens
        # by flipping the query externals stage by stage; learned
        # clauses carry across the solves
        self._stages = (list(range(min(5, horizon), horizon,
                                   self.STAGE_STRIDE)) + [horizon])
        parts  = [('base', [])]
        parts += [('step', [clingo.Number(t)]) for t in range(1, horizon + 1)]
        parts += [('check', [clingo.Number(s)]) for s in self._stages]
        self.ctl.ground(parts)
        self._queried = None

    def _advance(self, to):
        """Aim the query external at horizon `to` (dark everywhere
        else): the active stage of the incremental deepening."""
        if to == self._queried:
            return
        if self._queried is not None:
            self.ctl.assign_external(
                clingo.Function('query', [clingo.Number(self._queried)]),
                False)
        self.ctl.assign_external(
            clingo.Function('query', [clingo.Number(to)]), True)
        self._queried = to

    def _facts(self):
        """The observed records, dumped raw — task-vocabulary values
        go out in their own spelling wrapped in @q (runtime.lp),
        which respells them to the encoding's underscores at
        grounding; the encodings read them as data: the news-feed
        table (OBSERVABLE) as observable/3 and task.event_record as
        observed/4 (the frequency and motive families), the ladder
        and severity tables as escalationLevel/2 + severity/2,
        task.freq_record as
        rootRate/2, task.transition_record's net ladder drift as
        driftRate/2, task.motive_record as motive/3, and the focal
        and antagonist questions as one fact each. (The opening
        state itself needs no facts anymore: the grounder infers it
        and writes it into the task init before compilation.)"""
        task = self.task
        lines = [f'observable(@q("{base}"), "{root}", @q("{kind}")).'
                 for base, (root, kind) in sorted(self.OBSERVABLE.items())]

        # the ladder-level and severity tables, as facts (the
        # encoding's ladder machinery and frequency family read them
        # like observable/3)
        lines += [f'escalationLevel(@q("{n}"), {l}).'
                  for n, l in sorted(self.LADDER_LEVEL.items())]
        lines += [f'severity(@q("{n}"), {d}).'
                  for n, d in sorted(self.SEVERITY.items())]

        countries = [str(o.name) for o in task.objects(task.user_type('country'))]
        name_of = {self.gdelt_grounder.to_code(c): c for c in countries}

        # the focal and antagonist questions (the driver's `focal` /
        # `antagonist` args, code or full name): one fact each, and
        # roles.lp asks them — a role outside the cast,
        # an antagonist without a focal, or the two coinciding fails
        # here rather than silently asking nothing
        def role_name(role, value):
            code = self.gdelt_grounder.to_code(value)
            if code not in name_of:
                raise ValueError(f'{role} {value!r} is not in the '
                                 f'grounded cast {sorted(name_of.values())}')
            return name_of[code]
        if self.antagonists and not self.focal:
            raise ValueError('an antagonist needs a focal to oppose '
                             '(pass focal= as well)')
        if self.focal:
            lines += [f'focalCountry(constant(@q("{role_name("focal", self.focal)}"))).']
        for a in self.antagonists:
            antagonist = role_name('antagonist', a)
            if antagonist == role_name('focal', self.focal):
                raise ValueError('focal and antagonist must differ')
            lines += [f'antagonistCountry(constant(@q("{antagonist}"))).']
        if self.allies and not self.focal:
            raise ValueError('an ally needs a focal to support '
                             '(pass focal= as well)')
        for a in self.allies:
            ally = role_name('ally', a)
            if ally == role_name('focal', self.focal):
                raise ValueError('focal and ally must differ')
            lines += [f'allyCountry(constant(@q("{ally}"))).']

        lines += [f'observed(constant(@q("{name_of[a]}")), '
                  f'constant(@q("{name_of[b]}")), "{root}", {n}).'
                  for (a, b, root), n in sorted((getattr(task, 'event_record', None) or {}).items())
                  if a in name_of and b in name_of]

        roots = sorted({r for r, _ in self.OBSERVABLE.values()})

        # the frequency family's data-derived base rates: per-root
        # rarity of the record (task.freq_record), completed over the
        # domain's own roots — a root the record never shows prices
        # at the cap
        rate = getattr(task, 'freq_record', None) or {}
        if rate:
            lines += [f'rootRate("{root}", {rate.get(root, 8)}).'
                      for root in roots]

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

    def outcome(self, budget=None, validate=True):
        """A realistic sound story of the window — under the standing
        objectives (roles.lp / consequence.lp) the widest one, and with no
        objective set the first sound story stands: admissibility is
        the whole verdict and one admissible story is as good as
        another. Anytime when budgeted: the best story found within
        `budget` seconds stands in for the optimum. None if the task
        admits no sound story.

        Under the standing assumption license (abduction.lp) the same
        solve searches premised and premise-free stories together:
        posits are minimized between the story tiers and the
        ordinariness tiebreak, so a premised story is admitted only
        if no premise-free story matches it on the story tiers — a
        premise may buy story (breadth, spine, stakes), never
        polish.

        The solve DEEPENS: the horizon is reached in stages (5
        beats, then +4 per stage), the remaining budget split evenly
        across the remaining stages. The horizon being a maximum,
        every stage's best story is complete in itself — a
        long-horizon run holds a full story after its first slice
        and each deeper stage may only replace it with a
        lexicographically better one."""
        best, bcost = None, None
        deadline = time.monotonic() + budget if budget is not None else None
        for i, s in enumerate(self._stages):
            self._advance(s)
            # the early stages are INSURANCE — a complete story in
            # hand, cheaply — so they share half the remaining budget
            # and the full horizon gets everything left: the deep
            # search is the point, the shallow ones its safety net
            remaining = (None if deadline is None else
                         max(deadline - time.monotonic(), 0.0))
            slice_ = (remaining if s == self.horizon or remaining is None
                      else remaining / (2 * (len(self._stages) - i)))
            cand, ccost = self._solve(slice_)
            if cand is not None and (bcost is None or ccost < bcost):
                best, bcost = cand, ccost
        if best is not None and validate:
            ok, reason = self.planner.validate(best.plan)
            assert ok, f'ASP model failed UP validation: {reason}'
        return best

    def _solve(self, budget):
        """One anytime solve under the current externals: the best
        scenario found within `budget` seconds and its cost vector
        (priority-ordered, smaller is better), or (None, None)."""
        best, cost = None, None
        deadline = time.monotonic() + budget if budget is not None else None
        with self.ctl.solve(yield_=True, async_=True) as handle:
            while True:
                handle.resume()
                wait = (None if deadline is None
                        else max(deadline - time.monotonic(), 0.0))
                if not handle.wait(wait):
                    handle.cancel()
                    break
                model = handle.model()
                if model is None:
                    break
                shown = model.symbols(shown=True)
                plan = self.planner._extract_plan(shown)
                cost = list(model.cost)
                best = Scenario(self.task, plan, shown,
                                horizon=self.horizon, cost=cost)
                # no objectives grounded -> a satisfaction problem:
                # the first sound story IS the answer
                if not model.cost or model.optimality_proven:
                    break
        return best, cost
