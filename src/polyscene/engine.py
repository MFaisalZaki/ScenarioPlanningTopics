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
    ENCODINGS_DIR = os.path.join(HERE, 'encodings-v4')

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
        # every ban this control carries, keyed by what it forbids so a
        # re-ban is a no-op (the fork walk re-bans its seed on every
        # call). The value is a retractable ban's guard literal, None
        # where the ban is permanent
        self._banned = {}
        self._ban_serial = 0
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
    #
    # Two enumerations, one control, one pair of primitives. `outcome()`
    # asks for the run's stories; `forks()` asks for the stories that
    # fork one ALREADY TOLD. Both are ban-and-re-solve — take a model,
    # forbid whatever would make the next one the same story, solve
    # again — and both are budgeted per round. So the primitives (a
    # budgeted round, a ban) live here once, and each loop keeps only
    # what is genuinely its own policy.

    def _round(self, budget):
        """One budgeted solve. Returns (scenario, in_time, result): the
        round's incumbent — None if the round found nothing — whether
        the search finished inside `budget`, and clingo's own result.

        `in_time` doubles as the optimality proof: the model-level flag
        is always False, because on_model fires when an improving model
        is FOUND and the proof runs after it, so a round that finished
        within budget is itself the proof. And `result.unsatisfiable`
        is the only honest evidence that a pool is dry — a cancelled
        search that found nothing proves nothing."""
        best = None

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
            result = handle.get()
        if best is not None:
            best.optimality_proven = in_time
        return best, in_time, result

    def _ban(self, atoms, close_at=None, persist=True):
        """Forbid this set of shown atoms from ever holding together
        again: an integrity constraint added straight to the control's
        backend, so it stands over every later round of every later
        solve on this engine.

        `close_at` closes the body with `not acted(N)`. A telling's
        `occurs` set needs it — without it the constraint would also
        ban every LONGER telling that merely begins with these beats,
        which is a different story. A behaviour fingerprint does not:
        it is the whole telling's coordinates already.

        `persist` is the policy question a caller owns. True is
        permanent, which is what run-wide novelty means — a telling
        banned once stays banned everywhere, for the life of the
        engine. False guards the constraint with an external, so
        `_lift()` can take it back off and the ban lasts only as long
        as the enumeration that wanted it.

        Idempotent: a ban the control already carries is not added
        twice. Returns a retractable ban's guard literal (None for a
        permanent one) — `_lift()` takes those guards."""
        if not atoms:
            return None
        key = (tuple(map(str, atoms)), close_at, persist)
        if key in self._banned:
            return self._banned[key]

        guard = None
        with self.ctl.backend() as backend:
            body = [backend.add_atom(s) for s in atoms]
            if close_at is not None:
                body.append(-backend.add_atom(
                    clingo.Function('acted', [clingo.Number(close_at)])))
            if not persist:
                # the switch rides IN the body: true, the constraint
                # bites; assigned false, the rule can never fire and the
                # ban is off. A backend rule cannot be retracted, which
                # is exactly why the switch has to be an atom.
                guard = backend.add_atom(clingo.Function(
                    'banHeld', [clingo.Number(self._ban_serial)]))
                self._ban_serial += 1
                backend.add_external(guard, clingo.TruthValue.True_)
                body.append(guard)
            backend.add_rule([], body)

        self._banned[key] = guard
        return guard

    def _ban_telling(self, occurs, persist=True):
        """Ban a telling by its exact beats — `_ban` with the closing
        `not acted(n+1)` worked out from the last beat, and dropped at
        the horizon, where there is no further step to deny."""
        if not occurs:
            return None
        n = occurs[-1].arguments[1].number
        return self._ban(occurs, persist=persist,
                         close_at=(n + 1 if n < self.horizon else None))

    def _lift(self, guards):
        """Take back the retractable bans `guards` names, and forget
        them — so the same telling can be banned again later instead of
        being silently skipped as one the control already carries."""
        guards = {g for g in guards if g is not None}
        if not guards:
            return
        for guard in guards:
            self.ctl.assign_external(guard, False)
        self._banned = {key: g for key, g in self._banned.items()
                        if g not in guards}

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
        answers it.

        The set's `.exhausted` says whether the spread was enumerated
        to the end, and it is PROVEN: True only on the solver's own
        UNSAT, never on a budget that ran out — and never for a run
        with no spread, which stops after one story with the pool
        untouched."""
        k = k or None
        self.ctl.assign_external(clingo.Function('query', [clingo.Number(self.horizon)]), True)

        found, exhausted = [], False
        while k is None or len(found) < k:
            best, _, result = self._round(budget)
            if best is None:
                # every admissible behaviour is told (UNSAT), or the
                # budget ran out before this round's first model — and
                # only the first of those proves the pool dry
                exhausted = bool(result.unsatisfiable)
                break
            found.append(best)
            if not best.behaviour:
                break   # no spread: nothing to ban, nothing to enumerate
            self._ban(best.behaviour)

        return ScenarioSet(sorted(found, key=lambda s: s.cost)[:k],
                           spread=self.topic.spread, exhausted=exhausted)

    def forks(self, scenario, budget=None, k=1, ban_seed=True,
              exact_fallback=True, persist=True, progress=None):
        """Enumerate up to `k` tellings that FORK `scenario` — each
        retelling it as far as a genuinely different story allows, and
        diverging there.

        `outcome()` enumerates by ban-and-re-solve, which promises
        distinct fingerprints and nothing about shared states: two
        tellings can part at beat one and never stand in the same state
        again. A rewind game needs the opposite promise — every telling
        out of a fork has lived the same prefix — and this is it.

        The SOLVER picks each cut. The seed travels as `seedBeat(A, t)`
        externals, raised for this enumeration and lowered after (false
        is inert, so a solve with no seed raised behaves exactly as it
        did before); a topic that wants deep cuts reads them and bids
        the agreement depth above the engine's own stack — see the
        `seedBeat/2` seam in `encodings/interface.lp`, and
        `topics/winedark/winedark.lp` for a worked retell block. A
        topic that declares no such external gets a WARNING and plain
        seeded ban-and-re-solve, because that degradation is otherwise
        silent.

        What counts as DIFFERENT is not decided here: it is the run's
        own diversity contract. Under a spread a fork must differ from
        the seed on a raised axis — raise a fate axis for a new ending,
        an arc axis for the same ending reached differently — and with
        no spread raised, `exact_fallback` falls back to the exact
        telling. Ban-and-re-solve then sweeps a seed's forks deepest
        cut first.

        Three policies the caller owns, defaulted to what a rewind game
        wants:

          ban_seed        ban the seed itself on entry, so a "fork" is
                          never the seed told back
          exact_fallback  with no spread raised, count a new EXACT
                          telling as a new story (False: no spread,
                          nothing to enumerate — one fork and stop,
                          which is `outcome()`'s own policy)
          persist         keep every ban for the life of the engine,
                          which is what run-wide novelty means: a
                          future told at one cut stays told at every
                          other. False scopes them to this call

        `budget` is seconds of solving PER ROUND, as in `outcome()`; a
        round the budget cuts short keeps its incumbent unproven.
        `progress` is an optional callable taking one line of text,
        called per round — a long enumeration is otherwise silent.

        Returns a ScenarioSet — short of `k`, or empty, when the pool
        runs dry — whose `.exhausted` is True only on the solver's own
        UNSAT proof. That emptiness is an ANSWER, not an error: a cut
        with no untold future is a state a rewind game must show."""
        say = progress if progress is not None else (lambda text: None)

        # a seed the program cannot read is not a fork, it is
        # ban-and-re-solve with extra steps — and nothing downstream
        # could tell the difference, so it is said here
        if next(iter(self.ctl.symbolic_atoms.by_signature('seedBeat', 2)),
                None) is None:
            warnings.warn(
                f'topic {self.topic.name!r} declares no seedBeat/2 external, '
                f'so forks() has no way to hand it the seed: the cut is not '
                f'chosen and these are distinct tellings rather than forks. '
                f'See the seedBeat/2 seam in encodings/interface.lp.',
                stacklevel=2)

        held = []
        if ban_seed:
            held.append(self._ban_telling(scenario.occurs, persist=persist))
            if scenario.behaviour:
                held.append(self._ban(scenario.behaviour, persist=persist))

        seed = [clingo.Function('seedBeat', list(s.arguments))
                for s in scenario.occurs]
        for external in seed:
            self.ctl.assign_external(external, True)
        try:
            return self._fork_rounds(budget, k, exact_fallback, persist,
                                     held, say)
        finally:
            for external in seed:
                self.ctl.assign_external(external, False)
            self._lift(held)

    def _fork_rounds(self, budget, k, exact_fallback, persist, held, say):
        """forks()'s own ban-and-re-solve loop, run with the seed
        raised. Every ban it adds joins `held`, so a non-persistent
        enumeration can hand them all back on the way out."""
        k = k or 1
        self.ctl.assign_external(
            clingo.Function('query', [clingo.Number(self.horizon)]), True)

        found, exhausted = [], False
        while len(found) < k:
            say(f'    round {len(found) + 1}/{k}: solving'
                + (f' (budget {budget:g}s)' if budget else '') + '...')
            t0 = time.monotonic()
            best, in_time, result = self._round(budget)
            dt = time.monotonic() - t0

            if best is None:
                # no model: the pool is dry only if the solver PROVED
                # it — a cancelled search that found nothing proves
                # nothing, and must not read as an exhausted cut
                exhausted = bool(result.unsatisfiable)
                say(f'    round {len(found) + 1}/{k}: '
                    + ('pool proven dry (UNSAT)' if exhausted
                       else 'budget ran out before a first telling')
                    + f' after {dt:.1f}s')
                break
            say(f'    round {len(found) + 1}/{k}: telling in {dt:.1f}s '
                f'({len(best.plan.actions)} beats, '
                + ('optimum proven' if in_time else 'unproven — budget cut it')
                + ')')
            found.append(best)

            # distinctness for the next round, mirroring outcome(): the
            # spread fingerprint when there is one — else the exact
            # telling, where the caller counts that as a new story
            if best.behaviour:
                held.append(self._ban(best.behaviour, persist=persist))
            elif exact_fallback:
                held.append(self._ban_telling(best.occurs, persist=persist))
            else:
                break   # no spread, no fallback: nothing to enumerate

        return ScenarioSet(sorted(found, key=lambda s: s.cost),
                           spread=self.topic.spread, exhausted=exhausted)
