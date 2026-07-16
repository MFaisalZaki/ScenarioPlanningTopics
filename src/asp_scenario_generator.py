"""Enumerate scenarios for a grounded cameo task over a horizon window.

Project-specific driver over ASPPlanner's multi-shot sequential
encoding — it knows the GdeltGrounder task attributes and the scenario
encodings and wires everything itself: compile the task, filter the
base encoding, load src/encodings/*.lp on top, add the task's heat and
focal facts, ground base + step(1..h) + check(h) in one joint call, and
read scenarios off the models.

The scenario encodings turn raw plan enumeration into story enumeration
(see encodings/*.lp, in load order):

  scenario-core.lp   the horizon is a window, not a quota: at most one
                     event per beat, and a story may end before the
                     horizon (replaces the base encoding's exactly-one-
                     action rule, which this driver filters out of
                     ASPPlanner.encoding_terms())
  soundness.lp       a scenario is one causally connected story that
                     moves forward and ends at a landmark, not a bag of
                     events
  focus.lp           every scenario elects the question it answers
                     (reported on Scenario.question); task.focal pins
                     the election, sweep() asks every question in turn
  plausibility.lp    prices implausible-but-legal beats as penalty/3
                     atoms (read off the model, never optimized away —
                     analysts want plausible surprises, not only the
                     likely), fed by task.gdelt_heat
  dimensions.lp      the behaviour signature (sig* atoms) — the
                     projection of a future onto the dimensions that
                     make two futures meaningfully different
  likelihood.lp      the observed record as a surprise floor: beats
                     wildly against the data are pruned (never chased —
                     see SurpriseMinimizer for the two safe
                     optimization uses), fed by task.event_record

The encodings list is a class attribute, so a variant run is a subclass
overriding it (the GdeltGrounder table idiom).
"""

import os
import time

import clingo
import clingo.script

from aspplanner.asp_planner import ASPPlanner

from scenario import Scenario

# soundness.lp derives the actionBase/2 name bridge with an embedded
# #script (python) block; the pip clingo wheel gates those behind this
clingo.script.enable_python()



class ASPScenarioGenerator:
    
    ENCODINGS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'encodings')

    # the scenario encodings in dependency order (soundness defines the
    # event-shape predicates the later files read)
    SCENARIO_ENCODINGS = ('scenario-core.lp', 'soundness.lp', 'focus.lp',
                        'plausibility.lp', 'dimensions.lp', 'likelihood.lp')

    # likelihood.lp's floor: a beat whose surprise (-100 * log10 of its
    # smoothed observed share) exceeds this is out — prunes only classes
    # never observed on very heavily observed pairs (share < 1/1000)
    SURPRISE_MAX = 300


    def __init__(self, task, horizon, seed=None):
        """task: a grounded cameo task; its task.gdelt_heat attribute
        (set by GdeltGrounder.ground) becomes the plausibility signal,
        and task.focal — optional, normally absent — PINS the focal
        question. Without a pin every story elects its own question
        (focus.lp) and reports it on Scenario.question.
        seed: sample a different corner of the model space per seed
        (sign-randomized solving); None solves deterministically."""
        self.task = task
        self.horizon = horizon
        self.encodings = list(self.SCENARIO_ENCODINGS)
        self.planner = ASPPlanner(task, 'seq')

        terms = self.planner.encoding_terms()
        if 'scenario-core.lp' in self.encodings:
            # scenario-core replaces the exactly-one-action-per-step rule
            # with an at-most-one choice plus stop mechanics
            terms = [t for t in terms if not self._is_exactly_one_occurs(t)]

        options = ['--models=0']
        # if project:
            # options.append('--project')
        if seed is not None:
            options += ['--sign-def=rnd', f'--seed={seed}', '--rand-freq=0.1']

        self.ctl = clingo.Control(options)
        self.ctl.add('base', [], self.planner.task_facts)
        self.ctl.add('base', [], self._scenario_facts())
        self.ctl.add('base', [], '\n'.join(map(str, terms)))
        for name in self.encodings:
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

    def _scenario_facts(self):
        """The task's scenario attributes as ASP facts: the gdeltGold
        heat signal (plausibility.lp), the compiled event-cost table and
        its floor (likelihood.lp), and, when task.focal is set, an ask/2
        fact pinning the focal question (focus.lp). All optional — a
        task parsed straight from PDDL has none of them."""
        facts = []
        if getattr(self.task, 'gdelt_heat', None):
            facts.append(self.task.gdelt_heat)
        event_costs = Scenario.event_cost_facts(self.task)
        if event_costs:
            facts.append(event_costs)
            facts.append(f'surpriseMax({self.SURPRISE_MAX}).')
        if getattr(self.task, 'focal', None):
            a, b = (str(n).replace('-', '_') for n in self.task.focal)
            facts.append(f'ask(constant("{a}"), constant("{b}")).')
        return '\n'.join(facts)

    def questions(self):
        """The askable questions of this grounding — the focal/2
        election atoms of the grounded program — as PDDL-name pairs."""
        return sorted(tuple(a.arguments[0].string.replace('_', '-')
                            for a in atom.symbol.arguments)
                      for atom in self.ctl.symbolic_atoms.by_signature('focal', 2))

    def sweep(self, k=None, validate=True):
        """Ask every question: up to k scenarios split evenly across the
        grounding's askable questions, one solve call per question. Left
        to a single enumeration the solver fixes the election early and
        answers one question thousands of times (tunnel vision by search
        order); the sweep guarantees every strand gets its share of the
        budget."""
        questions = self.questions()
        if not questions:
            return self.scenarios(k=k, validate=validate)
        per = max(1, k // len(questions)) if k is not None else None
        results = []
        for q in questions:
            results += self.scenarios(k=per, validate=validate, question=q)
        return results

    @staticmethod
    def _question_assumptions(question):
        """The (a, b) pair as an assumption on its election atom."""
        if question is None:
            return []
        a, b = (str(n).replace('-', '_') for n in question)
        return [(clingo.Function('focal', [
            clingo.Function('constant', [clingo.String(a)]),
            clingo.Function('constant', [clingo.String(b)])]), True)]

    def _read(self, model):
        """One model as a Scenario: plan, elected question, penalties,
        behaviour signature."""
        symbols = model.symbols(shown=True)
        plan = self.planner._extract_plan({s for s in symbols
                                           if s.match('occurs', 2)})
        focal = next((s for s in symbols if s.match('focal', 2)), None)
        return Scenario(
            self.task, plan,
            question=(tuple(a.arguments[0].string.replace('_', '-')
                            for a in focal.arguments)
                      if focal is not None else None),
            penalties=[(str(s.arguments[0]), s.arguments[1].number,
                        s.arguments[2].number)
                       for s in symbols if s.match('penalty', 3)],
            signature=(str(s) for s in symbols
                       if s.name.startswith('sig')),
            behaviour=(str(s) for s in symbols
                       if s.match('behaviourClass', 1)))

    def scenarios(self, k=None, validate=True, question=None):
        """Up to k Scenario objects (k=None: every model the enumeration
        yields) from a single solve call. Each carries the model's plan
        (in the original problem's vocabulary, possibly shorter than the
        horizon — the story ended), the question it elected, the
        plausibility penalties, and the behaviour signature, and answers
        narrate() / probability() / score() / end_state().
        question: pin this call to one (a, b) pair from questions() —
        solved under an assumption on the election atom, no regrounding."""
        results = []
        with self.ctl.solve(yield_=True,
                            assumptions=self._question_assumptions(question)) as it:
            for model in it:
                scenario = self._read(model)
                if validate:
                    ok, reason = self.planner.validate(scenario.plan)
                    assert ok, f'ASP model failed UP validation: {reason}'
                results.append(scenario)
                if k is not None and len(results) >= k:
                    break
        return results


class SurpriseMinimizer(ASPScenarioGenerator):
    """The optimizing twin: the same stack plus minimize-surprise.lp,
    a #minimize over the beats' observed-record surprise. NEVER the
    harvest — optimizing likelihood is forecasting and collapses the
    spread of futures onto the most-reported strand — but the right
    tool for the two queries where optimization cannot reduce
    diversity, because the answer's identity is already fixed:

      most_likely(question)   the exact most plausible story of one
                              question (or overall) — the forecast
                              baseline the surprises are measured from
      best_witness(scenario)  the most plausible TELLING of a future
                              the harvest already found: same question,
                              same behaviour signature, minimum
                              surprise — fixes the arbitrary-witness
                              problem of sampled classes
      outlook()               the outcome-first query: every possible
                              stance change ranked by its most
                              plausible realizing story — "who is
                              likely to go to war, who warms up"
    """
    SCENARIO_ENCODINGS = ASPScenarioGenerator.SCENARIO_ENCODINGS + ('minimize-surprise.lp',)

    # the stance-change dimensions outlook() assesses
    OUTCOME_SHAPES = (('sigShift', 4), ('sigNewTie', 2), ('sigCutTie', 2))

    def most_likely(self, question=None, validate=True, budget=None):
        """The single most plausible story answering `question` (or any
        question, when None); None if the question has no sound answer."""
        return self._optimal(self._question_assumptions(question),
                             validate, budget)

    def best_witness(self, scenario, validate=True, budget=None):
        """The most plausible telling of the scenario's (question,
        behaviour class): the full behaviourClass universe is assumed to
        match the scenario's exactly, so the optimum comes from the same
        class. Falls back to the scenario itself."""
        assumptions = self._question_assumptions(scenario.question)
        for atom in self.ctl.symbolic_atoms.by_signature('behaviourClass', 1):
            assumptions.append((atom.symbol,
                                str(atom.symbol) in scenario.behaviour))
        return self._optimal(assumptions, validate, budget) or scenario

    def outlook(self, budget=5.0, validate=True):
        """Who is likely to go to war, who warms up, who decouples —
        probability-first: for every possible stance change (a dyad's
        ladder shift, a trade tie forged or severed) find the most
        plausible FULL-WINDOW story realizing it, and rank the outcomes
        by that story's surprise. Stories are forced to run to the
        horizon (an acted(h) assumption — stop-is-commitment makes that
        force every earlier beat too): equal length keeps the ranking
        fair and the telling practical, instead of the tersest path the
        raw objective would pick. This is the modal-path approximation
        of outcome likelihood (the probability of the best path, not the
        sum over all paths). Outcomes with no sound story within
        `budget` seconds are dropped.
        Returns [(outcome_symbol, scenario)] sorted most likely first;
        each scenario carries its total solver-side .surprise."""
        full_window = (clingo.Function('acted', [clingo.Number(self.horizon)]),
                       True)
        results = []
        for name, arity in self.OUTCOME_SHAPES:
            for atom in self.ctl.symbolic_atoms.by_signature(name, arity):
                s = self._optimal([(atom.symbol, True), full_window],
                                  validate, budget)
                if s is not None:
                    results.append((atom.symbol, s))
        return sorted(results, key=lambda pair: pair[1].surprise)

    def _optimal(self, assumptions, validate, budget=None):
        """Best model under the objective; anytime when budgeted — the
        best model found within `budget` seconds stands in for the
        optimum."""
        best = None
        deadline = time.monotonic() + budget if budget is not None else None
        with self.ctl.solve(yield_=True, async_=True,
                            assumptions=assumptions) as handle:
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
                best = self._read(model)
                best.surprise = model.cost[0] if model.cost else 0
                if model.optimality_proven:
                    break
        if best is not None and validate:
            ok, reason = self.planner.validate(best.plan)
            assert ok, f'ASP model failed UP validation: {reason}'
        return best