"""Generate the single most plausible outcome of a grounded cameo task.

One control, one solve: compile the task with ASPPlanner, dump the
observed records as raw count facts, load the encodings (one file per
rule group — each file's header explains it and src/encodings/readme.md
maps the set; the encodings derive the surprise weights themselves) —
and return the optimal model as a Scenario: the most plausible sound
story, at whatever length the probability favors.
"""

import os
import time
import clingo
import clingo.script

from aspplanner.asp_planner import ASPPlanner, CompilationKind

from gdelt_grounding import GdeltGrounder
from scenario import Scenario

# soundness.lp (@base, and the @q/@pddl spelling boundary the driver
# facts and shown report ride on) and plausibility.lp (@surprise)
# embed #script (python) blocks; the pip clingo wheel gates those
# behind this
clingo.script.enable_python()


class CAMEOScenarioGenerator:

    HERE = os.path.dirname(os.path.abspath(__file__))
    DOMAINFILE = os.path.join(HERE, 'cameo-v14', 'domain.pddl')  # the live model

    # the encoding: every .lp in src/encodings/, always loaded together
    # (each file's header explains it; src/encodings/readme.md maps the
    # whole set — load order does not matter to ASP)
    ENCODINGS_DIR = os.path.join(HERE, 'encodings')
    ENCODINGS = sorted(f for f in os.listdir(ENCODINGS_DIR)
                       if f.endswith('.lp'))

    # how each action reads in the news feed: (CAMEO top-level root,
    # how the feed scores it, whether the event is mutual — mutual
    # events carry no direction, so both orientations of the pair
    # count). Kinds: 'dyadic' scores on the acting pair, 'front' on
    # the mobilizing country alone (any front), 'pop-country' /
    # 'country-pop' on the country of a domestic (group, country) /
    # (country, group) event, 'solo' on the lone actor. Dumped as
    # observable/3 + mutualEvent/1 facts; plausibility.lp turns them
    # into the weight table. attack/strike/join-war all read as
    # root-19 war events; every sanction variant is root 17.
    OBSERVABLE = {
        'demand':            ('10', 'dyadic',      False),
        'divert':            ('10', 'dyadic',      False),
        'condemn':           ('11', 'dyadic',      False),
        'condemn-aggression': ('11', 'dyadic',     False),
        'threaten':          ('13', 'dyadic',      False),
        'impose-sanctions':  ('17', 'dyadic',      False),
        'sanction-dependent': ('17', 'dyadic',     False),
        'sanction-supplier': ('17', 'dyadic',      False),
        'mobilize':          ('15', 'front',       False),
        'back-ally':         ('15', 'dyadic',      False),
        'attack':            ('19', 'dyadic',      False),
        'strike':            ('19', 'dyadic',      False),
        'join-war':          ('19', 'dyadic',      False),
        'offensive':         ('19', 'dyadic',      False),
        'occupy':            ('19', 'dyadic',      False),
        'skirmish':          ('19', 'dyadic',      True),   # clashes read both ways
        'expel-diplomats':   ('16', 'dyadic',      False),
        'cut-aid':           ('16', 'dyadic',      False),
        'reject-mediation':  ('12', 'dyadic',      False),
        'arm-ally':          ('07', 'dyadic',      False),
        'consult':           ('04', 'dyadic',      True),
        'mediate':           ('04', 'dyadic',      True),
        'mediate-conflict':  ('04', 'dyadic',      True),
        'ceasefire':         ('08', 'dyadic',      True),
        'surrender':         ('08', 'dyadic',      True),
        'deescalate':        ('08', 'dyadic',      True),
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

    def __init__(self, countries: list, as_of: str, **args):
        """The product route: ground the live model (DOMAINFILE) from
        GDELT for these countries (ISO-3 codes or full names; as_of
        anchors the window) and compile the solver. Options in args:
        horizon (story length in beats — beats are weeks; default 5,
        practical ceiling ~13, one quarter), history_weeks (walk that
        many past windows for the realism base rates — root priors,
        quiet share, transition counts; default 26, 0 skips the walk
        and reproduces the bare record pricing) and include_utilities
        (learn the rational-actor weights from GDELT behavior and
        price self-harm; default False)."""
        self.gdelt_grounder = GdeltGrounder(countries, as_of=as_of)
        task = self.gdelt_grounder.ground(
            self.DOMAINFILE,
            include_utilities=args.get('include_utilities', False),
            history_weeks=args.get('history_weeks', 26))
        self._compile(task, args.get('horizon', 5))

    @classmethod
    def from_task(cls, task, horizon=5):
        """The API/test route: compile an already-grounded (or
        hand-built) task — records ride on the task object exactly as
        ground() attaches them."""
        self = cls.__new__(cls)
        self.gdelt_grounder = GdeltGrounder(
            [str(o.name) for o in task.objects(task.user_type('country'))])
        self._compile(task, horizon)
        return self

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

        self.ctl = clingo.Control(['--models=0'])
        self.ctl.add('base', [], self.planner.task_facts)
        self.ctl.add('base', [], driver_facts)
        self.ctl.add('base', [], base_terms)
        for name in self.ENCODINGS:
            self.ctl.load(os.path.join(self.ENCODINGS_DIR, name))

        parts  = [('base', []), ('check', [clingo.Number(self.horizon)])]
        parts += [('step', [clingo.Number(t)]) for t in range(1, self.horizon + 1)]
        self.ctl.ground(parts)
        self.ctl.assign_external(clingo.Function('query', [clingo.Number(self.horizon)]), True)

        # grounding.lp derives the dynamic opening state from
        # task.dyad_record inside the program; copy every true opening
        # atom back onto the UP task, so plan validation and narration
        # see the same world the solver starts from (a no-op re-set
        # for the atoms the task already had)
        for sa in self.ctl.symbolic_atoms.by_signature('initialState', 2):
            var, val = sa.symbol.arguments
            if str(val.arguments[1]) != 'true':
                continue
            name, *args = var.arguments[0].arguments
            self.task.set_initial_value(
                self.task.fluent(name.string.replace('_', '-'))(
                    *(self.task.object(a.arguments[0].string.replace('_', '-'))
                      for a in args)), True)

    def _facts(self):
        """The observed records, dumped raw — task-vocabulary values
        go out in their own spelling wrapped in @q (soundness.lp),
        which respells them to the encoding's underscores at
        grounding; the encodings derive the surprise weights
        themselves: the news-feed table (OBSERVABLE)
        as observable/3 + mutualEvent/1 and task.event_record as
        observed/4 for plausibility.lp; task.prior_record (the
        historical base rates) as dense rootPrior/4 + quietCount/2,
        the priors plausibility.lp blends the week's record toward;
        task.transition_record (week-over-week transition counts) as
        ladderCount/3 + tieCount/3 for outcome-pricing.lp;
        task.utility_record as defaultWeight/2 + countryWeight/3 for
        utility.lp; task.dyad_record (the raw dyad/protest
        aggregates) as dyadStat/7 + dyadStatLong/7 + protests/2 +
        actorEvents/2 + minDyadEvents/1, from which grounding.lp
        derives the dynamic opening state. Plus the option facts:
        task.report_changes asks for the net-relation-change report
        alone (constraint-free, e.g. for scoring an open-ended
        story); task.quiet_cost (an int, surprise units) overrides
        the derived quiet price; allowLulls goes out on long horizons
        (or task.allow_lulls) when quiet is priced; beatDays/1 states
        the beat stride."""
        task = self.task
        lines = [f'observable(@q("{base}"), "{root}", @q("{kind}")).'
                 for base, (root, kind, _) in sorted(self.OBSERVABLE.items())]
        lines += [f'mutualEvent(@q("{base}")).'
                  for base, (_, _, mutual) in sorted(self.OBSERVABLE.items())
                  if mutual]

        countries = [str(o.name) for o in task.objects(task.user_type('country'))]
        name_of = {self.gdelt_grounder.to_code(c): c for c in countries}
        lines += [f'observed(constant(@q("{name_of[a]}")), '
                  f'constant(@q("{name_of[b]}")), "{root}", {n}).'
                  for (a, b, root), n in sorted((getattr(task, 'event_record', None) or {}).items())
                  if a in name_of and b in name_of]

        dyad = getattr(task, 'dyad_record', None) or {}
        if dyad:
            lines.append(f'minDyadEvents({int(dyad["min_events"])}).')
        for pred, key in (('dyadStat', 'stats'), ('dyadStatLong', 'long')):
            lines += [f'{pred}(constant(@q("{name_of[a]}")), '
                      f'constant(@q("{name_of[b]}")), {n}, {g}, {q3}, {q4}, {c04}).'
                      for (a, b), (n, g, q3, q4, c04) in sorted((dyad.get(key) or {}).items())
                      if a in name_of and b in name_of]
        lines += [f'protests(constant(@q("{name_of[c]}")), {n}).'
                  for c, n in sorted((dyad.get('protests') or {}).items())
                  if c in name_of]
        lines += [f'actorEvents(constant(@q("{name_of[c]}")), {n}).'
                  for c, n in sorted((dyad.get('volume') or {}).items())
                  if c in name_of]

        transitions = getattr(task, 'transition_record', None) or {}
        lines += [f'ladderCount(@q("{frm}"), @q("{to}"), {n}).'
                  for frm, row in sorted(transitions.get('ladder', {}).items())
                  for to, n in sorted(row.items())]
        lines += [f'tieCount("{rel}", "{outcome}", {n}).'
                  for rel, row in sorted(transitions.get('ties', {}).items())
                  for outcome, n in sorted(row.items())]

        # the historical base rates (task.prior_record), emitted DENSE:
        # one row per scored root and ladder level (plus the domestic
        # pool "any"), K=0 rows included, M the level's all-root
        # volume — plausibility.lp's blend needs the full conditional
        # (a missing row would leave a beat unpriced, which its guard
        # turns into UNSAT rather than a free beat)
        prior = getattr(task, 'prior_record', None) or {}
        if prior:
            k_of, m_of = prior.get('roots', {}), prior.get('levels', {})
            lines += [f'rootPrior("{root}", @q("{level}"), '
                      f'{k_of.get((root, level), 0)}, {m_of.get(level, 0)}).'
                      for root in sorted({r for r, _, _ in self.OBSERVABLE.values()})
                      for level in ('neutral', 'tense', 'hostile',
                                    'in-conflict', 'any')]
            q, w = prior.get('quiet', (0, 0))
            if w:
                lines.append(f'quietCount({int(q)}, {int(w)}).')

        for c, weights in sorted((getattr(task, 'utility_record', None) or {}).items()):
            lines += [f'defaultWeight("{f}", {int(w)}).' if c == 'default' else
                      f'countryWeight(constant(@q("{c}")), "{f}", {int(w)}).'
                      for f, w in sorted(weights.items())]

        if getattr(task, 'report_changes', False):
            lines.append('reportChanges.')
        if getattr(task, 'quiet_cost', None) is not None:
            lines.append(f'quietCost({int(task.quiet_cost)}).')

        # long windows pace differently: quiet beats mid-story become
        # legal (and priced — pacing.lp/plausibility.lp; the encoding
        # rejects unpriced lulls loudly). task.allow_lulls forces the
        # relaxation on for short-horizon experiments
        quiet_priced = (bool(prior.get('quiet', (0, 0))[1]) if prior else False
                        ) or getattr(task, 'quiet_cost', None) is not None
        if quiet_priced and (getattr(task, 'allow_lulls', False)
                             or self.horizon > 6):
            lines.append('allowLulls.')

        # the beat stride, for self-describing dumps and reports
        lines.append(f'beatDays({int(self.gdelt_grounder.days)}).')

        # raw fact strings riding on the task verbatim — how tests
        # (which strip defaults.lp) set standing-question facts like
        # electFocal or breadthBonus per run
        lines += [str(f) for f in (getattr(task, 'extra_facts', None) or [])]
        return '\n'.join(lines)

    def outcome(self, budget=None, validate=True):
        """The most plausible sound story of the window — the optimal
        model under the surprise objective, carrying the model's cost
        as Scenario.surprise (total -100*log10 probability: the solver
        computes the likelihood, nothing recomputes it in Python).
        With task.transition_record the top cost level is the weekly
        OUTCOME's surprise — Scenario.surprise (and probability)
        decode it. Anytime when budgeted: the best story found within
        `budget` seconds stands in for the optimum. None if the task
        admits no sound story."""
        # with breadth on (maximizeLadderShifts — the standing default,
        # but subclasses may strip defaults.lp) the top cost level is
        # the breadth maximum, dropped below so surprise stays the
        # surprise; the ground program is the source of truth
        atom = self.ctl.symbolic_atoms[clingo.Function('maximizeLadderShifts')]
        spread = atom is not None and atom.is_fact
        best = None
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
                costs = model.cost[1:] if spread else model.cost
                best = Scenario(
                    self.task, plan,
                    surprise=costs[0] if costs else 0,
                    changes=sorted(
                        (tuple(a.string for a in s.arguments)
                         for s in shown if s.name == 'change'),
                        key=lambda c: (c[0] != 'shift', c)),
                    focal=next((s.arguments[0].string for s in shown
                                if s.match('focalCountry', 1)), None),
                    utilities=sorted(
                        ((s.arguments[0].string, s.arguments[1].number)
                         for s in shown if s.match('utilityShift', 2)),
                        key=lambda u: (-u[1], u[0])),
                    beats=sorted(s.arguments[1].number for s in shown
                                 if s.match('occurs', 2)),
                    horizon=self.horizon)
                if model.optimality_proven:
                    break
        if best is not None and validate:
            ok, reason = self.planner.validate(best.plan)
            assert ok, f'ASP model failed UP validation: {reason}'
        return best
