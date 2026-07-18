"""Generate the single most plausible outcome of a grounded cameo task.

One control, one solve: compile the task with ASPPlanner, add the
observed-record surprise weights, load the encodings (one file per
rule group — pacing, soundness, plausibility, the report, the focal
question, outcome pricing, story shapes; each file's header explains
it and src/encodings/readme.md maps the set) — and return the
optimal model as a Scenario: the most plausible sound story, at
whatever length the probability favors.
"""

import os
import time
import math
import clingo
import clingo.script

from collections import defaultdict
from aspplanner.asp_planner import ASPPlanner, CompilationKind

from gdelt_grounding import GdeltGrounder
from scenario import Scenario

# soundness.lp derives the actionBase/2 name bridge with an embedded
# #script (python) block; the pip clingo wheel gates those behind this
clingo.script.enable_python()


class CAMEOScenarioGenerator:

    ENCODINGS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 'encodings')

    # the encoding, one file per rule group, always loaded together
    # (each file's header explains it; src/encodings/readme.md maps
    # the whole set — order is readability only, ASP does not care).
    # defaults.lp holds the standing configuration facts — elected
    # focal, breadth objective, all four shapes; tests drop it here
    # (conftest.py) to exercise each feature in isolation
    ENCODINGS = ('defaults.lp', 'pacing.lp', 'soundness.lp',
                 'plausibility.lp', 'report.lp', 'focal.lp',
                 'outcome-pricing.lp', 'shapes.lp', 'utility.lp')

    # how each action reads in the news feed: (CAMEO top-level root, the
    # parameter positions visible in the feed, whether the event is
    # mutual — mutual events carry no direction, so both orientations of
    # the pair count). attack/strike/join-war all read as root-19 war
    # events; every sanction variant is root 17.
    OBSERVABLE = {
        'demand':            ('10', [0, 1],    False),
        'divert':            ('10', [0, 1],    False),
        'condemn':           ('11', [0, 1],    False),
        'condemn-aggression': ('11', [0, 1],   False),
        'threaten':          ('13', [0, 1],    False),
        'impose-sanctions':  ('17', [0, 1],    False),
        'sanction-dependent': ('17', [0, 1],   False),
        'sanction-supplier': ('17', [0, 1],    False),
        'mobilize':          ('15', [0],       False),
        'back-ally':         ('15', [0, 1],    False),
        'attack':            ('19', [0, 1],    False),
        'strike':            ('19', [0, 1],    False),
        'join-war':          ('19', [0, 1],    False),
        'offensive':         ('19', [0, 1],    False),
        'occupy':            ('19', [0, 1],    False),
        'skirmish':          ('19', [0, 1],    True),   # clashes read both ways
        'expel-diplomats':   ('16', [0, 1],    False),
        'cut-aid':           ('16', [0, 1],    False),
        'reject-mediation':  ('12', [0, 1],    False),
        'arm-ally':          ('07', [0, 1],    False),
        'consult':           ('04', [0, 1],    True),
        'mediate':           ('04', [0, 1, 2], True),
        'mediate-conflict':  ('04', [0, 1, 2], True),
        'ceasefire':         ('08', [0, 1],    True),
        'surrender':         ('08', [0, 1],    True),
        'deescalate':        ('08', [0, 1],    True),
        'negotiate':         ('05', [0, 1],    True),
        'provide-aid':       ('07', [0, 1],    False),
        'sustain-ally':      ('07', [0, 1],    False),
        'forge-ties':        ('06', [0, 1],    True),
        'form-alliance':     ('05', [0, 1],    True),
        'defect-to':         ('16', [0, 1],    False),
        'renounce-alliance': ('16', [0, 1],    False),
        'protest':           ('14', [1],       False),   # domestic: country only
        'rise-up':           ('14', [1],       False),
        'yield-to-pressure': ('08', [0, 1],    True),
        'crackdown':         ('17', [0],       False),
        'crush-uprising':    ('17', [0],       False),
        'backslide':         ('17', [0],       False),
        'concede':           ('08', [0],       False),
        'ease-repression':   ('08', [0],       False),
        'government-falls':  ('14', [0],       False),
        'demobilize':        ('08', [0],       False),
        'recover':           ('06', [0],       False),
        'lift-sanctions':    ('08', [0, 1],    False),
        'reward-reform':     ('08', [0, 1],    False),
        'withdraw':          ('08', [0, 1],    False),
    }

    # the surprise floor: a beat whose -100*log10 smoothed observed
    # share exceeds this is out — prunes only event classes never
    # observed on very heavily observed pairs (share < 1/1000)
    SURPRISE_MAX = 300

    HERE = os.path.dirname(os.path.abspath(__file__))
    DOMAINFILE = os.path.join(HERE, 'cameo-v14', 'domain.pddl')  # the live model

    def __init__(self, countries: list, as_of: str, **args):
        """The product route: ground the live model (DOMAINFILE) from
        GDELT for these countries (ISO-3 codes or full names; as_of
        anchors the window) and compile the solver. Options in args:
        horizon (story length in beats, default 5) and utilities
        (forwarded to GdeltGrounder.ground, default 'off'). For a
        pre-grounded task use from_task, below."""
        self.gdelt_grounder = GdeltGrounder(countries, as_of=as_of)
        task = self.gdelt_grounder.ground(self.DOMAINFILE,
                                          utilities=args.get('utilities', 'off'))
        self._compile(task, args.get('horizon', 5))

    @classmethod
    def from_task(cls, task, horizon=5, gdelt_grounder=GdeltGrounder):
        """A generator over a pre-grounded cameo task — no GDELT round
        trip: the tests' and the backtest's route. task.event_record
        (set by GdeltGrounder.ground) becomes the surprise weights the
        objective minimizes and the floor prunes by. gdelt_grounder:
        the grounder whose country-code mapping keys the record
        (to_code is a classmethod, so the class itself is the default
        — pass the instance when subclassing changed it)."""
        self = cls.__new__(cls)
        self.gdelt_grounder = gdelt_grounder
        self._compile(task, horizon)
        return self

    def _compile(self, task, horizon):
        """The shared tail of both constructors: compile the task with
        ASPPlanner and build the clingo control."""
        self.task = task
        self.horizon = horizon

        compilationlist  = []
        compilationlist += [["up_quantifiers_remover", CompilationKind.QUANTIFIERS_REMOVING]]
        compilationlist += [["up_disjunctive_conditions_remover", CompilationKind.DISJUNCTIVE_CONDITIONS_REMOVING]]

        self.planner = ASPPlanner(self.task, 'seq', compilationlist)

        # the encoding's pacing section replaces the base encoding's
        # exactly-one-action rule with an at-most-one choice plus stop
        # mechanics
        terms = [t for t in self.planner.encoding_terms()
                 if not self._is_exactly_one_occurs(t)]

        driver_facts = self._facts()
        base_terms = '\n'.join(map(str, terms))
        encoding_sections = []
        for name in self.ENCODINGS:
            with open(os.path.join(self.ENCODINGS_DIR, name)) as f:
                encoding_sections += ['', f'%% ------- {name} -------',
                                      f.read()]

        # the exact program handed to clingo, kept for lp_program()
        self._lp_program = '\n'.join((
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
            '%% ------- driver facts (record weights, option facts) -------',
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

    @staticmethod
    def _is_exactly_one_occurs(term):
        """The base encoding's `1 {occurs(A, t) : action(A)} 1.` choice."""
        head = getattr(term, 'head', None)
        return head is not None and '{' in head and 'occurs' in head

    def lp_program(self):
        """The complete logic program this generator solves, verbatim
        and in the order clingo received it: the compiled task facts,
        the driver facts (the observed-record weights and every option
        fact — focal, shapes, quiet cost, transitions, ...), the base
        encoding with its exactly-one-action rule filtered out, and
        every encoding file with a banner per file. A snapshot from
        construction time, so it is exactly what was solved — and
        directly runnable: a #const horizon line plus soundness.lp's
        #script main let `clingo <dump>` reproduce the multi-shot
        solve standalone."""
        return self._lp_program

    def dump_lp_program(self, destination):
        """Write the complete logic program (see lp_program) to a file
        path or file-like object (mirrors ASPPlanner.dump_lp_program)."""
        if hasattr(destination, 'write'):
            destination.write(self._lp_program)
        else:
            with open(destination, 'w') as f:
                f.write(self._lp_program)

    def _facts(self):
        """The observed record as eventCost/4 facts plus the floor, and
        the per-task option facts. The standing configuration (elected
        focal, breadth, all shapes) is encoding-level — defaults.lp —
        so these attributes are the API's overrides and the tests'
        isolation hooks: task.focal (a PDDL object name) emits the
        focalCountry/1 fact — under electFocal it satisfies the
        election's exactly-one choice, so naming beats electing.
        task.elect_focal / task.maximize_shifts / task.shapes emit
        electFocal, maximizeLadderShifts and shape/1 for a bare
        (defaults-stripped) generator. task.report_changes asks for
        the net-relation-change report alone (constraint-free, e.g.
        for backtesting an open-ended story); a focal always carries
        it. task.quiet_cost (an int, surprise units) prices each quiet
        beat, so stopping early is no longer free. task.transition_record
        (GdeltGrounder.transitions counts) becomes transitionCost/
        tieChangeCost facts — the encoding's outcome pricing."""
        costs = self._event_cost_facts(self.task)
        lines = [f'{costs}\nsurpriseMax({self.SURPRISE_MAX}).'] if costs else []
        transitions = self._transition_cost_facts(self.task)
        if transitions:
            lines.append(transitions)
        focal = getattr(self.task, 'focal', None)
        elected = not focal and getattr(self.task, 'elect_focal', False)
        if focal:
            lines.append(f'focalCountry(constant("{focal.replace("-", "_")}")).')
        elif elected:
            lines.append('electFocal.')
        if (focal or elected) and getattr(self.task, 'maximize_shifts', False):
            lines.append('maximizeLadderShifts.')
        if getattr(self.task, 'report_changes', False):
            lines.append('reportChanges.')
        quiet = getattr(self.task, 'quiet_cost', None)
        if quiet is not None:
            lines.append(f'quietCost({int(quiet)}).')
        for shape in getattr(self.task, 'shapes', None) or ():
            lines.append(f'shape("{shape}").')
        utilities = self._utility_facts(self.task)
        if utilities:
            lines.append(utilities)
        return '\n'.join(lines)

    def _utility_facts(self, task):
        """task.utility_record ({'default': {feature: weight}, plus
        per-country overrides keyed by PDDL name}, set from main.py's
        --utilities JSON) compiled into utilityWeight/3 facts — the
        encoding's rational-actor pricing — plus the utilityScale/1
        exchange rate (task.utility_scale, surprise units per utility
        point, default 1). The facts alone switch utility.lp on; a
        feature name the encoding does not know admits no story."""
        record = getattr(task, 'utility_record', None)
        if not record:
            return ''
        default = record.get('default', {})
        countries = [str(o.name) for o in task.objects(task.user_type('country'))]
        lines = []
        for c in sorted(countries):
            weights = {**default, **record.get(c, {})}
            for feature, weight in sorted(weights.items()):
                lines.append(f'utilityWeight(constant("{c.replace("-", "_")}"), '
                             f'"{feature}", {int(weight)}).')
        lines.append(f'utilityScale({int(getattr(task, "utility_scale", 1))}).')
        return '\n'.join(lines)

    def _event_cost_facts(self, task, smoothing=20, scale=100):
        """The observed event record (task.event_record, set by
        GdeltGrounder.ground) compiled into eventCost/4 facts for
        plausibility.lp: the integer surprise -scale*log10(smoothed share)
        of each event class on each acting pair. The solver sums these
        per beat, so the optimal model's cost IS the story's
        log-likelihood (probability = 10^(-cost/scale)). Keys mirror
        how the encoding binds them: the lifted action name and the
        event's first two parameters (its only one, twice, for solo
        events)."""
        record = getattr(task, 'event_record', None)
        if not record:
            return ''
        totals = defaultdict(int)
        for (a, b, _), n in record.items():
            totals[(a, b)] += n

        def w(a, b, root, mutual):
            ca, cb = self.gdelt_grounder.to_code(a), self.gdelt_grounder.to_code(b)
            n = record.get((ca, cb, root), 0)
            total = totals.get((ca, cb), 0)
            if mutual and ca != cb:
                n += record.get((cb, ca, root), 0)
                total += totals.get((cb, ca), 0)
            return round(-scale * math.log10((n + 1) / (total + smoothing)))

        countries = [str(o.name) for o in task.objects(task.user_type('country'))]
        pop_of = {str(e.args[1]): str(e.args[0])
                  for e, v in task.explicit_initial_values.items()
                  if e.fluent().name == 'population-of' and v.is_true()}

        def fact(base, p0, p1, weight):
            return (f'eventCost("{base.replace("-", "_")}", '
                    f'constant("{p0.replace("-", "_")}"), '
                    f'constant("{p1.replace("-", "_")}"), {weight}).')

        lines = []
        for base, (root, idxs, mutual) in self.OBSERVABLE.items():
            if idxs[:2] == [0, 1]:           # dyadic: scored on the acting pair
                lines += [fact(base, a, b, w(a, b, root, mutual))
                          for a in countries for b in countries if a != b]
            elif base in ('mobilize', 'demobilize'):
                # scored domestic, any front — the (a, a) key also
                # covers the unary demobilize of older domains
                lines += [fact(base, a, t, w(a, a, root, False))
                          for a in countries for t in countries]
            elif base in ('protest', 'rise-up'):     # (group, country)
                lines += [fact(base, pop_of[g], g, w(g, g, root, False))
                          for g in countries if g in pop_of]
            elif base in ('crackdown', 'crush-uprising', 'concede',
                          'ease-repression', 'government-falls', 'backslide'):
                lines += [fact(base, g, pop_of[g], w(g, g, root, False))
                          for g in countries if g in pop_of]   # (country, group)
            else:                            # recover: solo actor
                lines += [fact(base, c, c, w(c, c, root, False))
                          for c in countries]
        return '\n'.join(lines)

    LADDER_LEVELS = ('neutral', 'tense', 'hostile', 'in-conflict')

    def _transition_cost_facts(self, task, scale=100):
        """task.transition_record (week-over-week dyad-state transition
        counts pooled by GdeltGrounder.transitions) compiled into
        transitionCost/3 and tieChangeCost/3 facts: the integer
        surprise -scale*log10 of each smoothed transition probability.
        Ladder rows smooth over the four target levels; tie states
        (present -> kept|lost, absent -> gained|none) over their two.
        The facts alone switch the encoding's outcome pricing on."""
        record = getattr(task, 'transition_record', None)
        if not record:
            return ''

        def q(name):
            return name.replace('-', '_')

        lines = []
        for frm in self.LADDER_LEVELS:
            row = record['ladder'].get(frm, {})
            total = sum(row.values())
            for to in self.LADDER_LEVELS:
                p = (row.get(to, 0) + 1) / (total + len(self.LADDER_LEVELS))
                lines.append(f'transitionCost("{q(frm)}", "{q(to)}", '
                             f'{round(-scale * math.log10(p))}).')
        for rel, row in sorted(record['ties'].items()):
            for outcomes in (('kept', 'lost'), ('gained', 'none')):
                total = sum(row.get(c, 0) for c in outcomes)
                for c in outcomes:
                    p = (row.get(c, 0) + 1) / (total + 2)
                    lines.append(f'tieChangeCost("{rel}", "{c}", '
                                 f'{round(-scale * math.log10(p))}).')
        return '\n'.join(lines)

    def _has_fact(self, name):
        """Is the 0-ary atom a fact of the ground program? The program
        is the source of truth for what a solve enables — the fact may
        come from defaults.lp or from a task attribute alike."""
        atom = self.ctl.symbolic_atoms[clingo.Function(name)]
        return atom is not None and atom.is_fact

    @staticmethod
    def _pddl(term):
        """constant("united_states") or "in_conflict" back to the task
        vocabulary: united-states, in-conflict."""
        s = (term.string if term.type == clingo.SymbolType.String
             else term.arguments[0].string)
        return s.replace('_', '-')

    def _extract_changes(self, symbols):
        """The focal-shift section's report atoms as Scenario-ready tuples —
        ('shift', a, b, from, to) for ladder moves, ('gained'|'lost',
        relation, a, b) for ties — empty unless a focal country or
        task.report_changes asked for the report."""
        changes = []
        for s in symbols:
            if s.match('shifted', 4):
                changes.append(('shift', *map(self._pddl, s.arguments)))
            elif s.match('gained', 3) or s.match('lost', 3):
                changes.append((s.name, *map(self._pddl, s.arguments)))
            elif s.match('domesticGained', 2) or s.match('domesticLost', 2):
                kind = ('dom-gained' if s.name == 'domesticGained'
                        else 'dom-lost')
                changes.append((kind, *map(self._pddl, s.arguments)))
        return sorted(changes, key=lambda c: (c[0] != 'shift', c))

    def outcome(self, budget=None, validate=True):
        """The most plausible sound story of the window — the optimal
        model under the surprise objective, carrying the model's cost
        as Scenario.surprise (total -100*log10 probability: the solver
        computes the likelihood, nothing recomputes it in Python).
        With task.transition_record the top cost level is the weekly
        OUTCOME's surprise — Scenario.surprise (and probability)
        decode it, and the beat-level tiebreak rides along as
        Scenario.telling_surprise. Under maximizeLadderShifts (the
        standing default) the cost vector grows a further
        higher-priority level — the (negated) count of countries the
        focal ladder shifted with — which is dropped here so surprise
        stays the surprise. Anytime when budgeted: the best story
        found within `budget` seconds stands in for the optimum. None
        if the task admits no sound story."""
        spread = self._has_fact('maximizeLadderShifts')
        pricing = bool(getattr(self.task, 'transition_record', None))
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
                elected = (next((self._pddl(s.arguments[0]) for s in shown
                                 if s.match('focalCountry', 1)), None)
                           if self._has_fact('electFocal') else None)
                utilities = sorted(
                    ((self._pddl(s.arguments[0]), s.arguments[1].number)
                     for s in shown if s.match('utilityShift', 2)),
                    key=lambda u: (-u[1], u[0]))
                best = Scenario(self.task, plan,
                                surprise=costs[0] if costs else 0,
                                telling_surprise=(costs[1] if pricing and len(costs) > 1 else None),
                                changes=self._extract_changes(shown),
                                focal=elected, utilities=utilities)
                if model.optimality_proven:
                    break
        if best is not None and validate:
            ok, reason = self.planner.validate(best.plan)
            assert ok, f'ASP model failed UP validation: {reason}'
        return best
