# ASP approach — diverse geopolitical scenario generation

Answer Set Programming port of the
[fbi-approach](../fbi-approach) pipeline: clingo (via
[ASPPlanner](https://github.com/MFaisalZaki/ASPPlanner)) replaces the
SMT-based FBI planner as the diverse-planning engine. The world model
(cameo-v7), GDELT grounding, narration, and backtesting layers carry over.

بالعربية: شرح كامل لفكرة المشروع وكل ملفات التشفير في
[EXPLANATION.ar.md](EXPLANATION.ar.md).

**Status: the behaviour space runs on ASP, enumerated via `#project`.**
Phases 1–3 of [PLAN.md](PLAN.md) are implemented: numeric fluents
(merged into ASPPlanner `main`, multi-shot encoding), the behaviour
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

Realism is priced, not just narrated: `src/encodings/realism.lp` charges
war events for the diplomatic distance covered (cold-start gradient),
status-quo initiators, great-power-vs-great-power deterrence, severed
trade ties, and GDELT-warm dyads (`gdeltGold/3` facts injected from the
grounding's statistics sidecar). Generation defaults to *plausibility
tiers* instead of frontier exclusion: classes are enumerated in widening
hard-bounded cost bands around the stratum optimum (likely / possible /
tail risk — the MaxSMT per-class-optimum semantics), each returned class
is priced exactly and told by its most plausible representative, and the
briefs are stamped with the tier. `-k all` returns the projection-complete
space instead of a selection — EVERY discovered behaviour class within
the tier bands, one validated future per class, priced by its banded
witness (no extra solves). `--frontier` restores the historical optN
semantics; `--no-plausibility` gives unpriced full coverage.

GDELT grounding and narration are ported (`src/gdelt_grounding.py`,
`src/narrate.py`, `src/scenario.py`, copied verbatim from fbi-approach):
`src/generate.py --gdelt <countries>` re-grounds
`cameo-v7/problem-real.pddl` from live event data before planning, and
every run replays its futures through UP's simulator and writes analyst
briefs (headline, setting, per-event prose, landing state, watch lines)
to `src/briefs.md` plus raw records to `src/scenarios.json`.
Not yet ported: the backtest harness and the BDC parity referee.

## Run

```sh
./setup.sh                                   # venv + ASPPlanner (GitHub main) + pytest
./venv/bin/python -m pytest tests/ -q       # numerics + behaviour space
./venv/bin/python benchmarks/bench_numeric.py
./venv/bin/python src/generate.py --help    # scenario generation CLI
./venv/bin/python src/generate.py --real --portfolio --horizon 10 -k 2
./venv/bin/python src/generate.py --gdelt USA CHN RUS UKR POL BLR --portfolio
```

Or from VSCode: **Run and Debug** (F5) has launch configs for the toy
world, the full 6-country portfolio, a live gdelt-grounded run, a fully
prompted custom run, and the test suite (`.vscode/launch.json`).

```python
from asp_diverse import ASPDiversePlanner    # src/ on sys.path
planner = ASPDiversePlanner(task, horizon=10, stratum='new-war')
futures = planner.plans(2)                   # [(plan, signature, cost)]
n = planner.class_count()                    # "2 of n possible futures"
```

