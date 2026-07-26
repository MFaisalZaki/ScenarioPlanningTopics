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
        # compilationlist += [["up_quantifiers_remover", CompilationKind.QUANTIFIERS_REMOVING]]
        # compilationlist += [["up_disjunctive_conditions_remover", CompilationKind.DISJUNCTIVE_CONDITIONS_REMOVING]]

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
        head = lambda term: getattr(term, 'head', None) or ''
        all_terms = list(self.planner.encoding_terms())
        to_strip = [t for t in all_terms
                    if '{' in head(t) and 'occurs' in head(t)]
        if len(to_strip) != 1:
            raise RuntimeError(
                "sequential-horizon strip: expected exactly ONE exactly-one "
                "occurs choice rule to remove, found {}. The vendored planner "
                "encoding (aspplanners sequential-horizon.lp) may have changed "
                "shape; the engine's pacing layer depends on this strip. "
                "Matched heads: {}".format(
                    len(to_strip), [str(t) for t in to_strip]))
        terms = [t for t in all_terms if t not in to_strip]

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

        # one solver thread, so a run is reproducible: a portfolio's
        # anytime incumbent depends on thread timing, and two runs of
        # the same instance stop telling the same story. bb,lin
        # optimization: the default hierarchical strategy grinds the
        # top tier to proof and never descends, so free lower-tier
        # gains (a supporter election, an extra exchange) went
        # uncollected in every anytime incumbent
        self.ctl = clingo.Control(['-t', '1',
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

    def outcome(self, budget=None, validate=True, spread=None, k=None):
        """The scenarios the instance generates, as a LIST — empty when
        it admits no sound telling within `budget`; the engine crowns
        no best.

        Plain call: ONE scenario in the list — under the topic's
        standing objectives the widest telling found (the story tiers
        select among the admissible), and with no objective set the
        first sound telling: admissibility is the whole verdict and
        one admissible telling is as good as another.

        With `spread` — feature axes from the program's featureAxis/1
        table (features.lp and the topic's own) — MANY scenarios,
        every one distinct on the behaviour those axes span: the
        encoding's behaviour/2 rule unifies the chosen axes' values
        and its #project directive has the solver enumerate distinct
        assignments, `k` many (None = all of them). The story tiers
        stand down for the enumeration — admissibility, the
        implausibility budget included, still gates every telling.

        Anytime under `budget` either way: what is found in time comes
        back. The plain solve DEEPENS: the horizon is reached in
        stages (5 beats, then +4 per stage), the remaining budget split
        evenly across the remaining stages. The horizon being a
        maximum, every stage's telling is complete in itself — a
        long-horizon run holds a full telling after its first slice and
        each deeper stage may only replace it with a lexicographically
        better one. (A spread solve queries the full horizon directly:
        with the tiers down there is nothing to deepen toward.)"""
        if spread is not None:
            return self._spread(spread, k, budget, validate)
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
            if not ok:
                raise RuntimeError(
                    f'ASP model failed UP validation: {reason}')
        return [] if best is None else [best]

    def _spread(self, spread, k, budget, validate):
        """outcome()'s many-tellings path: raise the spreadAxis
        externals for the chosen axes, put the solver in projected
        enumeration (distinct behaviour/2 assignments, `k` of them, 0 =
        all) with the optimization tiers ignored, and collect every
        telling yielded within `budget`. The solver state is restored
        afterwards, so the same engine can still tell single stories."""
        axes = {str(sa.symbol.arguments[0]) for sa in
                self.ctl.symbolic_atoms.by_signature('spreadAxis', 1)}
        unknown = [a for a in spread if a not in axes]
        if unknown:
            raise ValueError(
                f'unknown spread axes {unknown} — this program declares '
                f'(featureAxis/1): {sorted(axes)}')
        ext = [clingo.Function('spreadAxis', [clingo.parse_term(a)])
               for a in spread]
        conf = self.ctl.configuration.solve
        saved = [(key, getattr(conf, key))
                 for key in ('models', 'project', 'opt_mode')]
        for e in ext:
            self.ctl.assign_external(e, True)
        self._advance(self.horizon)
        conf.models = str(k or 0)
        conf.project = 'project'
        conf.opt_mode = 'ignore'
        try:
            found = self._solve(budget, collect=True)
        finally:
            for key, value in saved:
                if value is not None:
                    setattr(conf, key, value)
            for e in ext:
                self.ctl.assign_external(e, False)
        if validate:
            for scenario in found:
                ok, reason = self.topic.validate(self.planner, scenario)
                if not ok:
                    raise RuntimeError(
                        f'ASP model failed UP validation: {reason}')
        return found

    def _solve(self, budget, collect=False):
        """One anytime solve under the current externals. Plain: the
        lexicographically best scenario found within `budget` seconds
        and its cost vector (priority-ordered, smaller is better), or
        (None, None). With `collect` — the spread path, where no best
        exists — the LIST of every scenario the solver yields."""
        found = []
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
                if collect:
                    found.append(best)
                # no objectives grounded -> a satisfaction problem:
                # the first sound telling IS the answer
                elif not model.cost or model.optimality_proven:
                    break
        return found if collect else (best, cost)
