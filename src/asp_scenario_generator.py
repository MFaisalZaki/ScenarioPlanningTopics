"""Generate the single most plausible outcome of a grounded cameo task.

One control, one solve: compile the task with ASPPlanner, add the
observed-record surprise weights, load the two encodings —
scenario-core.lp (at most one event per beat, a story may end before
the horizon; the base encoding's exactly-one rule is filtered out) and
outcome.lp (soundness rules, landmark endings, a per-beat surprise
floor, and a #minimize over total surprise) — and return the optimal
model as a Scenario: the most plausible sound story, at whatever
length the probability favors.
"""

import os
import time
import math
import clingo
import clingo.script

from collections import defaultdict
from aspplanner.asp_planner import ASPPlanner

from gdelt_grounding import GdeltGrounder
from scenario import Scenario

# outcome.lp derives the actionBase/2 name bridge with an embedded
# #script (python) block; the pip clingo wheel gates those behind this
clingo.script.enable_python()


class ASPScenarioGenerator:

    ENCODINGS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 'encodings')

    # scenario-core supplies the pacing (at most one event per beat, a
    # story may end early); outcome the soundness rules, the surprise
    # floor and the objective
    ENCODINGS = ('scenario-core.lp', 'outcome.lp')

    # how each action reads in the news feed: (CAMEO top-level root, the
    # parameter positions visible in the feed, whether the event is
    # mutual — mutual events carry no direction, so both orientations of
    # the pair count). attack/strike/join-war all read as root-19 war
    # events; every sanction variant is root 17.
    OBSERVABLE = {
        'demand':            ('10', [0, 1],    False),
        'divert':            ('10', [0, 1],    False),
        'condemn':           ('11', [0, 1],    False),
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
        'consult':           ('04', [0, 1],    True),
        'mediate':           ('04', [0, 1, 2], True),
        'mediate-conflict':  ('04', [0, 1, 2], True),
        'ceasefire':         ('08', [0, 1],    True),
        'deescalate':        ('08', [0, 1],    True),
        'negotiate':         ('05', [0, 1],    True),
        'provide-aid':       ('07', [0, 1],    False),
        'forge-ties':        ('06', [0, 1],    True),
        'protest':           ('14', [1],       False),   # domestic: country only
        'crackdown':         ('17', [0],       False),
        'concede':           ('08', [0],       False),
        'demobilize':        ('08', [0],       False),
        'recover':           ('06', [0],       False),
        'lift-sanctions':    ('08', [0, 1],    False),
    }

    # the surprise floor: a beat whose -100*log10 smoothed observed
    # share exceeds this is out — prunes only event classes never
    # observed on very heavily observed pairs (share < 1/1000)
    SURPRISE_MAX = 300

    def __init__(self, task, horizon, gdelt_grounder=GdeltGrounder):
        """task: a grounded cameo task; task.event_record (set by
        GdeltGrounder.ground) becomes the surprise weights the
        objective minimizes and the floor prunes by.
        gdelt_grounder: the grounder whose country-code mapping keys
        the record (to_code is a classmethod, so the class itself is
        the default — pass the instance when subclassing changed it)."""
        self.task = task
        self.horizon = horizon
        self.gdelt_grounder = gdelt_grounder
        self.planner = ASPPlanner(task, 'seq')
        
        # scenario-core replaces the base encoding's exactly-one-action
        # rule with an at-most-one choice plus stop mechanics
        terms = [t for t in self.planner.encoding_terms()
                 if not self._is_exactly_one_occurs(t)]

        self.ctl = clingo.Control(['--models=0'])
        self.ctl.add('base', [], self.planner.task_facts)
        self.ctl.add('base', [], self._facts())
        self.ctl.add('base', [], '\n'.join(map(str, terms)))
        for name in self.ENCODINGS:
            self.ctl.load(os.path.join(self.ENCODINGS_DIR, name))

        parts = [('base', []), ('check', [clingo.Number(horizon)])]
        parts += [('step', [clingo.Number(t)]) for t in range(1, horizon + 1)]
        self.ctl.ground(parts)
        self.ctl.assign_external(clingo.Function('query', [clingo.Number(horizon)]), True)

    @staticmethod
    def _is_exactly_one_occurs(term):
        """The base encoding's `1 {occurs(A, t) : action(A)} 1.` choice."""
        head = getattr(term, 'head', None)
        return head is not None and '{' in head and 'occurs' in head

    def _facts(self):
        """The observed record as eventCost/4 facts plus the floor."""
        costs = self._event_cost_facts(self.task)
        return f'{costs}\nsurpriseMax({self.SURPRISE_MAX}).' if costs else ''

    def _event_cost_facts(self, task, smoothing=20, scale=100):
        """The observed event record (task.event_record, set by
        GdeltGrounder.ground) compiled into eventCost/4 facts for
        outcome.lp: the integer surprise -scale*log10(smoothed share)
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
            elif base == 'mobilize':         # scored domestic, aimed anywhere
                lines += [fact(base, a, t, w(a, a, root, False))
                          for a in countries for t in countries if a != t]
            elif base == 'protest':          # (group, country), scored domestic
                lines += [fact(base, pop_of[g], g, w(g, g, root, False))
                          for g in countries if g in pop_of]
            elif base in ('crackdown', 'concede'):   # (country, group)
                lines += [fact(base, g, pop_of[g], w(g, g, root, False))
                          for g in countries if g in pop_of]
            else:                            # demobilize, recover: solo actor
                lines += [fact(base, c, c, w(c, c, root, False))
                          for c in countries]
        return '\n'.join(lines)

    def outcome(self, budget=None, validate=True):
        """The most plausible sound story of the window — the optimal
        model under the surprise objective, carrying the model's cost
        as Scenario.surprise (total -100*log10 probability: the solver
        computes the likelihood, nothing recomputes it in Python).
        Anytime when budgeted: the best story found within `budget`
        seconds stands in for the optimum. None if the task admits no
        sound story."""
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
                plan = self.planner._extract_plan(
                    {s for s in model.symbols(shown=True) if s.match('occurs', 2)})
                best = Scenario(self.task, plan,
                                surprise=model.cost[0] if model.cost else 0)
                if model.optimality_proven:
                    break
        if best is not None and validate:
            ok, reason = self.planner.validate(best.plan)
            assert ok, f'ASP model failed UP validation: {reason}'
        return best
