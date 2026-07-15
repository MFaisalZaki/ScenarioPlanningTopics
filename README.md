# ASP approach — diverse geopolitical scenario generation

Answer Set Programming port of the
[fbi-approach](../fbi-approach) pipeline: clingo (via
[ASPPlanner](https://github.com/MFaisalZaki/ASPPlanner)) replaces the
SMT-based FBI planner as the diverse-planning engine. The world model
(cameo-v7), GDELT grounding, narration, and backtesting layers carry over.

**Status: the behaviour space runs on ASP, enumerated via `#project`.**
Phases 1–3 of [PLAN.md](PLAN.md) are implemented: numeric fluents
(ASPPlanner `numeric-fluents` branch, also on GitHub), the behaviour
signature (`StatesStatus` + `EventArcs`), scenario shape (no-vacuous
steps, causal justification), absolute + delta severity strata, and the
plausibility layer as weak constraints — all self-contained in
`src/encodings/*.lp`. Diversity is solver-native: `#project` on the
signature atoms enumerates one model per behaviour class in a single
solve call per stratum (no forbid loop), and `class_count()` reports the
exact number of possible classes. Plans come back in the original PDDL
vocabulary and are UP-validator-checked. A full 8-future portfolio on the
6-country GDELT-grounded world takes ~9s (SMT stack: ~80s) — see
[benchmarks/RESULTS.md](benchmarks/RESULTS.md).

Not yet ported: narration/briefs, GDELT grounding (reused from
fbi-approach by copy when Phase 4 lands), the BDC parity referee, and the
`#project` class-counting diagnostics.

## Run

```sh
./setup.sh                                   # venv + ASPPlanner@numeric-fluents + pytest
./venv/bin/python -m pytest tests/ -q       # 11 tests: numerics + behaviour space
./venv/bin/python benchmarks/bench_numeric.py
```

```python
from asp_diverse import ASPDiversePlanner    # src/ on sys.path
planner = ASPDiversePlanner(task, horizon=10, stratum='new-war')
futures = planner.plans(2)                   # [(plan, signature, cost)]
n = planner.class_count()                    # "2 of n possible futures"
```

