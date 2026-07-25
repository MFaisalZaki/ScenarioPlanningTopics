"""The engine: compile a topic's world into a logic program and solve it.

One control, one solve. The engine compiles the topic's task with
ASPPlanner, appends the topic's observed facts, loads the shipped
`encodings/` layer and then the topic's own rules, and returns the
optimal model as a Scenario — a sound telling every beat of which the
topic's rules admit.

The engine deliberately attaches no probability to what it tells:
realism is a gate, not a score.

Nothing in this module names a domain fluent, an action class or a
constant. Everything world-shaped arrives through the Topic.
"""

import os
import time

import clingo
import clingo.script

from .scenario import Scenario

# runtime.lp embeds a #script (python) block — @base/@q/@pddl, the
# spelling boundary the driver facts and shown report ride on, plus
# the standalone-dump main; the pip clingo wheel gates it behind this
clingo.script.enable_python()


class ScenarioEngine:

    HERE = os.path.dirname(os.path.abspath(__file__))

    # the engine layer, shipped with the package: without these there is
    # no engine, only a driver
    ENCODINGS_DIR = os.path.join(HERE, 'encodings')

    # incremental deepening: first stage at 5 beats, then this many more
    # beats per stage until the horizon (see outcome())
    STAGE_STRIDE = 4
    FIRST_STAGE = 5

    def __init__(self, topic, horizon=5):
        """Ground the topic's instance and compile the solver. `horizon`
        is a MAXIMUM, not a quota — the telling may stop early."""
        self.topic = topic
        self._compile(topic.ground(), horizon)

    # --- the encoding -----------------------------------------------------

    def encoding_files(self):
        """(display name, path) for every `.lp` in the program, engine
        layer first then the topic's.

        The engine layer is read from the package; the topic's files come
        from the topic. Display names carry the provenance
        (`polyscene/chain.lp`, `<topic>/<file>.lp`) so a dump says which
        side of the contract each section came from."""
        engine = [(os.path.join('polyscene', f),
                   os.path.join(self.ENCODINGS_DIR, f))
                  for f in sorted(os.listdir(self.ENCODINGS_DIR))
                  if f.endswith('.lp')]
        topic = [(os.path.join(os.path.basename(os.path.dirname(p)),
                               os.path.basename(p)), p)
                 for p in map(str, self.topic.encodings)]
        return engine + topic

    # --- compilation ------------------------------------------------------

    def _compile(self, task, horizon):
        """Compile the task with PLASPPlanner and build the clingo
        control. Keeps the exact program handed to clingo as
        self.lp_program — directly runnable standalone (see the header)."""
        from unified_planning.shortcuts import CompilationKind
        from aspplanners.plasp.planner import PLASPPlanner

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

        topic_facts = self.topic.facts(self.task)
        base_terms = '\n'.join(map(str, terms))
        encoding_sections = []
        for name, path in self.encoding_files():
            with open(path) as f:
                encoding_sections += ['', f'%% ------- {name} -------',
                                      f.read()]

        self.lp_program = '\n'.join((
            f'%% Complete logic program of polyscene '
            f'[topic: {self.topic.name}] (horizon {self.horizon}).',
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
            topic_facts,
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
        self.ctl.add('base', [], topic_facts)
        self.ctl.add('base', [], base_terms)
        for _, path in self.encoding_files():
            self.ctl.load(path)

        # ONE grounding, several horizons: base, every step, and a
        # check instantiation per deepening stage (the check heads
        # are not all time-parameterized, so re-grounding check in a
        # later multi-shot step would redefine atoms — grounding all
        # stages together sidesteps that, and scenario-core.lp confines
        # the telling to the ACTIVE horizon). outcome() then deepens
        # by flipping the query externals stage by stage; learned
        # clauses carry across the solves
        self._stages = (list(range(min(self.FIRST_STAGE, horizon), horizon,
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

    # --- solving ----------------------------------------------------------

    def outcome(self, budget=None, validate=True):
        """A realistic sound telling of the instance — under the topic's
        standing objectives the widest one, and with no objective set the
        first sound telling stands: admissibility is the whole verdict
        and one admissible telling is as good as another. Anytime when
        budgeted: the best found within `budget` seconds stands in for
        the optimum. None if the instance admits no sound telling.

        The solve DEEPENS: the horizon is reached in stages (5 beats,
        then +4 per stage), the remaining budget split evenly across the
        remaining stages. The horizon being a maximum, every stage's best
        telling is complete in itself — a long-horizon run holds a full
        telling after its first slice and each deeper stage may only
        replace it with a lexicographically better one."""
        best, bcost = None, None
        deadline = time.monotonic() + budget if budget is not None else None
        for i, s in enumerate(self._stages):
            self._advance(s)
            # the early stages are INSURANCE — a complete telling in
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
            ok, reason = self.topic.validate(self.planner, best)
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
                best = self.topic.scenario_class(
                    self.task, plan, shown, horizon=self.horizon, cost=cost)
                # no objectives grounded -> a satisfaction problem:
                # the first sound telling IS the answer
                if not model.cost or model.optimality_proven:
                    break
        return best, cost
