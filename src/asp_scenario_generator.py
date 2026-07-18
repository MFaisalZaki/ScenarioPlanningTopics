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

# soundness.lp (actionBase) and plausibility.lp (@surprise) embed
# #script (python) blocks; the pip clingo wheel gates those behind this
clingo.script.enable_python()


def _pddl(term):
    """constant("united_states") or "in_conflict" back to the task
    vocabulary: united-states, in-conflict."""
    s = (term.string if term.type == clingo.SymbolType.String
         else term.arguments[0].string)
    return s.replace('_', '-')


def _q(name):
    """A task name as the encoding spells it: dashes to underscores."""
    return str(name).replace('-', '_')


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
        trip: the backtest's route. task.event_record (set by
        GdeltGrounder.ground) is dumped as the observed counts the
        encoding prices beats by. gdelt_grounder: the grounder whose
        country-code mapping keys the record (to_code is a
        classmethod, so the class itself is the default — pass the
        instance when subclassing changed it)."""
        self = cls.__new__(cls)
        self.gdelt_grounder = gdelt_grounder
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

    def _facts(self):
        """The observed records, dumped raw — the encodings derive the
        surprise weights themselves: the news-feed table (OBSERVABLE)
        as observable/3 + mutualEvent/1 and task.event_record as
        observed/4 for plausibility.lp; task.transition_record
        (GdeltGrounder.transitions counts) as ladderCount/3 +
        tieCount/3 for outcome-pricing.lp; task.utility_record as
        defaultWeight/2 + countryWeight/3 for utility.lp. Plus the two
        per-task options (the backtest's hooks): task.report_changes
        asks for the net-relation-change report alone (constraint-free,
        e.g. for backtesting an open-ended story) and task.quiet_cost
        (an int, surprise units) prices each quiet beat, so stopping
        early is no longer free."""
        task = self.task
        lines = [f'observable("{_q(base)}", "{root}", "{_q(kind)}").'
                 for base, (root, kind, _) in sorted(self.OBSERVABLE.items())]
        lines += [f'mutualEvent("{_q(base)}").'
                  for base, (_, _, mutual) in sorted(self.OBSERVABLE.items())
                  if mutual]

        countries = [str(o.name) for o in task.objects(task.user_type('country'))]
        name_of = {self.gdelt_grounder.to_code(c): c for c in countries}
        lines += [f'observed(constant("{_q(name_of[a])}"), '
                  f'constant("{_q(name_of[b])}"), "{root}", {n}).'
                  for (a, b, root), n in sorted((getattr(task, 'event_record', None) or {}).items())
                  if a in name_of and b in name_of]

        transitions = getattr(task, 'transition_record', None) or {}
        lines += [f'ladderCount("{_q(frm)}", "{_q(to)}", {n}).'
                  for frm, row in sorted(transitions.get('ladder', {}).items())
                  for to, n in sorted(row.items())]
        lines += [f'tieCount("{rel}", "{outcome}", {n}).'
                  for rel, row in sorted(transitions.get('ties', {}).items())
                  for outcome, n in sorted(row.items())]

        for c, weights in sorted((getattr(task, 'utility_record', None) or {}).items()):
            lines += [f'defaultWeight("{f}", {int(w)}).' if c == 'default' else
                      f'countryWeight(constant("{_q(c)}"), "{f}", {int(w)}).'
                      for f, w in sorted(weights.items())]

        if getattr(task, 'report_changes', False):
            lines.append('reportChanges.')
        if getattr(task, 'quiet_cost', None) is not None:
            lines.append(f'quietCost({int(task.quiet_cost)}).')
        return '\n'.join(lines)

    def outcome(self, budget=None, validate=True):
        """The most plausible sound story of the window — the optimal
        model under the surprise objective, carrying the model's cost
        as Scenario.surprise (total -100*log10 probability: the solver
        computes the likelihood, nothing recomputes it in Python).
        With task.transition_record the top cost level is the weekly
        OUTCOME's surprise — Scenario.surprise (and probability)
        decode it, and the beat-level tiebreak rides along as
        Scenario.telling_surprise. Anytime when budgeted: the best
        story found within `budget` seconds stands in for the optimum.
        None if the task admits no sound story."""
        pricing = bool(getattr(self.task, 'transition_record', None))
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
                    telling_surprise=(costs[1] if pricing and len(costs) > 1 else None),
                    changes=sorted(
                        ((_pddl(s.arguments[0]), *map(_pddl, s.arguments[1:]))
                         for s in shown if s.name == 'change'),
                        key=lambda c: (c[0] != 'shift', c)),
                    focal=next((_pddl(s.arguments[0]) for s in shown
                                if s.match('focalCountry', 1)), None),
                    utilities=sorted(
                        ((_pddl(s.arguments[0]), s.arguments[1].number)
                         for s in shown if s.match('utilityShift', 2)),
                        key=lambda u: (-u[1], u[0])))
                if model.optimality_proven:
                    break
        if best is not None and validate:
            ok, reason = self.planner.validate(best.plan)
            assert ok, f'ASP model failed UP validation: {reason}'
        return best
