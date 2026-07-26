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

        # compilationlist  = []
        # compilationlist += [["up_quantifiers_remover", CompilationKind.QUANTIFIERS_REMOVING]]
        # compilationlist += [["up_disjunctive_conditions_remover", CompilationKind.DISJUNCTIVE_CONDITIONS_REMOVING]]

        self.planner = PLASPPlanner(self.task, 'seq', [])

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
        to_strip  = list(filter(lambda t: '{' in head(t) and 'occurs' in head(t), all_terms))
        assert len(to_strip) == 1, "sequential-horizon strip: expected at most ONE exactly-one occurs choice rule to remove, found {}. The vendored planner encoding (aspplanners sequential-horizon.lp) may have changed shape; the engine's pacing layer depends on this strip. Matched heads: {}".format(len(to_strip), [str(t) for t in to_strip])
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
        self.ctl = clingo.Control(['-t', '1', '--opt-strategy=bb,lin'])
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
        parts  = [('base', [])]
        parts += [('step', [clingo.Number(t)]) for t in range(1, horizon + 1)]
        parts += [('check', [clingo.Number(s)]) for s in [horizon]]
        self.ctl.ground(parts)

        # now check if we need to append features list.
        axes = set(map(lambda sa: str(sa.symbol.arguments[0]), self.ctl.symbolic_atoms.by_signature('spreadAxis', 1)))
        assert len(set(self.topic.spread) - axes) == 0, f"topic {self.topic.name!r} asked to spread on {set(self.topic.spread) - axes} — axes this program does not declare (featureAxis/1): {sorted(axes)}"
        for e in [clingo.Function('spreadAxis', [clingo.parse_term(a)]) for a in self.topic.spread]:
            self.ctl.assign_external(e, True)

    # --- solving ----------------------------------------------------------

    def outcome(self, budget=None, k=1):
        """The scenarios the instance generates, as a ScenarioSet —
        a sequence, cheapest first, empty when the instance admits no
        sound telling within `budget`, and able to state the board once
        and tabulate how its tellings differ.

        `budget` is the seconds of solving and `k` the cap on how many
        tellings come back: the two things a caller decides. `k` None
        means one telling without a spread (nothing to enumerate) and
        every telling the run reaches with one.

        Without a spread (the topic named no feature axes): ONE
        scenario — under the topic's standing objectives the widest
        telling found, the story tiers selecting among the admissible;
        with no objective set the first sound telling, admissibility
        being the whole verdict and one admissible telling as good as
        another. `k` above 1 asks for the runners-up too, the cheapest
        `k` of the tellings the solve passed through.

        The topic having named axes (`Topic.spread`, from the
        program's featureAxis/1 table — features.lp and the topic's
        own): MANY scenarios, every one distinct on the behaviour
        those axes span. The spreadAxis externals for the chosen axes
        go up, the encoding's behaviour/2 rule unifies their values
        and its #project directive has the solver enumerate distinct
        assignments. The story tiers stand down for the enumeration —
        admissibility, the implausibility budget included, still gates
        every telling. Which differences count is the topic's
        judgement; the engine only enumerates what the chosen axes
        distinguish.

        It is ONE solve either way: every model the solver yields is
        kept, and the cap is a sort and a slice at the end. Under the
        tiers those models are successive improvements on one story,
        so the cheapest is the answer; with the tiers down none carries
        a cost, the sort is stable, and they come back in the order
        enumerated.

        Anytime under `budget` either way: what is found in time comes
        back. The plain solve DEEPENS: the horizon is reached in
        stages (5 beats, then +4 per stage), the remaining budget split
        evenly across the remaining stages. The horizon being a
        maximum, every stage's telling is complete in itself — a
        long-horizon run holds a full telling after its first slice and
        each deeper stage may only better it. (A spread solve is a
        single stage at the full horizon: with the tiers down there is
        nothing to deepen toward.)"""
        
        found = []
        self.ctl.configuration.solve.models    = k
        self.ctl.configuration.solve.project   = 'project'
        self.ctl.configuration.solve.enum_mode = 'record'
        self.ctl.assign_external( clingo.Function('query', [clingo.Number(self.horizon)]), True)

        def _collect(m):
            found.append(self.topic.scenario_class(
                self.task, self.planner._extract_plan(m.symbols(shown=True)),
                m, horizon=self.horizon,
                cost=list(m.cost)))
            
        self.ctl.solve(on_model=_collect)
        return ScenarioSet(sorted(found, key=lambda s: s.cost)[:k], spread=self.topic.spread)
