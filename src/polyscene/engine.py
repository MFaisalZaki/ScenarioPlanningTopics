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
import warnings

import clingo
import clingo.script

from .scenario import ScenarioSet

# runtime.lp embeds a #script (python) block — @base/@q/@pddl, the
# spelling boundary the driver facts and shown report ride on, plus
# the standalone-dump main; the pip clingo wheel gates it behind this
clingo.script.enable_python()

class ScenarioEngine:

    HERE = os.path.dirname(os.path.abspath(__file__))

    # the engine layer, shipped with the package: without these there is
    # no engine, only a driver
    ENCODINGS_DIR = os.path.join(HERE, 'encodings')

    def __init__(self, topic, horizon=5, solver_args=()):
        """Ground the topic's instance and compile the solver. `horizon`
        is a MAXIMUM, not a quota — the telling may stop early.
        `solver_args` extends the clingo flags after the pinned
        defaults (single thread, bb,lin), and a pinned default it
        re-specifies is replaced rather than duplicated (clingo
        rejects repeated options) — so an evaluation harness can run
        the same program as its own null arm (objectives ignored,
        polarity randomized) or trial another optimization strategy
        without a second engine. Leave empty for the engine's
        reproducible defaults."""
        self.topic = topic
        self._compile(topic.ground(), horizon, solver_args)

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

    @staticmethod
    def _report(problems):
        """Surface Topic.check()'s findings as one warning per dead
        citation, each carrying the file and line so it is actionable
        from the terminal it appears in."""
        for path, line, citation, why in problems:
            warnings.warn(
                f'{os.path.basename(path)}:{line}: {citation} — {why}. '
                f'The rule grounds but can never fire.',
                stacklevel=4)

    # --- compilation ------------------------------------------------------

    def _compile(self, task, horizon, solver_args=()):
        """Compile the task with PLASPPlanner and build the clingo
        control. Keeps the exact program handed to clingo as
        self.lp_program — directly runnable standalone (see the header)."""
        from aspplanners.plasp.planner import PLASPPlanner

        self.task = task
        self.horizon = horizon

        # the topic's own sanity check, run before anything is compiled:
        # a read-back that names a fluent the domain does not have, or
        # reads one at the wrong arity, grounds cleanly and fires NEVER.
        # Nothing downstream can notice -- clingo is right to accept the
        # rule and the solver is right to find a model -- so the only
        # symptom would be a charge that silently never applies. WARN
        # rather than raise: the check is a cross-reference, not a
        # proof, and a topic is entitled to run with a dead rule in it
        # if that is what its author wants.
        self._report(self.topic.check(self.task))

        self.planner = PLASPPlanner(self.task, 'seq', [])

        # scenario-core.lp substitutes an at-most-one pacing choice for the
        # vendored planner's exactly-one-action rule
        # (`1 {occurs(Action, t) : action(Action)} 1.`), so that rule is
        # stripped from the vendored encoding (core.lp of the layered seq
        # family) here -- clingo offers no way to load a file selectively,
        # and this survives a dependency upgrade where forking the file
        # would not.
        #
        # The match is deliberately TOLERANT (any choice-rule head that
        # mentions occurs) rather than a literal-string match, so upstream
        # reflowing the rule cannot silently defeat it; and it FAILS LOUDLY
        # unless the match is unique, because a silent no-match would turn the
        # pacing layer off and yield exactly-one-action-per-step scenarios
        # that still solve and still look plausible.
        head = lambda term: getattr(term, 'head', None) or ''
        all_terms = list(self.planner.encoding_terms())
        to_strip  = list(filter(lambda t: '{' in head(t) and 'occurs' in head(t), all_terms))
        assert len(to_strip) == 1, "core strip: expected exactly ONE exactly-one occurs choice rule to remove, found {}. The vendored planner encoding (aspplanners encodings/seq/core.lp) may have changed shape; the engine's pacing layer depends on this strip. Matched heads: {}".format(len(to_strip), [str(t) for t in to_strip])

        # the same seam swaps the planner's unbounded constant-delta rule
        # (caused(V, value(V, X+D), t) :- ..., numEffect(A, V, D), ...) for
        # scale.lp's pair: verbatim for variables with no declared scale,
        # saturating where the topic states numBound/3. The match keys on
        # numEffect in the BODY (numEffectExpr excluded -- expression
        # deltas stay the planner's; the conditional forms feed numDelta,
        # not caused, so they never match), and fails loudly unless unique
        # for the same reason the occurs strip does: a silent no-match
        # would leave the unbounded rule standing beside scale.lp's
        # restatement, and a declared scale would then clamp nothing.
        #
        # The vendored encoding is layered per task (aspplanners
        # plasp/layers.py): the rule lives in numeric.lp, which is loaded
        # only when the task's facts need it. A topic with no numeric
        # fluents therefore has nothing to strip -- and scale.lp is inert
        # for it too, so requiring a match there would reject exactly the
        # tasks the seam does not apply to.
        numeff = list(filter(lambda t: 'caused' in head(t)
                             and 'numEffect(' in str(t)
                             and 'numEffectExpr' not in str(t), all_terms))
        if 'numeric' in self.planner.layers:
            assert len(numeff) == 1, "numeric strip: expected exactly ONE constant-delta numEffect rule to remove (scale.lp restates it), found {}. The vendored encoding (aspplanners encodings/seq/numeric.lp) may have changed shape. Matched: {}".format(len(numeff), [str(t) for t in numeff])
        else:
            assert len(numeff) == 0, "numeric strip: the numeric layer is not loaded, yet {} numEffect rule(s) matched -- the vendored encoding's layering may have changed shape. Matched: {}".format(len(numeff), [str(t) for t in numeff])
        to_strip += numeff
        terms = list(filter(lambda t: not t in to_strip, all_terms))

        topic_facts = self.topic.facts(self.task)
        base_terms = '\n'.join(map(str, terms))
        encoding_sections = []
        for name, path in self.encoding_files():
            with open(path) as f:
                encoding_sections += ['', f'%% ------- {name} -------', f.read()]

        self.lp_program = '\n'.join((
            f'%% Complete logic program of polyscene '
            f'[topic: {self.topic.name}] (horizon {self.horizon}).',
            '%% Directly runnable — `clingo <this file>` (a python-enabled '
            'clingo build):',
            '%% the #script main in the runtime.lp section grounds base, '
            'step(1..horizon),',
            '%% check(horizon), raises the query(horizon) external and '
            'solves the full',
            '%% horizon in one shot — the same solve the driver runs. '
            'Without a clingo binary, the pip',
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
        # uncollected in every anytime incumbent.
        #
        # (Against the OLD aspplanners numeric grounding, usc,k halved
        # solve times and was worth documenting as an override; against
        # the numeric-grounding commit pyproject now pins, bb,lin wins
        # outright on the same boards -- horizons 5-7 solve in seconds
        # and h10 proves in ~137s where usc,k did not finish -- so
        # bb,lin stays the pinned default on the anytime grounds above.)
        #
        # clingo REJECTS a repeated option rather than letting the
        # later occurrence win, so a pinned default the caller
        # re-specifies (under either of its spellings) is dropped in
        # its favour -- without this, re-specifying the strategy or the
        # thread count through solver_args would be a hard error rather
        # than an override.
        pinned = [(('-t', '--parallel-mode'), ['-t', '1']),
                  (('--opt-strategy',), ['--opt-strategy=bb,lin'])]
        given = {a.split('=', 1)[0] for a in solver_args}
        defaults = [tok for keys, toks in pinned
                    if not given.intersection(keys) for tok in toks]
        self.ctl = clingo.Control([*defaults, *solver_args])
        self.ctl.add('base', [], self.planner.task_facts)
        self.ctl.add('base', [], topic_facts)
        self.ctl.add('base', [], base_terms)
        for _, path in self.encoding_files():
            self.ctl.load(path)

        # ONE grounding: base, every step up to the horizon, and the
        # check instantiation at the horizon. outcome() activates it by
        # raising the query(horizon) external; the horizon being a
        # maximum, scenario-core.lp still lets the telling stop early
        parts  = [('base', [])]
        parts += [('step', [clingo.Number(t)]) for t in range(1, horizon + 1)]
        parts += [('check', [clingo.Number(horizon)])]
        self.ctl.ground(parts)

        # the topic's spread axes, validated against the axes this
        # program declares (featureAxis/1), then raised as spreadAxis
        # externals — features.lp projects the enumeration onto the
        # behaviour they span
        axes = set(map(lambda sa: str(sa.symbol.arguments[0]), self.ctl.symbolic_atoms.by_signature('spreadAxis', 1)))
        assert len(set(self.topic.spread) - axes) == 0, f"topic {self.topic.name!r} asked to spread on {set(self.topic.spread) - axes} — axes this program does not declare (featureAxis/1): {sorted(axes)}"
        for e in [clingo.Function('spreadAxis', [clingo.parse_term(a)]) for a in self.topic.spread]:
            self.ctl.assign_external(e, True)

    # --- solving ----------------------------------------------------------

    def outcome(self, budget=None, k=1):
        """Generate the run's ScenarioSet: one telling, or — when the
        topic asked for a spread — k distinct ones, ALL of them on
        k=None (the default): the enumeration then runs until the
        spread axes admit no unseen value combination (UNSAT) or a
        round's budget expires before its first model. Without a
        spread there is no fingerprint to ban and k is moot: a run is
        one round and one story either way. `budget` is seconds of
        solving PER ROUND — each scenario gets its own allowance, so
        an enumeration may take up to one budget per scenario found
        (plus one for the round that comes back empty). A round the
        budget cuts short keeps its incumbent (optimality_proven
        False) and the enumeration moves on: under a spread the ask
        is distinctness, and an admissible unproven telling still
        answers it."""
        k = k or None
        self.ctl.assign_external(clingo.Function('query', [clingo.Number(self.horizon)]), True)

        found = []
        while k is None or len(found) < k:
            best = None   # the round's incumbent; only IT counts toward k
            def _collect(m):
                nonlocal best
                best = self.topic.scenario_class(
                    self.task, self.planner._extract_plan(m.symbols(shown=True)),
                    m, horizon=self.horizon,
                    cost=list(m.cost))

            with self.ctl.solve(on_model=_collect, async_=True) as handle:
                in_time = handle.wait(budget)
                if not in_time:
                    handle.cancel()

            if best is None:
                break   # UNSAT (every admissible behaviour is told), or
                        # the budget ran out before this round's first model
            # the model-level flag is always False here: on_model fires when
            # an improving model is FOUND, the proof runs after it. A round
            # that finished within budget is itself the proof
            best.optimality_proven = in_time
            found.append(best)
            if not best.behaviour:
                break   # no spread: nothing to ban, nothing to enumerate
            with self.ctl.backend() as backend:
                backend.add_rule([], [backend.add_atom(s) for s in best.behaviour])

        return ScenarioSet(sorted(found, key=lambda s: s.cost)[:k],
                           spread=self.topic.spread)
