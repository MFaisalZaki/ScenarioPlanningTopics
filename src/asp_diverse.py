"""Diverse futures via clingo's #project directive.

The behaviour space lives entirely in src/encodings/*.lp: signature.lp
derives the sigStatus/sigArc atoms and declares `#project` over them, so a
single solver call enumerates one model per distinct behaviour class — no
forbid loop, no re-grounding between futures. This driver only compiles
the task (ASPPlanner main, multi-shot encoding), loads the encoding files,
and reads plans + signatures off the models. Plans come back in the
original problem's vocabulary and are checked by UP's validator.

Enumeration semantics: without plausibility, `--project --models=0` yields
one arbitrary representative per class (coverage-first). With plausibility
(plausibility.lp + realism.lp weak constraints loaded), `plans()` keeps
the historical `--opt-mode=optN` semantics — the *plausible frontier*:
classes whose best representative costs more than the optimum are not
enumerated. `priced_plans()` replaces that exclusion with tiers: classes
are enumerated in widening cost bands around the stratum optimum
('likely' == optimal, then 'possible', then 'tail risk'), each returned
class is priced exactly by its own optimal telling (the MaxSMT semantics),
and k representatives are drawn across the tiers. The class space beyond
the last band stays unexplored by design — full coverage is unbounded on
grounded worlds.
"""

import math
import os
from collections import Counter

import clingo
from clingo.script import enable_python
enable_python()   # the #script (python) block in signature.lp needs this

from aspplanner.asp_planner import ASPPlanner

ENC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'encodings')
ENCODINGS = ('signature.lp', 'shape.lp', 'strata.lp')


class ASPDiversePlanner:
    # cost distance from the stratum optimum that bounds each tier:
    # 'likely' is the optimum itself, 'possible' adds up to one moderate
    # implausibility (weights 1-4), 'tail risk' up to a grave one (e.g.
    # major-major deterrence at 8, or a stack). Beyond the last band the
    # class space stays unexplored.
    BANDS = (('likely', 0), ('possible', 4), ('tail risk', 12))

    def __init__(self, task, horizon, stratum=None, plausibility=True,
                 encodings=ENCODINGS, extra_facts=None):
        self.task = task
        self.plausibility = plausibility
        self.planner = ASPPlanner(task, 'seq')

        args = ['-c', f'horizon={horizon}',
                '-c', f'stratum={(stratum or "none").replace("-", "_")}',
                '--project', '--models=0']
        if plausibility:
            args += ['--opt-mode=optN']
        self.ctl = clingo.Control(args)

        extra = list(encodings) + (
            ['plausibility.lp', 'realism.lp'] if plausibility else [])
        self._grounded_bounds = set()   # band(b) parts grounded so far
        if extra_facts:
            self.ctl.add('base', [], extra_facts)
        # The sequential encoding is multi-shot (#program base/step(t)/
        # check(t)); ground base + step(1..h) + check(h) in one joint call.
        # The behaviour-space encodings still speak the flat time(T)/horizon
        # model, so shim time/1 in (the horizon constant on the command line
        # only applies to them).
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
        """Up to k futures (k=None: every future the enumeration yields —
        complete on toy-scale worlds, unbounded on grounded coverage),
        one per behaviour class, from a single solve call. Returns
        [(plan, signature, cost)]; fewer than k means the stratum's
        behaviour space (or its plausible frontier) is smaller than k."""
        results = []
        with self.ctl.solve(yield_=True) as it:
            for model in it:
                if self.plausibility and not model.optimality_proven:
                    continue    # improving candidates precede the optimum
                symbols = set(model.symbols(shown=True))
                plan = self.planner._extract_plan(symbols)
                ok, reason = self.planner.validate(plan)
                assert ok, f'ASP model failed UP validation: {reason}'
                signature = frozenset(str(s) for s in symbols
                                      if s.name in ('sigStatus', 'sigArc'))
                results.append((plan, signature, list(model.cost)))
                if k is not None and len(results) >= k:
                    break
        return results

    # ------------------------------------------------------------------
    # Tiered enumeration (MaxSMT semantics without frontier exclusion)
    # ------------------------------------------------------------------

    def _sig_universe(self):
        """Every ground signature atom the program admits — the assumable
        universe for pinning one behaviour class."""
        return [a.symbol
                for name, arity in (('sigStatus', 3), ('sigArc', 1))
                for a in self.ctl.symbolic_atoms.by_signature(name, arity)]

    def _set_bound(self, bound, active):
        """Toggle the hard cost ceiling `:- cost > bound` (grounding the
        band(bound) part on first use). Only ever one bound active."""
        if bound not in self._grounded_bounds:
            self.ctl.ground([('band', [clingo.Number(bound)])])
            self._grounded_bounds.add(bound)
        self.ctl.assign_external(
            clingo.Function('activeBound', [clingo.Number(bound)]), active)

    def _timed_solve(self, on_model, timeout, assumptions=None):
        """One solve call under a wall-clock budget: models stream to
        on_model (returning False cancels, e.g. a collection cap); the
        search is cancelled at the deadline. Returns True when the solve
        ran to completion (exhaustion/optimality proven), False when the
        budget cut it short — on big groundings proving 'no further class
        under this cost ceiling' can dwarf finding the classes."""
        with self.ctl.solve(on_model=on_model, assumptions=assumptions or [],
                            async_=True) as handle:
            finished = handle.wait(timeout)
            if not finished:
                handle.cancel()
            handle.get()
        return finished

    def priced_plans(self, k, per_band_cap=500, band_timeout=10.0,
                     price_timeout=20.0):
        """Up to k futures drawn across plausibility tiers — or, with
        k=None, EVERY discovered class: the full projected behaviour
        space within the tier bands, one future per class. In all-mode
        each class's future is its banded witness (kept from enumeration,
        so no extra solves): the tier is exact as usual, and the reported
        cost is the witness telling's penalty sum — bounded by the tier's
        ceiling, but an upper bound on the class's own optimum rather
        than the proven minimum that k-selection buys with its per-class
        pricing solves.

        Three enumeration passes behind widening HARD cost ceilings around
        the stratum optimum (the band(b) part of plausibility.lp — clasp's
        own --opt-mode=enum bound is unreliable under --project) assign
        each class the tier of the band it first appears in: earlier bands
        are exhaustive modulo truncation, so first appearance means the
        class's own optimal cost falls in that band. The k selected
        classes (quota: half likely, a quarter possible, the rest tail
        risk; backfilled in that order) are then re-solved with their
        signature fixed as assumptions, which yields the class's exact
        minimal cost AND its most plausible telling as the representative
        plan. When that pricing solve proves the minimum (and the stratum
        optimum itself was proven), the returned tier is re-derived from
        the exact cost: under band truncation a class can first APPEAR in
        a later band than its own optimum warrants (the earlier pass was
        cut before reaching it), and the proven cost is the stronger
        fact. Untruncated runs are unaffected — first-appearance and
        exact-cost tiers coincide there by construction.

        Every solve phase runs under a wall-clock budget: on big grounded
        worlds, PROVING a band exhausted (or an optimum optimal) can dwarf
        finding its members, so band passes are cut at band_timeout
        seconds (or per_band_cap fresh classes) and optimization solves at
        price_timeout. Small worlds finish inside the budgets and get
        exact results. All truncation is surfaced in stats: 'truncated'
        bands hold at least the reported classes, an unproven
        'cost_min_proven' means cmin is the best cost found (a sound but
        possibly wide anchor — the likely band can only over-collect),
        and 'pricing_timeouts' counts classes whose reported cost is the
        best found rather than proven minimal.

        Returns ([(plan, signature, cost, tier)], stats).
        """
        assert self.plausibility, 'priced_plans needs the penalty layer'
        solve_cfg = self.ctl.configuration.solve
        original_opt_mode = solve_cfg.opt_mode
        original_project = solve_cfg.project
        active_bound = None
        pricing_timeouts = 0
        try:
            # stratum optimum. Optimization solves run projection-free:
            # under --project a class is ONE projected model, so clasp
            # reports the first witness's cost instead of the class
            # minimum (the "may depend on enumeration order" caveat).
            solve_cfg.opt_mode = 'opt'
            solve_cfg.project = 'no'
            costs = []
            def keep_cost(model):
                costs.append(list(model.cost))
                return True
            cmin_proven = self._timed_solve(keep_cost, price_timeout)
            if not costs:
                return [], {'classes': 0, 'cost_min': None,
                            'cost_min_proven': cmin_proven,
                            'tier_sizes': {}, 'truncated': [],
                            'pricing_timeouts': 0}
            cmin = costs[-1][0] if costs[-1] else 0

            # banded enumeration: tier == the band a class first appears in.
            # In all-mode the witness model is kept per class — it becomes
            # the class's returned future, so no pricing solves are needed.
            keep_witness = k is None
            solve_cfg.opt_mode = 'ignore'
            solve_cfg.project = original_project
            seen, classes, truncated = set(), [], []
            for tier, gap in self.BANDS:
                self._set_bound(cmin + gap, True)
                active_bound = cmin + gap
                state = {'fresh': 0}
                def collect(model, tier=tier, state=state):
                    symbols = set(model.symbols(shown=True))
                    sig = frozenset(s for s in symbols
                                    if s.name in ('sigStatus', 'sigArc'))
                    if sig in seen:
                        return True
                    seen.add(sig)
                    cls = {'sig': sig, 'tier': tier}
                    if keep_witness:
                        cls['syms'] = symbols
                    classes.append(cls)
                    state['fresh'] += 1
                    if state['fresh'] >= per_band_cap:
                        truncated.append(tier)
                        return False   # cap hit: cancel this band's search
                    return True
                exhausted = self._timed_solve(collect, band_timeout)
                if not exhausted and tier not in truncated:
                    truncated.append(tier)
                self._set_bound(cmin + gap, False)
                active_bound = None

            if k is None:
                # all-mode: every class, told by its banded witness. The
                # witness cost is the sum of its penalty atoms (penalty/2
                # is #shown for exactly this).
                results = []
                for cls in classes:
                    plan = self.planner._extract_plan(cls['syms'])
                    ok, reason = self.planner.validate(plan)
                    assert ok, f'ASP model failed UP validation: {reason}'
                    cost = [sum(s.arguments[1].number for s in cls['syms']
                                if s.name == 'penalty')]
                    results.append((plan,
                                    frozenset(str(s) for s in cls['sig']),
                                    cost, cls['tier']))
            else:
                # selection: quotas by tier, backfilled likely -> tail
                order = [t for t, _ in self.BANDS]
                by_tier = {t: [c for c in classes if c['tier'] == t]
                           for t in order}
                quotas = {'likely': math.ceil(k / 2),
                          'possible': math.ceil(k / 4),
                          'tail risk': k}
                selected = []
                for tier in order:
                    take = min(quotas[tier], k - len(selected))
                    selected += by_tier[tier][:take]
                for tier in order:
                    for c in by_tier[tier]:
                        if len(selected) >= k:
                            break
                        if c not in selected:
                            selected.append(c)

                # exact pricing + most plausible telling per selected class
                # (projection-free again: optimize over the class's
                # witnesses)
                universe = self._sig_universe()
                solve_cfg.opt_mode = 'opt'
                solve_cfg.project = 'no'
                results = []
                for cls in selected:
                    assumptions = [(atom, atom in cls['sig'])
                                   for atom in universe]
                    found = []
                    def keep(model):
                        found.append((set(model.symbols(shown=True)),
                                      list(model.cost)))
                        return True
                    proven = self._timed_solve(keep, price_timeout,
                                               assumptions)
                    if not proven:
                        pricing_timeouts += 1
                    if not found:
                        continue   # budget elapsed before the first witness
                    symbols, cost = found[-1]
                    plan = self.planner._extract_plan(symbols)
                    ok, reason = self.planner.validate(plan)
                    assert ok, f'ASP model failed UP validation: {reason}'
                    tier = cls['tier']
                    if proven and cmin_proven:
                        # the exact cost outranks the banded first
                        # appearance (see docstring: truncation can defer
                        # a class past its own band)
                        gap = (cost[0] if cost else 0) - cmin
                        tier = next((t for t, b in self.BANDS if gap <= b),
                                    self.BANDS[-1][0])
                    results.append((plan,
                                    frozenset(str(s) for s in cls['sig']),
                                    cost, tier))
        finally:
            solve_cfg.opt_mode = original_opt_mode
            solve_cfg.project = original_project
            if active_bound is not None:
                self._set_bound(active_bound, False)

        stats = {'classes': len(classes), 'cost_min': cmin,
                 'cost_min_proven': cmin_proven,
                 'tier_sizes': dict(Counter(c['tier'] for c in classes)),
                 'truncated': truncated,
                 'pricing_timeouts': pricing_timeouts}
        return results, stats
