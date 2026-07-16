# ASP approach — implementation plan

Port of the fbi-approach scenario-generation pipeline to Answer Set
Programming: clingo (via [ASPPlanner](https://github.com/MFaisalZaki/ASPPlanner))
replaces pyBehaviourPlanningSMT + z3 as the diverse-planning engine. The
planner-agnostic layers — the cameo-v7 domain, GDELT grounding, narration,
Scenario/Portfolio, backtesting, the calibration ledger — carry over.

Status: **plan, not yet implemented.** Written 2026-07-15 after reviewing
ASPPlanner (commit `1e425a5` + local uncommitted derived-predicate work),
the July-6 `asp-approach-local` sandbox, and
[BehaviourDiversityCounter](https://github.com/MFaisalZaki/BehaviourDiversityCounter)
(commit `3d4fad8`; behaviour-inference ideas folded in as §3 per user
request).

## 1. Feasibility verdict

Yes — with one critical gap and one semantic subtlety.

**What maps naturally (often better than SMT):**

| fbi-approach concept | ASP counterpart |
|---|---|
| FBI forbid loop (z3 incremental) | clingo multi-shot: solve → extract signature → `ctl.add` an integrity constraint forbidding the class → ground the new part → re-solve. One solver instance per stratum, no re-encoding per forbid. |
| MaxSMT soft penalties (`fbi_ext.py`) | `#minimize { W,ID : penalty(ID,W) }` weak constraints — native, declarative, inspectable as `.lp` text. |
| `StatesStatus` + `EventArcs` signature | Derived signature atoms in the encoding: `sig_status(Dyad, Level) :- holds(..., horizon)`, `sig_arc(Class) :- occurs(...)`. The forbid constraint is a conjunction over exactly these atoms. |
| `ScenarioShape.full_horizon` | Free: the sequential-horizon encoding's `1 {occurs(A,T) : action(A)} 1` forces an action at every step — there is no no-op. |
| `no_vacuous_steps`, `justified("outcome")` | Constraint fragments over `holds`/`caused`/`precondition` atoms (`shape.lp`). Justification is the subtlest port — see risks. |
| Severity strata (absolute + delta) | Hard integrity constraints over final-state atoms, one solve per stratum. Delta strata take the initial ladder level per dyad as facts computed Python-side (port of `pick_strata`). |
| Horizon mode (empty goal) | Trivial: no `goal(...)` facts → the goal check is vacuous; fix `-c horizon=N`. |
| Plan extraction / validation | ASPPlanner already parses `occurs/2` back to lifted UP `SequentialPlan`s and validates with UP's validator — so `Scenario`, `Portfolio`, `narrate.py`, `backtest.py` are reusable as-is. |

**Bonus unlocked by ASP (not available in the SMT stack):** clingo's
`#project` directive + `--project` enumerates one representative per
projected-atom class *natively* — a single solve call yields the whole
diverse portfolio. The `asp-approach-local/src/sandbox/projector.lp`
experiment already demonstrates this on a toy domain, including
explain-or-discard observation handling — i.e. the seed of the
**plan-recognition grounding** that is roadmap item (i) in COSMOS-REPORT §8.
ASP is arguably the natural home for that future work, which is the
strongest research argument for this port.

## 2. The critical gap: numeric fluents

**ASPPlanner cannot currently compile the `(economy ?c)` strand.**
`supported_kind` advertises INT_FLUENTS / increase / decrease, but:

- `parseexpr` in `aspplanner/compilers/asp_facts.py` handles only fluents,
  bool constants, not/and/or, and equality — an arithmetic precondition like
  cameo-v7's deterrence gate `(> (economy ?a) (+ (economy ?d) 1))` raises
  `TypeError("Unsupported thing")`.
- `sequential-horizon.lp` has no arithmetic: `holds(Var, Value, T)` is
  matched by exact value, and increase/decrease effects have no rules.
- The compilation pipeline grounds with `fast-downward-reachability-grounder`
  unconditionally (`asp_encoder.py` `_compile`), which does not accept
  numeric tasks — the same limitation that forced the SMT library onto UP's
  grounder for cameo-v5+.

This is why the July-6 sandbox used a **boolean** cameo-toy (no
`:functions`). Closing this gap is the critical path (Phase 1).

**Chosen strategy (recommended): extend ASPPlanner with bounded-int fluents.**
Economy values live in a tiny range (grounded ladder tops out at 10; wars
can drive it negative — clamp at, say, −5..15), and bounded integers are
ASP's bread and butter:

- facts: `numVariable(econ(C))`, `numRange(-5..15)`;
- state: reuse `holds(Var, value(Var, V), T)` with integer `V`; inertia
  rules already work value-based;
- effects: `caused(Var, value(Var, V-K), T) :- occurs(A,T),
  numDecrease(A, Var, K), holds(Var, value(Var, V), T-1).` (increase dual);
- preconditions: compile each comparison to a fact
  `numPrecond(A, cmp, LhsVar, Offset, RhsVar)` checked by one generic rule;
- pipeline: branch to UP's grounder (`up_grounder`) when the task kind has
  numerics, mirroring the SMT library's own split; keep FD reachability for
  boolean tasks.

Alternatives considered and rejected: (b) precompiling economy into
multi-valued "level objects" with static successor tables at the UP level —
zero planner changes but bloats the domain and buries the deterrence
arithmetic in tables; (c) clingo-dl theory atoms — overkill for a 20-value
range. Option (a) is upstream-able to ASPPlanner (your repo, and the
feature is already claimed in `supported_kind`), benefiting every future
consumer.

## 3. Behaviour inference: BehaviourDiversityCounter ideas

[BehaviourDiversityCounter](https://github.com/MFaisalZaki/BehaviourDiversityCounter)
(BDC) infers a plan's behaviour *post hoc* — simulate the plan with UP's
`SequentialSimulator`, extract one token per feature dimension, join them
into a behaviour string — and adds per-dimension domain-size estimation,
behaviour distances, and spread-maximizing plan selection. Three uses here:

**(a) The parity harness (Phase 2) — BDC as the referee.** Because BDC
infers behaviour from simulated trajectories, it is planner-agnostic: run
the *same* feature extractors over the SMT portfolio and the ASP portfolio
and compare class coverage. It also gives an in-solver-vs-post-hoc
invariant: every future's ASP signature atoms (`sig_status`, `sig_arc`,
`sig_econ`) must agree with BDC's inference of the same plan — any mismatch
is an encoding bug (this is exactly the class of silent corruption the
plan-key incident produced in the SMT stack). Consumed as a pip dependency;
a thin `src/behaviour_infer.py` adapter maps cameo dimensions onto BDC
features.

**(b) New behaviour dimensions for the ASP signature.** Direct ports of BDC
features into `signature.lp`:

- **Boxed economy finals** (BDC's `fn` feature: discretize a numeric
  function's final value into `(min, max, delta)` boxes) — the strongest
  candidate. The current signature ignores the economy strand entirely; a
  3-box discretization per country (collapsed `< 2` — below the war floor /
  strained / intact) makes "the war burned Russia out" vs "Russia ended
  intact" *different futures by construction* at a cost of only
  |countries| × 3 signature atoms. In ASP:
  `sig_econ(C, Box) :- holds(econ(C), value(_, V), horizon), box(Box, Lo, Hi), Lo <= V, V < Hi.`
  Requires Phase 1 (numerics) first. Recommended **on by default**,
  matching BDC's sidecar-file convention for box definitions.
- **Arc ordering** (BDC's `go`/landmark feature: the order in which tracked
  facts first become true) — in cameo terms, *who escalated first*:
  `first_fired(Arc, T)` with the sorted sequence as signature. Kept
  **optional and off by default**: the settled design decision excludes
  step ordering from the signature, and the parity target is the SMT
  version. Worth a flag because decisive-event *ordering* (borvia struck
  before cedra sanctioned vs after) is coarser than full step ordering and
  may be reader-salient — an experiment, not a commitment.
- BDC's `ru` (set of resources ever used) is already subsumed by
  `EventArcs` (which countries appear in decisive events); `cb`
  (cost/makespan buckets) is vacuous under full-horizon. Noted, not ported.

**(c) Portfolio diagnostics and selection.** Three BDC ideas that fill
gaps the SMT version never had:

- **Class-count upper bound**: BDC estimates the behaviour-space size as
  the product of per-dimension domain sizes. Report it per stratum —
  "generated 2 of ≤ 54 possible classes" — turning the FBI loop's
  exhaustion message into a measurement.
- **Exact class counting via projection**: better than the upper bound —
  clingo with `#project` on signature atoms and `--models=0 -q` *counts*
  the reachable behaviour classes exactly, one cheap solve per stratum.
  This is something the SMT stack cannot do at all, and it quantifies
  "portfolio coverage of the possible-futures space" for the briefs and
  the backtest reports.
- **Novelty/spread score + `optimise(k)` selection**: BDC's mean pairwise
  behaviour distance (Hamming on orderings, Jaccard on sets, absolute
  difference on numerics) scores how spread a portfolio is; its
  round-robin-per-class `optimise(k)` selects k maximally-spread plans
  when a stratum yields more classes than the `--per-stratum` budget.
  Wire the spread score into the backtest report as a sharpness metric
  alongside coverage.

## 4. Semantic subtlety: per-class optima vs. global optima

> **Decision (2026-07-15): projection is the shipped mode.** The user chose
> `#project` over the forbid loop; the forbid-loop driver was built first,
> validated (11/11), then replaced by `src/asp_diverse.py` — projection
> proved ~25% faster on the grounded portfolio and enumerates the same
> classes (count-verified on a small space). The trade, documented in
> `plausibility.lp` and the driver: with weak constraints on,
> `--opt-mode=optN` + projection enumerates the **plausible frontier**
> (classes containing a globally optimal model), not every class priced by
> its own optimum; `plausibility=False` restores full class coverage. If
> per-class optima are ever needed again, the recipe is: enumerate classes
> with projection, then one class-pinned optimizing solve per class.

Original analysis (kept for the record):

- **FBI-parity mode.** Iterative loop with `#minimize` active:
  each solve returns the globally most-plausible remaining trajectory; that
  model is optimal *within its own class* too, so forbidding its class and
  repeating yields exactly the FBI+MaxSMT semantics — one most-plausible
  representative per class, discovered in decreasing plausibility order.
- **Native projection mode.** `#project` on signature atoms
  with optimization *off*: one solve call, one arbitrary representative per
  class — coverage-first, no plausibility.
- Combining `--project` with `--opt-mode=optN` enumerates only classes
  containing a *globally* optimal model — the plausible frontier.

## 5. Project layout

```
asp-approach/
├── PLAN.md                     this file
├── README.md
├── setup.sh                    venv + ASPPlanner (editable, sibling checkout) + pytest
├── src/
│   ├── main.py                 driver: strata → FBI loop → Scenario/Portfolio (port of fbi-approach main.py)
│   ├── asp_fbi.py              the forbid loop on clingo multi-shot + signature extraction
│   ├── behaviour_infer.py      BDC adapter: post-hoc behaviour inference, class counting, spread score
│   ├── encodings/
│   │   ├── signature.lp        sig_status / sig_arc / sig_econ derivation (+ optional arc-ordering)
│   │   ├── shape.lp            no-vacuous-steps, justified("outcome")
│   │   ├── strata/*.lp         absolute + delta stratum constraints
│   │   └── plausibility.lp     weak constraints (port of fbi_ext soft rules)
│   ├── cameo-v7/               domain.pddl + problem.pddl, copied verbatim from fbi-approach
│   └── [Phase 4] gdelt_grounding.py, narrate.py, scenario.py, backtest.py, utils.py — copied from fbi-approach
└── tests/
    ├── test_parity.py          ASP-vs-SMT portfolio parity harness (new)
    └── [Phase 4] calibration ledger + fixtures — copied; planner-independent, runs unchanged
```

Shared-code strategy: **copy, don't import across repos.** The four
planner-agnostic modules are stable; fbi-approach stays the reference
implementation. If they start diverging, extract a shared package then —
not before. ASPPlanner is consumed as an editable install of the sibling
checkout during development, pinned to a commit once Phase 1 lands
upstream.

## 6. Phases

**Phase 0 — boolean spike (builds on the July-6 sandbox).**
Fixed horizon, empty goal, boolean cameo-toy (economy stripped). Implement
`asp_fbi.py`: one `clingo.Control`, ground once, forbid-loop on the
final-dyad-vector signature. No strata, no shape, no plausibility.
*Accept:* k futures on the toy problem, pairwise-distinct final states,
every plan validated by UP's validator. Cross-check class count against
native `#project` mode.

**Phase 1 — numeric fluents in ASPPlanner (critical path; upstream PR).**
As per §2: arithmetic in `parseexpr`, bounded-int rules in the encoding,
UP-grounder branch for numeric tasks.
*Accept:* full cameo-v7 toy problem solves and validates; the mini-gate
facts (deterrence margin, surprise-attack branch, sanction capacity +
retaliation exemption) hold as reachability probes through the ASP planner.

> **Status: DONE 2026-07-15** — delivered on the `numeric-fluents` branch
> of the *local* ASPPlanner checkout (base `1e425a5`; not pushed to GitHub,
> and independent of the uncommitted derived-predicate work in the main
> worktree). Acceptance suite: `tests/test_numeric_aspplanner.py` here —
> 6/6 green, every returned plan UP-validator-approved. Two probe findings
> worth keeping: with a partners tie, a hostile partner can legally aid an
> attacker over the deterrence margin; and a side-war's attrition can drag
> a defender below it — both are the domain's documented mechanics, and
> both are exactly the "hard-legal but implausible" shapes Phase 3's weak
> constraints exist to penalize. Deviations from the §2 sketch: PDDL
> `(:functions ...)` parse as *real*-typed fluents in UP, so integral reals
> are accepted (a non-integral constant raises); no explicit value-range
> facts were needed — gringo's bottom-up grounding bounds reachable values
> by init ± maxdelta·horizon on its own; and numeric tasks skip
> pre-grounding entirely (no UP grounder either) — the lifted encoding's
> `has(...)` signature bindings + folded static preconditions let gringo
> instantiate natively, which cut the acceptance suite from ~9s to ~2.4s.
> Also fixed en route: the Renamer collapsed increase/decrease effects
> into assignments (`add_effect` defaults to ASSIGN) — latent for any
> numeric consumer of ASPPlanner. Branch pushed to GitHub
> (`origin/numeric-fluents`, `2a94e23`).
>
> **Upstream update 2026-07-15:** the numeric-fluents work landed on
> ASPPlanner `main` (`11c6d93` "code refactoring", `00f7ac0` "adding pddl
> tests") as a refactored multi-shot API: the sequential encoding is now
> iclingo-style (`#program base/step(t)/check(t)` + `query(t)` external),
> `utilities.py`/`grammars`/`renamer.py` are gone, validation lives on
> `ASPPlanner.validate()`, task facts are exposed as `planner.task_facts`,
> and the encoding path as `planner.encoding_path`. This repo now consumes
> `main` directly (`setup.sh`); the legacy flat-encoding fallbacks in
> `asp_diverse.py` and `bench_numeric.py` were removed.

> **Phase 0 + 2 + 3 status: DONE 2026-07-15** (same-day follow-up to
> Phase 1; user asked to "convert the other encodings to ASP rules").
> Delivered: `src/encodings/signature.lp` (sigStatus + sigArc),
> `src/encodings/shape.lp` (no-vacuous + justified-outcome, faithful to
> `__encode_justification__` incl. the numeric-effects-are-lasting-marks
> exemption), `src/encodings/strata.lp` (absolute + delta, activated via
> `-c stratum=`), `src/encodings/plausibility.lp` + driver-generated
> per-action weak constraints (all five fbi_ext rule families, same
> weights 4/3/3/2/1, one priority level), and `src/asp_fbi.py` — the
> forbid loop on one multi-shot clingo Control per stratum, forbidding
> the full signature valuation each iterate, UP-validating every plan.
> 11/11 tests. Full 8-future portfolio on the grounded 6-country world:
> 11.9s vs ~80s SMT (benchmarks/RESULTS.md). Still pending from Phase 2's
> original acceptance: the BDC parity referee against the SMT portfolio,
> `#project` exact class counting, and the optional sig_econ/arc-ordering
> dimensions. Known deviation: complement fluents introduced by the
> negative-conditions remover can justify a step through a genuinely-read
> negative precondition, which the SMT port ignores — slightly more
> permissive, causally defensible.

**Phase 2 — behaviour space in ASP.**
`signature.lp` (`StatesStatus` + `EventArcs` equivalents — arcs are
*easier* here: `sig_arc(K) :- occurs(A,T)` with the grounded-name → class
mapping computed Python-side, reusing fbi-approach's `parse_grounded`
convention), `shape.lp` (no-vacuous-steps; justified-outcome), stratum
constraints (absolute + delta; `pick_strata` port).
*Accept:* parity harness vs the SMT version on the toy problem, refereed
by BDC (§3a): same stratum coverage, same guarantees (full horizon, no
vacuous steps, pairwise signature distinctness), and every future's
in-solver signature atoms agree with BDC's post-hoc inference of the same
plan. Futures need not be identical, classes covered must be. Also lands
§3c diagnostics: exact class count per stratum via `#project` counting,
reported next to the generated count.

**Phase 3 — plausibility as weak constraints.**
Port the five soft-rule families from `fbi_ext.py` to `plausibility.lp`
(aid against the economic gradient, wartime gifts to non-allies,
diversionary disputes vs own ally, broke sanctions, flip-flop re-entry
damping). Weights become `#minimize` terms at one priority level, matching
the single-objective MaxSMT setup.
*Accept:* the historical absurdity probes stay dead (no broke-country aid
to superpowers, no padding cycles); port fbi-approach's generation-level
flip-flop test.

**Phase 4 — integration and benchmark.**
Copy the planner-agnostic modules; port `main.py`; run the 33-fact
calibration ledger unchanged (it drives the UP simulator, not the planner);
generate the GDELT-grounded 6-country portfolio end-to-end; benchmark
SMT vs ASP wall-clock on toy + grounded problems (per-stratum encode time,
per-future solve time, total portfolio time), plus BDC's novelty/spread
score for both portfolios (§3c). Evaluate the boxed-economy dimension
(§3b) here: does it split reader-salient classes (war burn-out vs intact)
on the grounded problem, and at what solve-time cost?
*Accept:* `scenarios.json` + `briefs.md` structurally identical to
fbi-approach output; backtest window runs end-to-end; benchmark table in
README.

> **Status: PARTIAL 2026-07-15** — `gdelt_grounding.py` copied verbatim
> (stdlib-only, planner-agnostic) and wired into the new `src/generate.py`
> CLI as `--gdelt <countries> [--days N] [--as-of DATE]`, mirroring
> fbi-approach's `resolve_problem` (re-grounds `cameo-v7/problem-real.pddl`
> + `.json` sidecar, prints the non-neutral dyads). Verified end-to-end
> both from the cache (`--as-of 2026-07-08`) and live (fresh downloads,
> 8-future delta portfolio in ~6.5s incl. grounding).
>
> Same day: `narrate.py` + `scenario.py` copied verbatim (both
> planner-agnostic — Scenario replays plans through UP's
> SequentialSimulator, so the ASP plans slot straight in) and wired into
> `generate.py`: every run now emits `src/briefs.md` + `src/scenarios.json`
> via Portfolio, structurally identical to fbi-approach's output, incl.
> portfolio-relative leading indicators. Still open: backtest.py and the
> BDC parity referee.
>
> **Realism pricing + tiers, same day.** `src/encodings/realism.lp`
> prices war events by actor and dyad (cold-start gradient 3/rung,
> status-quo initiator 2, major-major deterrence 8, severed trade 2,
> GDELT-warm dyad 2 via driver-injected `gdeltGold/3` from the grounding
> sidecar). Penalties are reified pen/2 atoms under one #minimize so the
> driver can enforce HARD cost ceilings (`band(b)` part): frontier
> exclusion is replaced by `priced_plans()` — banded enumeration around
> the stratum optimum tiers every class (likely/possible/tail risk,
> MaxSMT per-class-optimum semantics), selected classes are re-solved
> projection-free with their signature as assumptions for the exact cost
> and the most plausible telling. Two clingo traps documented in the
> code: --opt-mode=enum bounds are unreliable under --project (hence the
> hard ceilings), and optimizing modulo projection returns an arbitrary
> witness's cost (hence projection-free pricing solves). Full coverage on
> the grounded world is unbounded (>10min to count) — tiers explore to
> optimum+12 by design. A third scaling lesson: on the grounded world,
> PROVING a band exhausted dwarfs finding its members (clasp ground to a
> halt on the UNSAT proof), so every solve phase in priced_plans runs
> under a wall-clock budget (band_timeout 10s, price_timeout 20s) with
> truncation surfaced in stats — small worlds finish inside the budgets
> and keep exact semantics (the tests pin this). All five encodings now
> carry full explanatory documentation (idea / why / how + per-rule).
> `-k all` exposes the projection-complete space per stratum: the banded
> passes keep each class's witness model, so returning EVERY class costs
> no extra solves — plan and cost (pen-sum of the witness, #show pen/2)
> read straight off the enumeration; tiers stay exact. Cross-check that
> pinned the semantics: calm h=6 all-mode found 90 classes of which the
> 58 'likely' ones are exactly the old optN frontier count.
> Next: backtest.py to calibrate the weights against held-out GDELT
> windows.
>
> **Realism v2 + backtest port, 2026-07-16.** Five new charges in
> `realism.lp`, each pinned by a cost probe in `tests/test_realism.py`:
> ally shield (5 — initiating war on a great power's treaty ally),
> punching up (3 — a non-major initiating against a major; without it
> the shield made "attack the major itself" the cheapest war), war on
> one's own ally (8), biting the feeding hand (4 — war inside a standing
> aid relationship, the "Borvia aids Cedra then invades Cedra" hole),
> and a GDELT friction discount (mean Goldstein <= -1.0 drops the
> cold-start rate from 6 to 3 — the sidecar now sharpens both tails).
> The trade-partner charge switched from the initial state to the war
> event's PRE-state (holds/3): mid-scenario ties count, severed ones
> don't. `plausibility.lp` flip-flop damping extended to the domestic
> strand (protest -> crackdown -> protest laps pay 1). Toy war stratum
> resustained: 339 classes, optimum 8, and the likely tier now leads
> with the provoked-retaliation story instead of the shielded-ally
> invasion. `priced_plans` now re-derives a selected class's tier from
> its PROVEN exact cost when band passes were truncated (first
> appearance under a cut band overstated tiers on grounded worlds).
>
> `backtest.py` ported (metric layer verbatim from fbi-approach;
> portfolio generation on the tiered ASP driver) + fbi's
> `tests/test_backtest.py`. New vs the SMT harness: tier calibration —
> every future carries its tier, each window reports which tier reality
> landed nearest. First sweep (USA CHN RUS UKR POL BLR, 2×14d windows
> from 2026-06-23): mean skill +2.0 vs persistence, realized stratum
> populated 2/2, nearest future 'likely' both windows. Still open: the
> BDC parity referee; weight re-calibration once enough windows
> accumulate (move coverage was 1/6 on the 6-day window — the portfolio
> concentrates on the RUS-UKR theater while reality moved many dyads
> one rung).
>
> **Tempo layer (Level 1 temporal information), 2026-07-16.** The
> encoding stays timeless; `src/tempo.py` adds calendar OUTSIDE the
> solver: curated per-event latency priors (lo/typical/hi days since
> the previous beat, a modelling-knob table like the grounder's),
> cumulative timelines with bands on every Scenario (`scenario.tempo`,
> in scenarios.json), span + landing-window + indicator-window stamps
> in briefs.md, and a timing score in backtest.py — fired indicators
> yield predicted-vs-realized day pairs; standing event classes
> (already firing in the lookback before t0, detected via
> observed_roots on the start grounder) are excluded as timing noise;
> quiet indicators whose window closed inside the realized interval
> count as misses. First sweep read: 5/6 fired indicators were
> standing-class noise; the surviving signal says the priors run slow
> for early-story beats (one fire 48d early, two windows closed
> unfired) — a hypothesis for more windows, not yet a fit. Timing
> never enters the signature or the penalty objective.
>
> **Level 2 (temporal constraints), same day.** `src/encodings/tempo.lp`
> + driver temporal mode (`deadlines={'war': 7}`, `span_max=30`;
> generate.py `--deadline war=7 --span-max 30`): calendar constraints
> prune classes no calendar can save. Two design iterations worth
> remembering: (1) tempo deviation as a second #minimize priority was
> semantically clean but ~10x wall clock (proving tempo-optimality per
> pricing solve); (2) a spans(T,D) choice rule without the objective
> was still ~5x (every SAT check searched the calendar space). The
> shipped encoding grounds NO choice: every supported constraint is an
> upper bound on a prefix of the story, so a feasible calendar exists
> iff the all-lo calendar fits — minDay/2 is a deterministic function
> of the action sequence and the constraints add zero nondeterminism
> (8.7s on the toy war stratum vs 7s untimed). The most plausible
> calendar of each surviving plan is fitted in Python (tempo.fit,
> exact greedy for prefix caps) and stamped as plan.tempo_spans, which
> Scenario/briefs follow. Upgrade path documented in the file: lower
> bounds need the dual all-hi maxDay; genuinely coupled two-sided
> windows need the choice encoding back. Semantics pinned in
> tests/test_temporal.py (46 tests total); the flagship demo: the
> cold-start toy board admits ZERO wars within 7 days (mobilize's lo
> is 7 — you cannot credibly invade unmobilized), while the grounded
> world, Russia and Ukraine already mobilized, admits 65+ classes.
>
> **cameo-v8 + spread selection, 2026-07-16 (the "do all
> recommendations" batch).** (1) Spread-maximizing selection in
> priced_plans: within each tier's quota, classes are picked
> farthest-point on signature Jaccard distance against everything
> already selected (BDC optimise(k)); backtest 2026-07-08+6d move
> coverage went 1/6 -> 4/6 with nothing else changed on that axis.
> (2) src/cameo-v8: the de-escalation package — demobilize (0872),
> recover (peacetime +1 economy), lift-sanctions (0841) — closing v7's
> three ratchets (permanent mobilization, shrink-only economy,
> immortal sanctions). Mechanics stay permissive where PDDL cannot
> express "at war with nobody"; plausibility.lp prices the odd cases
> (stand-down-under-fire 3, rebuild-under-fire 2) and damps
> mobilize/demobilize cycling (flipFlop "mobilized"). demobilize and
> lift_sanctions are signature arcs (reader-salient turns of a
> de-escalation story; recover deliberately not); toy war class space
> grew 339 -> 600, priced in (benchmarks/RESULTS.md). v8 is the
> default in generate.py and backtest.py; v7 is frozen for the parity
> referee, and all pre-v8 test suites keep running against it.
> (3) Tier-2 evidence ledger (alliance dynamics gate): the BLR-RUS
> neutral->hostile move in the 06-30+14d window is REAL in the sidecar
> but thin — 75 events (vs 321 two weeks prior), mean Goldstein still
> +0.48, verdict driven entirely by q4_share 0.24. One mixed
> observation: gate stays closed; it also suggests classify() could
> carry a confidence flag for thin weeks with contradictory
> Goldstein/quad signals. Next Tier-2 candidates unchanged: dynamic
> alliances, then war aims/occupation, both demand-driven by the
> missed-moves ledger.
>
> **Timeframe as a switchable, separable concern (user request, same
> day).** The expectation layer now toggles: `generate.py
> --no-timeframe` emits timeless futures (no tempo in briefs, records
> or indicator watch lines; Scenario(timeframe=False)); solver-side
> calendar constraints are independent of it. `src/timeframe.py` is
> the standalone reasoner over a recorded scenarios.json — annotate
> (--write) / strip (--strip --write) timing fields post hoc, and
> answer calendar-feasibility queries (--deadline/--span-max) over the
> RECORDED futures using the same lo-bound test as tempo.lp, with the
> scope difference documented: post-hoc filtering covers what was
> generated; only generate.py --deadline prunes the class space
> exactly. Pure functions pinned in tests/test_timeframe.py (51 tests
> total).

**Phase 5 — what the port unlocks (not in scope until 0–4 land).**
Plan-recognition grounding via explain-or-discard observations — the
`projector.lp` sandbox is the seed; momentum-aware initial states as plan
prefixes with `#minimize` on discarded observations. This is COSMOS
roadmap item (i) and likely the first *research* payoff of the ASP stack.

## 7. Risks

1. **Numeric encoding is the critical path.** All of Phase 1 is new encoder
   code; the UP-grounder branch loses FD's reachability pruning (same
   trade-off the SMT path accepted — scale is known acceptable at 6
   countries / horizon 12).
2. **Justified("outcome") port.** The causal-justification constraint is the
   subtlest SMT formula in `bspace_dims.py`; temporal reachability rules in
   ASP can express it, but get it wrong and padding returns silently. Fall
   back for Phase 2: no-vacuous-steps only, justification behind a flag,
   validated against the SMT version's plans.
3. **Grounding size.** The value-based encoding multiplies `holds` atoms by
   the economy range. At 6 countries × 21 values × horizon 12 this is
   trivial (~1.5k atoms), but grounded-action count after the UP grounder ×
   per-action numeric rules should be measured in Phase 1 before optimizing.
4. **Optimization + multi-shot interaction.** Weak constraints re-ground per
   added forbid part; clingo handles this, but per-iteration solve time under
   accumulating forbids is the number to watch in the benchmark.
5. **UP validator on numeric plans** — verify early in Phase 1; if it balks,
   fall back to the fbi-approach simulator replay (Scenario already does
   exactly this).

## 8. Open decisions (need your call)

1. **Numeric strategy** — plan assumes §2's option (a), extending ASPPlanner
   upstream. Confirm, or pick (b)/(c).
2. **ASPPlanner local changes** — the sibling checkout has uncommitted
   derived-predicate work (encoder, facts, renamer, encoding). Commit and
   push before Phase 1 starts?
3. **This directory vs `asp-approach-local`** — this repo starts fresh and
   treats the July-6 experiment as a read-only reference (its sandbox
   encodings get absorbed into `src/encodings/`). Keep or fold?
