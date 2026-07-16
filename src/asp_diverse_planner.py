"""Enumerate plans for a task over a fixed horizon.

A thin driver over ASPPlanner's multi-shot sequential encoding: compile
the task, ground base + step(1..h) + check(h) in one joint call, and
read plans off the models. Plans come back in the original problem's
vocabulary and are checked by UP's validator.

NOTE: with no behaviour-space encoding loaded there is no equivalence
relation over plans — every distinct action sequence is its own model,
including reorderings of the same story — so enumeration is raw and
combinatorial; cap it with k. The projection-based diversity layer
(#project over a signature of the futures) is being rethought and will
come back as .lp encodings loaded on top of this driver.
"""

import clingo

from aspplanner.asp_planner import ASPPlanner


class ASPDiversePlanner:

    def __init__(self, task, horizon):
        self.task = task
        self.planner = ASPPlanner(task, 'seq')
        self.ctl = clingo.Control(['--models=0'])
        self.ctl.add('base', [], self.planner.task_facts)
        self.ctl.load(self.planner.encoding_path)
        parts = [('base', []), ('check', [clingo.Number(horizon)])]
        parts += [('step', [clingo.Number(t)]) for t in range(1, horizon + 1)]
        self.ctl.ground(parts)
        self.ctl.assign_external(clingo.Function('query', [clingo.Number(horizon)]), True)

    def plans(self, k=None):
        """Up to k validated plans (k=None: every model the enumeration
        yields), from a single solve call."""
        results = []
        with self.ctl.solve(yield_=True) as it:
            for model in it:
                plan = self.planner._extract_plan(set(model.symbols(shown=True)))
                ok, reason = self.planner.validate(plan)
                assert ok, f'ASP model failed UP validation: {reason}'
                results.append(plan)
                if k is not None and len(results) >= k:
                    break
        return results
