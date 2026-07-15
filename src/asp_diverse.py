"""Diverse futures via clingo's #project directive.

The behaviour space lives entirely in src/encodings/*.lp: signature.lp
derives the sigStatus/sigArc atoms and declares `#project` over them, so a
single solver call enumerates one model per distinct behaviour class — no
forbid loop, no re-grounding between futures. This driver only compiles
the task (ASPPlanner, numeric-fluents branch), loads the encoding files,
and reads plans + signatures off the models. Plans come back in the
original problem's vocabulary and are checked by UP's validator.

Enumeration semantics: without plausibility, `--project --models=0` yields
one arbitrary representative per class (coverage-first). With plausibility
(weak constraints loaded), `--opt-mode=optN` restricts enumeration to the
globally optimal models modulo projection — the *plausible frontier*:
classes whose best representative costs more than the optimum are not
enumerated. That is a deliberate departure from the forbid-loop/MaxSMT
semantics (every class, priced by its own optimum); run with
plausibility=False when full class coverage matters more than plausible
selection.
"""

import os

import clingo
from clingo.script import enable_python
enable_python()   # the #script (python) block in signature.lp needs this

from aspplanner.asp_planner import ASPPlanner

try:
    from aspplanner.utilities import validate   # legacy aspplanner
except ImportError:
    validate = None   # refactored aspplanner: validation lives on the planner

ENC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'encodings')
ENCODINGS = ('signature.lp', 'shape.lp', 'strata.lp')


class ASPDiversePlanner:
    def __init__(self, task, horizon, stratum=None, plausibility=True,
                 encodings=ENCODINGS):
        self.task = task
        self.plausibility = plausibility
        self.planner = ASPPlanner(task, 'seq')

        args = ['-c', f'horizon={horizon}',
                '-c', f'stratum={(stratum or "none").replace("-", "_")}',
                '--project', '--models=0']
        if plausibility:
            args += ['--opt-mode=optN']
        self.ctl = clingo.Control(args)

        extra = list(encodings) + (['plausibility.lp'] if plausibility else [])
        if hasattr(self.planner, 'task_facts'):
            # Refactored aspplanner: the sequential encoding is multi-shot
            # (#program base/step(t)/check(t)); ground base + step(1..h) +
            # check(h) in one joint call. The behaviour-space encodings still
            # speak the flat time(T)/horizon model, so shim time/1 in (the
            # horizon constant on the command line only applies to them).
            self.ctl.add('base', [], self.planner.task_facts)
            self.ctl.add('base', [], f'time(0..{horizon}).')
            self.ctl.load(self.planner.encoding_path)
            for enc in extra:
                self.ctl.load(os.path.join(ENC_DIR, enc))
            parts = [('base', []), ('check', [clingo.Number(horizon)])]
            parts += [('step', [clingo.Number(t)]) for t in range(1, horizon + 1)]
            self.ctl.ground(parts)
            self.ctl.assign_external(
                clingo.Function('query', [clingo.Number(horizon)]), True)
        else:
            # Legacy aspplanner (numeric-fluents branch): flat single-shot
            # encoding driven by the horizon constant.
            base = '\n'.join(set.union(self.planner.base_formula,
                                       *self.planner.task.asp_encoding_str.values()))
            self.ctl.add('base', [], base)
            for enc in extra:
                self.ctl.load(os.path.join(ENC_DIR, enc))
            self.ctl.ground([('base', [])])

    def class_count(self):
        """Exact number of behaviour classes in this stratum (of
        plausible-frontier classes when plausibility is on): one counting
        solve over the projection, no plan extraction. This is the
        'generated k of N possible futures' diagnostic the SMT stack
        cannot compute."""
        count = 0
        with self.ctl.solve(yield_=True) as it:
            for model in it:
                if self.plausibility and not model.optimality_proven:
                    continue
                count += 1
        return count

    def plans(self, k):
        """Up to k futures, one per behaviour class, from a single solve
        call. Returns [(plan, signature, cost)]; fewer than k means the
        stratum's behaviour space (or its plausible frontier) is smaller
        than k."""
        results = []
        with self.ctl.solve(yield_=True) as it:
            for model in it:
                if self.plausibility and not model.optimality_proven:
                    continue    # improving candidates precede the optimum
                symbols = set(model.symbols(shown=True))
                plan = self.planner._extract_plan(symbols)
                if validate is None:
                    ok, reason = self.planner.validate(plan)
                else:
                    ok, reason = validate(self.task, plan)
                assert ok, f'ASP model failed UP validation: {reason}'
                signature = frozenset(str(s) for s in symbols
                                      if s.name in ('sigStatus', 'sigArc'))
                results.append((plan, signature, list(model.cost)))
                if len(results) >= k:
                    break
        return results
