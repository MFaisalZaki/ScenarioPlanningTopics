# Numeric-fluents encoding — benchmark results (2026-07-15)

Machine: local dev (Darwin). ASPPlanner `numeric-fluents` @ `2a94e23`
(lifted encoding, gringo grounds natively). Horizon-mode problems (empty
goal): a solve = fill the horizon with a legal event sequence.
Reproduce: `./venv/bin/python benchmarks/bench_numeric.py`.

## ASP (this stack) — bare planning, no behaviour dimensions yet

| problem | compile | ground h=12 | solve h=12 | atoms / rules h=12 | end-to-end plan() h=12¹ |
|---|---|---|---|---|---|
| toy (3 countries) | 0.10s | 0.07s | 0.03s | 15k / 135k | **0.26s** |
| grounded (6 countries) | 0.61s | 0.41s | 0.21s | 75k / 622k | **1.55s** |

¹ includes UP parse-independent compile, ground, solve, plan extraction and
UP-validator check.

Horizon scaling (grounded, 6 countries): ground 0.21→0.28→0.41s and solve
0.02→0.07→0.21s over h=4→8→12; rules grow ~linearly per step. Nothing is
close to blowing up at the web app's h=12 cap.

## SMT reference (fbi-approach, same problems, horizon 12)

Measured with the full production dims — diversity signature + EventArcs +
ScenarioShape (full-horizon, no-vacuous, justification) + severity stratum +
MaxSMT plausibility — so it answers a much richer query per future:

| problem | encode | first future |
|---|---|---|
| toy, stratum `war` | 4.49s | 0.15s |
| grounded, stratum `new-war` | 36.93s | 0.94s |

## Reading

- Time-to-first-valid-future: ASP is ~18× (toy) and ~24× (grounded) faster
  today — but the comparison is NOT apples-to-apples until Phase 2/3 add
  the behaviour space and weak constraints to the ASP side.
- The structural point survives the caveat: the SMT stack's dominant cost
  is the *encode* step (37s on the grounded problem, paid once per
  stratum), whose ASP counterpart (compile + ground, ~1s) is ~35× cheaper.
  Phase 2's constraints add ground/solve work, not encode work, and the
  FBI forbid loop reuses one grounded program per stratum via multi-shot.
- clasp search is not the bottleneck anywhere yet (≤0.21s); grounding is,
  and it scales smoothly with horizon.
- Re-measure after Phase 2 (signature + shape + strata in the program) and
  Phase 3 (weak constraints): those are the numbers that decide the SMT vs
  ASP question. Track them in this file.

# Phase 2/3 update — full behaviour space (2026-07-15, same day)

With ALL encodings active (signature + arcs + shape incl. justification +
strata + plausibility weak constraints) and the forbid loop on clingo
multi-shot, so now apples-to-apples with the SMT stack:

| run | ASP | SMT (same pipeline stage) |
|---|---|---|
| toy, war stratum, h=8, 3 futures | 0.4s | ~4.6s (encode + 1 future) |
| 6-country grounded, one stratum, h=8, setup + 2 futures | 1.2s + 0.9s | 36.9s encode + 0.9s/future |
| **6-country grounded, FULL portfolio: 4 delta strata × 2 futures, h=10** | **11.9s** | **~80s** (README figure) |

- The per-stratum cost split confirms the structural prediction: what costs
  the SMT stack a 37s re-encode per stratum costs ASP ~1.2s of
  compile+ground. The forbid loop itself is cheap (~1.5s per additional
  future on the grounded problem, optimization included).
- Exhaustion behaves: a deliberately tiny space (mini-gate, new-war, h=2)
  terminates at 7 classes.
- Penalty plumbing verified end-to-end: a forced broke-economy sanction
  prices at exactly its weight ([2]); unforced, penalized trajectories lose
  their class to zero-cost classmates — which is the intended MaxSMT
  semantics, not a gap.

# cameo-v8 + spread selection (2026-07-16)

The de-escalation package (demobilize / recover / lift-sanctions, two of
them signature arcs) and spread-maximizing selection landed together:

| measurement | v7 | v8 |
|---|---|---|
| toy war stratum, h=8, class count (`-k all`) | 339 | 600 (+77%) |
| backtest 2026-07-08+6d move coverage | 1/6 | **4/6** |

- The class inflation is the two new arcs (demobilize, lift_sanctions)
  splitting de-escalation stories that v7 collapsed — priced in
  deliberately: they are analyst-salient distinctions, and `resolution`
  briefs now tell stand-down / sanctions-relief / rebuilding stories
  that v7 structurally could not.
- The move-coverage jump is spread selection (farthest-point on
  signature distance inside each tier's quota) replacing enumeration
  order: same k, same strata, same window — the portfolio just stops
  spending slots on near-identical tellings of one theater.
- Solve cost: the toy `-k all` war enumeration grew with the space
  (~12s -> ~25s); per-stratum grounded runs stay inside the existing
  band budgets.

# Projection update (2026-07-15, same day)

The forbid loop was replaced by clingo's native `#project` enumeration
(user decision), with the whole behaviour space now self-contained in the
`.lp` files. Same 8-future portfolio, 6-country grounded world, h=10:

| driver | total |
|---|---|
| forbid loop (multi-shot, per-class re-ground) | 11.9s |
| **`#project` (one solve call per stratum)** | **8.8s** |

- Equivalence check: on the mini-gate new-war space the projection count
  is exactly the 7 classes the forbid loop exhausted at (pinned by
  `test_class_count_matches_forbid_loop_exhaustion`).
- New for free: `class_count()` — exact behaviour-class counts per
  stratum from a counting solve, enabling "generated k of N possible
  futures" reporting the SMT stack cannot do.
- Semantics note: with plausibility on, `--opt-mode=optN` + projection
  enumerates the *plausible frontier* (globally optimal models modulo the
  signature), not every class priced by its own optimum as the forbid
  loop did. With plausibility off, coverage is complete.
