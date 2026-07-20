"""Generate a realistic scenario of a grounded cameo task.

One control, one solve: compile the task with ASPPlanner, dump the
observed records as raw count facts, load the encodings (one file per
rule group — each file's header explains it and src/encodings/readme.md
maps the set; the encodings derive the realism envelope themselves) —
and return the optimal model as a Scenario: a sound story every beat
of which the news record admits, the widest one the standing breadth
objective can find. The engine deliberately attaches no probability
to what it tells: realism is a gate, not a score.
"""

import os
import time
import clingo
import clingo.script

from aspplanner.asp_planner import ASPPlanner, CompilationKind

from gdelt_grounding import GdeltGrounder
from scenario import Scenario

# soundness.lp (@base, and the @q/@pddl spelling boundary the driver
# facts and shown report ride on) and realism.lp (@surprise/@blend)
# embed #script (python) blocks; the pip clingo wheel gates those
# behind this
clingo.script.enable_python()


class CAMEOScenarioGenerator:

    HERE = os.path.dirname(os.path.abspath(__file__))
    DOMAINFILE = os.path.join(HERE, 'cameo-v16', 'domain.pddl')  # the live model

    # the encoding: every .lp in src/encodings/, always loaded together
    # (each file's header explains it; src/encodings/readme.md maps the
    # whole set — load order does not matter to ASP)
    ENCODINGS_DIR = os.path.join(HERE, 'encodings-v4')
    ENCODINGS = sorted(filter(lambda f: f.endswith('.lp'), os.listdir(ENCODINGS_DIR)))

    # how each action reads in the news feed: (CAMEO top-level root,
    # how the feed scores it, whether the event is mutual — mutual
    # events carry no direction, so both orientations of the pair
    # count). Kinds: 'dyadic' scores on the acting pair, 'front' on
    # the mobilizing country alone (any front), 'pop-country' /
    # 'country-pop' on the country of a domestic (group, country) /
    # (country, group) event, 'solo' on the lone actor. Dumped as
    # observable/3 + mutualEvent/1 facts; realism.lp turns them
    # into the weight table. attack/strike/join-war/liberate all read
    # as root-19 war events; every sanction variant — the occupier's
    # squeeze included — is root 17.
    OBSERVABLE = {
        'demand':            ('10', 'dyadic',      False),
        'press-demands':     ('10', 'dyadic',      False),
        'divert':            ('10', 'dyadic',      False),
        'condemn':           ('11', 'dyadic',      False),
        'condemn-aggression': ('11', 'dyadic',     False),
        'threaten':          ('13f', 'dyadic',     False),  # threats of
                                                  # FORCE only (138x/139)
                                                  # — diplomatic warnings
                                                  # stay root 13 and no
                                                  # longer license story
                                                  # threats
        'impose-sanctions':  ('17', 'dyadic',      False),
        'counter-sanctions': ('17', 'dyadic',      False),
        'sanction-dependent': ('17', 'dyadic',     False),
        'sanction-supplier': ('17', 'dyadic',      False),
        'mobilize':          ('15', 'front',       False),
        'back-ally':         ('15', 'dyadic',      False),
        'attack':            ('19', 'dyadic',      False),
        'strike':            ('19', 'dyadic',      False),
        'join-war':          ('19', 'dyadic',      False),
        'offensive':         ('19', 'dyadic',      False),
        'occupy':            ('19', 'dyadic',      False),
        'liberate':          ('19', 'dyadic',      False),
        'exploit-occupation': ('17', 'dyadic',     False),
        'skirmish':          ('19', 'dyadic',      True),   # clashes read both ways
        'expel-diplomats':   ('16', 'dyadic',      False),
        'cut-aid':           ('16', 'dyadic',      False),
        'reject-mediation':  ('12', 'dyadic',      False),
        'arm-ally':          ('07', 'dyadic',      False),
        'summit':            ('03', 'dyadic',      True),
        'consult':           ('04', 'dyadic',      True),
        'mediate':           ('04', 'dyadic',      True),
        'mediate-conflict':  ('04', 'dyadic',      True),
        'ceasefire':         ('08', 'dyadic',      True),
        'surrender':         ('08', 'dyadic',      True),
        'deescalate':        ('08', 'dyadic',      True),
        'deescalate-relief': ('08', 'dyadic',      False),
        'concede-demand':    ('08', 'dyadic',      False),
        'negotiate':         ('05', 'dyadic',      True),
        'provide-aid':       ('07', 'dyadic',      False),
        'sustain-ally':      ('07', 'dyadic',      False),
        'forge-ties':        ('06', 'dyadic',      True),
        'form-alliance':     ('05', 'dyadic',      True),
        'defect-to':         ('16', 'dyadic',      False),
        'renounce-alliance': ('16', 'dyadic',      False),
        'protest':           ('14', 'pop-country', False),
        'rise-up':           ('14', 'pop-country', False),
        'yield-to-pressure': ('08', 'dyadic',      True),
        'crackdown':         ('17', 'country-pop', False),
        'crush-uprising':    ('17', 'country-pop', False),
        'backslide':         ('17', 'country-pop', False),
        'concede':           ('08', 'country-pop', False),
        'ease-repression':   ('08', 'country-pop', False),
        'government-falls':  ('14', 'country-pop', False),
        'demobilize':        ('08', 'front',       False),
        'recover':           ('06', 'solo',        False),
        'lift-sanctions':    ('08', 'dyadic',      False),
        'reward-reform':     ('08', 'dyadic',      False),
        'withdraw':          ('08', 'dyadic',      False),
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
        many past windows for the realism base rates — the per-level
        root priors that condition the admissibility floor; default
        26, 0 skips the walk and gates against the bare weekly
        record), include_utilities (learn the rational-actor
        weights from GDELT behavior and penalize self-harm; default
        False), focal (the protagonist, ISO-3 code or full name:
        dumped as the focalCountry/1 fact focal.lp reads — the story
        maximizes how many counterparts the focal's standing moves
        with, and the report names whose week it was; None asks no
        focal question) and antagonist (the opposing force — one
        name or a list of them, same spelling: each needs the focal,
        each must clash with it at least once, and the focal-
        antagonist dyads carry as much of the telling as the
        families admit — antagonist.lp). assume (default False)
        licenses ONE stated premise the record cannot show
        (assume.lp): outcome() then solves twice — premise-free
        control, then premised — and the premised story stands only
        if it strictly beats the control above the ordinariness
        tier."""
        self.assume = bool(args.get('assume', False))
        self.focal = args.get('focal')
        antagonist = args.get('antagonist')
        self.antagonists = ([antagonist] if isinstance(antagonist, str)
                            else list(antagonist or []))
        self.gdelt_grounder = GdeltGrounder(countries, as_of=as_of)
        task = self.gdelt_grounder.ground(
            self.DOMAINFILE,
            include_utilities=args.get('include_utilities', False),
            history_weeks=args.get('history_weeks', 26))
        self._compile(task, args.get('horizon', 5))

    def _compile(self, task, horizon):
        """The shared tail of both constructors: compile the task with
        ASPPlanner and build the clingo control. Keeps the exact
        program handed to clingo as self.lp_program — directly
        runnable standalone (see the dump header)."""
        self.task = task
        self.horizon = horizon

        compilationlist  = []
        compilationlist += [["up_quantifiers_remover", CompilationKind.QUANTIFIERS_REMOVING]]
        compilationlist += [["up_disjunctive_conditions_remover", CompilationKind.DISJUNCTIVE_CONDITIONS_REMOVING]]

        self.planner = ASPPlanner(self.task, 'seq', compilationlist)

        # the encoding's pacing section replaces the base encoding's
        # exactly-one-action rule (`1 {occurs(A, t) : action(A)} 1.`)
        # with an at-most-one choice plus stop mechanics
        terms = [t for t in self.planner.encoding_terms()
                 if not ('{' in (getattr(t, 'head', None) or '')
                         and 'occurs' in t.head)]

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
            '%% the #script main in the soundness section grounds base, '
            'step(1..horizon),',
            '%% check(horizon), raises the query(horizon) external and '
            'solves — the same',
            '%% multi-shot protocol the driver runs. Without a clingo '
            'binary, the pip',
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
        # inside the same budget
        self.ctl = clingo.Control(['--models=0', '-t', '4'])
        self.ctl.add('base', [], self.planner.task_facts)
        self.ctl.add('base', [], driver_facts)
        self.ctl.add('base', [], base_terms)
        for name in self.ENCODINGS:
            self.ctl.load(os.path.join(self.ENCODINGS_DIR, name))

        parts  = [('base', []), ('check', [clingo.Number(self.horizon)])]
        parts += [('step', [clingo.Number(t)]) for t in range(1, self.horizon + 1)]
        self.ctl.ground(parts)
        self.ctl.assign_external(clingo.Function('query', [clingo.Number(self.horizon)]), True)
        # the assumption license (assume.lp) stays dark unless the
        # two-shot protocol in outcome() lights it
        self.ctl.assign_external(clingo.Function('assumeMode'), False)

    def _facts(self):
        """The observed records, dumped raw — task-vocabulary values
        go out in their own spelling wrapped in @q (soundness.lp),
        which respells them to the encoding's underscores at
        grounding; the encodings derive the realism envelope
        themselves: the news-feed table (OBSERVABLE)
        as observable/3 + mutualEvent/1 and task.event_record as
        observed/4 for realism.lp; task.prior_record (the historical
        base rates) as dense rootPrior/4, the priors realism.lp
        blends the week's record toward — the conditional
        admissibility floor — plus dense pairPrior/4 + pairVolume/3,
        each directed pair's own class record for the pair-history
        gate; task.utility_record as defaultWeight/2 +
        countryWeight/3 for utility.lp. (The opening state itself
        needs no facts anymore: the grounder infers it and writes it
        into the task init before compilation.) Plus the option
        facts: task.report_changes asks for the net-relation-change
        report alone (constraint-free, e.g. for scoring an
        open-ended story); allowLulls goes out on long horizons (or
        task.allow_lulls); beatDays/1 states the beat stride."""
        task = self.task
        lines = [f'observable(@q("{base}"), "{root}", @q("{kind}")).'
                 for base, (root, kind, _) in sorted(self.OBSERVABLE.items())]
        lines += [f'mutualEvent(@q("{base}")).'
                  for base, (_, _, mutual) in sorted(self.OBSERVABLE.items())
                  if mutual]

        # the ladder-level and severity tables, as facts (the
        # encoding's ladder machinery and frequency family read them
        # like observable/3)
        lines += [f'lvlf(@q("{n}"), {l}).'
                  for n, l in sorted(self.LADDER_LEVEL.items())]
        lines += [f'sev(@q("{n}"), {d}).'
                  for n, d in sorted(self.SEVERITY.items())]

        countries = [str(o.name) for o in task.objects(task.user_type('country'))]
        name_of = {self.gdelt_grounder.to_code(c): c for c in countries}

        # the focal and antagonist questions (the driver's `focal` /
        # `antagonist` args, code or full name): one fact each, and
        # focal.lp / antagonist.lp ask them — a role outside the cast,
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

        lines += [f'observed(constant(@q("{name_of[a]}")), '
                  f'constant(@q("{name_of[b]}")), "{root}", {n}).'
                  for (a, b, root), n in sorted((getattr(task, 'event_record', None) or {}).items())
                  if a in name_of and b in name_of]

        # the historical base rates (task.prior_record), emitted DENSE:
        # one row per scored root and ladder level (plus the domestic
        # pool "any"), K=0 rows included, M the level's all-root
        # volume — realism.lp's blend needs the full conditional
        # (a missing row would leave a beat ungated, which its guard
        # turns into UNSAT rather than a free beat)
        prior = getattr(task, 'prior_record', None) or {}
        roots = sorted({r for r, _, _ in self.OBSERVABLE.values()})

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
        ladder_rows = (getattr(task, 'transition_record', None)
                       or {}).get('ladder') or {}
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
        if prior:
            k_of, m_of = prior.get('roots', {}), prior.get('levels', {})
            lines += [f'rootPrior("{root}", @q("{level}"), '
                      f'{k_of.get((root, level), 0)}, {m_of.get(level, 0)}).'
                      for root in roots
                      for level in ('neutral', 'tense', 'hostile',
                                    'in-conflict', 'any')]
            # the pair's own class record, emitted DENSE over the
            # world's ordered pairs ((c, c) = the domestic pool):
            # the pair-history gate reads ABSENCE, so the zero rows
            # are the signal, not padding
            pair_k = prior.get('pair_roots', {})
            pair_m = prior.get('pair_volume', {})
            if pair_k or pair_m:
                codes = sorted(name_of)
                lines += [f'pairPrior(constant(@q("{name_of[a]}")), '
                          f'constant(@q("{name_of[b]}")), "{root}", '
                          f'{pair_k.get((a, b, root), 0)}).'
                          for a in codes for b in codes for root in roots]
                lines += [f'pairVolume(constant(@q("{name_of[a]}")), '
                          f'constant(@q("{name_of[b]}")), '
                          f'{pair_m.get((a, b), 0)}).'
                          for a in codes for b in codes]

        # the motive table: directed end-state stakes utility.lp prices
        # at the window's close — the variable term is emitted whole,
        # so any fluent arity joins the compiled vocabulary directly
        for c, fluent, args, w in (getattr(task, 'motive_record', None) or []):
            var = ', '.join(f'constant(@q("{a}"))' for a in args)
            lines.append(f'motive(constant(@q("{c}")), '
                         f'variable((@q("{fluent}"), {var})), {int(w)}).')

        for c, weights in sorted((getattr(task, 'utility_record', None) or {}).items()):
            lines += [f'defaultWeight("{f}", {int(w)}).' if c == 'default' else
                      f'countryWeight(constant(@q("{c}")), "{f}", {int(w)}).'
                      for f, w in sorted(weights.items())]

        if getattr(task, 'report_changes', False):
            lines.append('reportChanges.')

        # long windows pace differently: a quiet beat mid-story is a
        # legal pause instead of the story's end (pacing.lp).
        # task.allow_lulls forces the relaxation on for short-horizon
        # experiments
        if getattr(task, 'allow_lulls', False) or self.horizon > 6:
            lines.append('allowLulls.')

        # the beat stride, for self-describing dumps and reports
        lines.append(f'beatDays({int(self.gdelt_grounder.days)}).')

        # raw fact strings riding on the task verbatim — how tests
        # (which strip defaults.lp) set standing-question facts like
        # electFocal or maximizeLadderShifts per run
        lines += [str(f) for f in (getattr(task, 'extra_facts', None) or [])]
        return '\n'.join(lines)

    def outcome(self, budget=None, validate=True):
        """A realistic sound story of the window — under the standing
        breadth objective (defaults.lp) the widest one, and with no
        objective set the first sound story stands: admissibility is
        the whole verdict and one admissible story is as good as
        another. Anytime when budgeted: the best story found within
        `budget` seconds stands in for the optimum. None if the task
        admits no sound story.

        With assume=True this is two-shot abduction (assume.lp): the
        premise-free control solves first on half the budget, then the
        license lights and the premised search takes the rest. The
        premised story is admitted only if the control failed outright
        or it strictly beats the control's cost above the ordinariness
        tier — a premise may buy story (breadth, spine, stakes),
        never polish."""
        if not self.assume:
            best, _ = self._solve(budget)
        else:
            start = time.monotonic()
            control, ccost = self._solve(
                None if budget is None else budget / 2)
            self.ctl.assign_external(clingo.Function('assumeMode'), True)
            left = (None if budget is None
                    else max(budget - (time.monotonic() - start), 0.0))
            premised, pcost = self._solve(left)
            best = control
            # the story tiers only: the last two cost entries are the
            # ordinariness tiebreak (@0) and premise parsimony (@-1)
            if premised is not None and (
                    control is None or pcost[:-2] < ccost[:-2]):
                best = premised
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
                plan = self.planner._extract_plan(
                    {s for s in shown if s.match('occurs', 2)})
                best = Scenario(self.task, plan, shown,
                                horizon=self.horizon)
                cost = list(model.cost)
                # no objectives grounded -> a satisfaction problem:
                # the first sound story IS the answer
                if not model.cost or model.optimality_proven:
                    break
        return best, cost
