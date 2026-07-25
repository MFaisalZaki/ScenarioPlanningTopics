# Evaluating geopolitical scenario portfolios

A publishable, fully automated evaluation protocol for the CAMEO topic. The
evaluation object is the **portfolio** — a set of k scenarios generated for one
(as-of week, cast) instance — not a single story. The protocol respects the
system's design stance throughout: *no probabilities are attached; realism is a
gate, not a score*. Every metric below is a containment question, a coverage
question, or an order statistic. Nothing is a likelihood.

Two pillars:

- **Pillar A — internal / set-level.** Does the generator produce genuinely
  diverse portfolios, at what quality price, covering how much of its own
  behaviour space, and does every component earn its complexity?
- **Pillar B — external validity.** Do the realized weeks of the GDELT archive
  sit inside what the generator considers tellable, and do the implausibility
  families measure something real?

---

## 0. Objects and notation

- A **scenario** s carries: a validated `unified_planning` `SequentialPlan`
  π(s); a lexicographic cost vector c(s) = (c₄, c₃, c₂, c₁, c₀, c₋₁); an
  implausibility ledger (family, reason, beat, weight charges from
  `implausibility/4`); roles, assumptions; and the 12-axis feature vector φ(s)
  read off `feature/2` — 7 engine-generic axes
  (`src/polyscene/encodings/features.lp`) plus 5 tonal axes the topic derives
  from its own vocabulary (`geopolitics.lp`). The quality read-outs ride
  elsewhere in the model, not in φ: the implausibility total is the cost
  vector's @-1 component, the posited premise is the shown `assumption/1`,
  the protagonist's chain depth is the shown `deepestChain/1`, and the fired
  families are a projection of the shown `implausibility/4` ledger.
- The **signature** σ(s) is φ(s) itself — every axis is annotated FREE or
  CONTESTED and all 12 are spreadable; premise *presence* joins σ read off
  `assumption/1`. Quality magnitudes are *reported*, never *spread*. σ is the
  class identity used by the forbid-loop, `#project` enumeration, and
  coverage counting.
- A **portfolio** P_B(k) = {s₁ … s_k} is generated at implausibility **band**
  B: a hard ceiling c₋₁(s) ≤ c₋₁* + B, where c₋₁* is the strict optimum's @-1
  cost for the instance. Named points on the axis: B = 0 (strict optimal),
  B = 4 (one moderate charge), B = 12 (one grave charge).
- ι(s) = c₋₁(s) is the summed implausibility; **regret** Δ(s) = ι(s) − ι*.

**Motivating fact** (the probe recorded in the retired FEATURES.md,
`git show 2a9d275^:src/encodings-v7/FEATURES.md`): every feature — including
the FREE ones — was constant across the strict optimal set (toy: 40 optima;
geopolitics: 9). The optimum is a single point in feature space. *Diversity
does not live in the strict optimal set*; a driver that only enumerates strict
optima sees no diversity at all. The protocol below turns that observation into
the paper's motivation figure and measures what relaxing optimality buys.

---

## Pillar A — Internal / set-level evaluation

### A.1 Diversity: three layers

Reviewers will raise the circularity critique — "the system is evaluated in a
feature space it defined itself." The answer is layering: one internal layer
(what the system claims), one external layer in representation-independent plan
space computed by an independent library, and a correlation check between them.

**Layer 1 — internal symbolic (feature space).**

- **Distinct-class ratio**: DCR(P) = |{σ(s) : s ∈ P}| / k. The strict-optimum
  baseline collapses to a single class (DCR = 1/k) — the FEATURES.md finding
  as a measured row.
- **Per-axis normalized entropy**: for axis a with observed values V,
  Ĥ_a = H(V) / log min(k, |range_a|). Report the 14-vector and its mean.
- **Mean pairwise Gower distance** over σ: categorical axes (protagonist,
  antagonist, opening/terminal sign, posited premise) contribute 1[x ≠ y];
  count axes contribute |x − y| / range_a with ranges fixed per axis from the
  domain (e.g. story_length ∈ [min_len, horizon]). Gower is the standard
  mixed-type distance; it needs no novel justification.

**Layer 2 — external plan-space (DiverseScore).** Computed on the validated UP
plans, so it is independent of the ASP encoding entirely:

- **Stability**: Jaccard distance over action-instance sets (Nguyen et al.
  2012, AIJ; Roberts, Howe & Ray 2014, ICAPS).
- **States**: aligned state-sequence Jaccard with length penalty, via
  `SequentialSimulator` — semantically deepest; feasible because every plan
  validates under UP.
- **MPO (milestone-predicate ordering)** — optional: the compiled CAMEO task
  has no goal predicates, so stock GoalPredicateOrdering is undefined. MPO
  generalizes it to a topic-declared milestone fluent set (security-ladder
  rungs, war/peace transitions, sanction states), Kendall-tau variant. One
  paragraph to define; a natural extension of the GPO metric (Abdelwahed et
  al. 2023, HAXP). If effort must be cut, cut MPO and keep Stability + States.
- Aggregation: report **MaxMin** (the diversity guarantee — the honest number)
  and **mean pairwise** for each metric. Implementation note: use
  `Metric.pairwise()` from DiverseScore directly and aggregate locally; the
  package's `models/` layer has a similarity/distance convention mismatch and
  a broken MaxMin constructor.

**Layer 3 — narrative embedding distance (appendix only).** The prose is
template-rendered (`narration.py`), so embedding distance is dominated by
shared scaffolding — a noisy, monotone proxy for Stability with an extra model
dependency. Include exactly one appendix result: cosine distance under one
pinned open sentence-embedding model vs Stability, Spearman ρ, certifying that
symbolic diversity survives into surface text. Not load-bearing.

**Anti-gerrymandering check**: Spearman ρ between Layer-1 Gower and Layer-2
Stability across the sweep. High correlation shows the symbolic space tracks
plan-space reality rather than being tuned to look diverse.

### A.2 Quality–diversity tradeoff curves (headline artifact)

The diversity driver relaxes only @-1 via the band ceiling, so quality regret
is scalar in the common case. (Instrument the driver to record the full
lexicographic regret vector; if forbidding a class ever displaces a tier above
@-1, report the highest displaced tier — itself a finding.)

**Sweep protocol.** For each instance (≥ 8 weeks × ≥ 2 casts for the paper),
for each B ∈ {0, 2, 4, 6, 8, 12, 16}, run the driver to produce P_B(k) for
k ∈ {3, 5, 10}. Fixed seeds, single solver thread (`-t 1`, already the engine
default), fixed wall-clock budget per solve, all logged.

**The curve.** x = B (secondary x: realized mean regret Δ̄ in the appendix);
y = each diversity metric (class count DCR·k, MaxMin-Stability, mean-States,
Gower). One panel per metric, one line per k, min/max band across weeks.

**Summary statistics** (per metric):

- **D(ε)** — diversity at fixed quality budget, ε = 4. The abstract's single
  number: "at the price of one moderate implausibility per telling, the
  portfolio spans X behaviour classes versus 1 at the strict optimum."
- **QD-AUC** — normalized area under the curve,
  QD-AUC = Σⱼ (Bⱼ₊₁ − Bⱼ)/B_max · D(Bⱼ)/D(B_max), trapezoidal. The scalar the
  ablation table compares.
- **Marginal diversity price** at the origin: (D(4) − D(0)) / 4.
- Appendix scatter: each accepted scenario as (Δ(s), min distance to the
  already-accepted set at acceptance) — shows implausibility is spent *for*
  novelty, not incidentally.

### A.3 Coverage of the behaviour space

- **Reachable-class count** N(B) = |{σ : ∃ admissible telling s, σ(s) = σ,
  ι(s) ≤ ι* + B}|, computed by clingo `#project` over reified `sig(Axis,Value)`
  atoms with the band ceiling active, under a wall-clock budget with a
  completion flag. If enumeration finishes, N(B) is **exact**; if cut off,
  report **N̂⁻(B)** (classes found) as a flagged lower bound.
- **Per-axis exact coverage** (always affordable): project on one axis at a
  time to get the reachable value set R_a(B); report
  cov_a@k = |{φ_a(s) : s ∈ P}| / |R_a(B)| — a 14-row profile that stays exact
  even when the joint count is not — plus the trivial joint upper bound
  Π_a |R_a(B)|.
- **coverage@k(B)** = |{σ(s) : s ∈ P_B(k)}| / N(B). When only N̂⁻ is
  available, coverage@k is an upper bound — the table carries a ≤/= exactness
  flag column. Reviewers forgive incompleteness, not silence about it.
- Saturation figure: coverage@k vs k at B = 4 — where extra portfolio slots
  stop buying classes.

### A.4 Per-scenario quality gates, presented as evidence

Hard constraints make violation unsatisfiable, so the evidence is (a) an
*independent* validator agreeing and (b) the priced ledger of everything soft:

1. **Validity rate**: fraction of emitted plans passing `unified_planning`
   validation — an independent check of the ASP→UP compilation, not a
   tautology. The harness counts failures rather than asserting (wrap the
   engine's raise); report n/n over all sweeps and ablations.
2. **Budget utilization**: per family pool, u_f = spent_f / cap_f
   distributions across portfolios (box plot per family per band). Caps that
   never approach 1 anywhere do no work — feeds the caps-off ablation.
3. **Ledger composition**: stacked per-family charge composition per band
   tier, from the ledger JSON. Auditable down to beats via the reason atoms.

### A.5 Automated degeneracy checks (human-judgment substitutes)

Each in [0, 1], computed from ledger JSON plus the UP plan:

- **Stutter rate**: fraction of adjacent beat pairs with identical
  (action class, ordered dyad); also max run length.
- **Vacuous-beat rate**: fraction of beats whose effects are consumed by no
  later beat's preconditions and survive into no terminal milestone — via
  simulator replay, diffing downstream precondition satisfaction with the
  beat's effects deleted. (Cheaper proxy: beats with no `drivenBy` reason —
  but the simulator definition is topic-independent; prefer it.)
- **Oscillation rate**: per ordered dyad, sign flip-flops on the same relation
  within a 3-beat window with no intervening third-party beat on that dyad,
  over total stance shifts.

Reported separately, never composited — the ablation predictions map 1:1 onto
them.

### A.6 Ablations: nine configurations

All at B = 4, k = 5, same weeks, same budgets. Each row reports diversity
(DCR, MaxMin-Stability, QD-AUC), quality (Δ̄, validity rate), and the three
degeneracy rates.

| # | Configuration | Falsifiable prediction |
|---|---|---|
| 1 | Full system | reference |
| 2 | Diversity driver off (strict-optimum enumeration) | diversity collapses to one class |
| 3 | `repetition` family off | stutter rate ↑ |
| 4 | `motivation` + `selfinterest` off | vacuous-beat rate ↑ |
| 5 | `coher` + `continuity` off | oscillation ↑, fresh-thread beats ↑ (beats with no `drivenBy` clause) |
| 6 | `rational` + `doctrine` off | degenerate escalation; diversity ↑ for the wrong reason |
| 7 | Budget caps off | cap-exceeding mass; degeneracy at high B |
| 8 | @4 tier off | depth/length collapse |
| 9 | @3 tier off | contest structure collapses; trivial diversity ↑ |

Do not run all eleven families individually — the grouped rows carry distinct
predictions; the rest get a one-line "no measurable effect at this scale" if
budget allows a second pass. Family-off is done by the harness filtering the
family's rules out of encoding *text* before grounding; shipped encodings are
never edited.

### A.7 Diverse-planning baselines

1. **Greedy subset selection** (do this): over-generate m = 4k scenarios with
   the driver at band B, select k by greedy max-sum Stability (the distance
   camp's own selection rule), and compare against the driver's symbolic
   farthest-point k. Claim tested: *symbolic class-forbidding matches or beats
   distance-based post-hoc selection at equal quality budget* — "diversity by
   construction, not by a distance metric," demonstrated with the opposing
   method's own instrument.
2. **ForbidIterative top-k on the compiled PDDL** (stretch): mechanically
   applicable after quantifier/disjunction removal, but the task has no goal
   and no realism layer — the baseline will produce short or degenerate plans.
   That is the point: score its plans with the same external metrics, replay
   them through the realism layer (assert as `occurs` facts, read off the
   implausibility total), and run the degeneracy checks. Expected framing:
   "classical diverse planning achieves high Stability at catastrophic
   implausibility — diversity is cheap; *plausible* diversity is the
   contribution." If the goal-less task makes it absurd even as a foil, report
   the attempt in one paragraph and lean on baseline 1.

---

## Pillar B — External validity against the GDELT archive

### B.0 Reality-side representations

Both computed by the grounder's single classification path:

- **Event level** ρ(T, h): occurrence-counted, deduplicated, severity-split
  signature counts per (actor, target, CAMEO root) over T+1 … T+h, with a
  per-root noise floor θ.
- **State level** Δ(T, h): the delta between `window_relations` at T and at
  T+h — ladder verdicts, talks, partners, mobilized, discontent. Coarser but
  bias-free: the same `_verdict` rules that ground tasks judge the outcome.

### B.1 The abstraction problem — never invert

The `OBSERVABLE` table (`tables.py`) maps ~54 actions → CAMEO roots
many-to-one; inverting a GDELT root to a specific action is unjustifiable.
Resolution: define the abstraction α : plan → multiset of (root, oriented
dyad) signatures, and quantify **existentially over the fiber** — every
reality-side question becomes "does there exist an admissible domain plan π
with α(π) matching ρ?", decided exactly by the solver, which picks the
concrete action realizing each observed signature subject to world state. This
is Sohrabi-style plan recognition (Sohrabi, Riabov & Udrea, AAAI-17) whose
observation model *is* the topic's own declared OBSERVABLE table — the
defensible line: the evaluation's abstraction is the generator's, not one
invented for the benchmark.

### B.2 Containment metrics

- **RWA — Realized-Week Admissibility** (binary per cast × T): does an
  admissible plan exist with α(π) covering every above-floor signature in ρ,
  closing state entailing Δ, and all family pool caps respected? Variants:
  **RWA-strict** (no abduction) and **RWA-abduced** (premises allowed,
  counted). Campaign rate with Wilson CI. *Reality failing the gates indicts
  the families* — the README's framing, now a number.
- **LP — Ledger Percentile & rank histogram**: solve recognition minimizing
  Σ implausibility under full coverage; the realized week's minimal ledger
  L(ρ) is ranked within {L(s₁) … L(s_k)} — per pool, since pools deliberately
  do not trade off. Across windows, the percentile ranks form a rank histogram
  (Talagrand diagram); report Kolmogorov distance from uniform. Uniform =
  generated stories and reality are exchangeable under the families; mass at
  the top = generator systematically tamer than reality (budgets too tight);
  bottom = wilder. Probability-free calibration.
- **NSD — Nearest-Scenario Distance**: min over the portfolio of a
  severity-weighted Jaccard on signature sets (d_sig) and a normalized L1 on
  feature vectors (d_feat, reality's φ read off the recognized plan). Report
  as a curve in k ∈ {1, 3, 5, 10}: the portfolio claim is that coverage
  improves with k faster than baselines'.
- **State-level skill vs persistence**, restricted to *changed* dyads:
  skill = (best_hits − persistence_hits) / changed_dyads. Unrestricted,
  persistence wins trivially in a persistence-heavy world.

### B.3 Discrimination and calibration

Score the per-pool recognition cost vector on real weeks and on **negative
controls** manufactured from the same archive:

| Control | Construction | Families it should break |
|---|---|---|
| N1 time-shuffled | permute event days | pacing/dynam (dangling, truce_broken) |
| N2 dyad-swapped | permute country identities, board fixed | contact/motivation/doctrine |
| N3 time-reversed | reverse event order | ripeness, escalation logic |
| N4 frankenweek | splice half of a random other week | coherence |
| N5 rate-inflated | upsample rare roots ×4 | novelty/frequency |

- **SEP**: AUC of total and per-pool recognition cost separating real vs each
  control, over all windows — a 6-pool × 5-control matrix whose a-priori
  predictions (above) are themselves falsifiable claims.
- **ΔAUC per family-off**: each family's marginal discriminative value — the
  fully automated replacement for a blind human ablation. Every family earns
  its complexity in print or is cut.
- **Calibration**: weights and caps are `#const`s behind the `-c` surface
  (hoist the literal weights in `geopolitics.lp` to consts first). Fit by
  maximizing mean SEP on training windows (coordinate descent over ~25 integer
  constants; each evaluation a batch of recognition solves, parallel over
  windows). Report held-out SEP hand-tuned vs fitted, then re-run containment
  under fitted constants. Weights remain gates and orderings — nothing becomes
  a probability.

### B.4 Explanation-Cost Adequacy (ECA)

ECA(T, h) = (c*, U): c* = minimum Σ implausibility over plans covering ρ and
Δ, with coverage itself maximized at a strictly higher priority; U is the
**residue** — signatures and deltas no admissible plan can absorb. Pool caps
become *soft* in recognition mode (violations reported per pool, not UNSAT —
*which* budget reality busts is the diagnostic). RWA and LP are special cases.
The residue is classified: (i) root class with no domain action,
(ii) precondition-blocked, (iii) cap-blocked, (iv) off-cast actor. One table —
"the residue localizes missing dynamics."

Feasible with the existing engine: recognition needs a coverage-objective
encoding (engine-side) plus a beat→signature projection and delta entailment
(topic-side), swapping the story objective files out — the `#defined`
interface contract makes dropping layers safe by design. Horizon sized to
|ρ| (expect 10–15; staged deepening was built for this).

### B.5 Campaign design

- **Windows**: ~60 as-of weeks, stride 7 days; temporally blocked split —
  earliest 40 for calibration, final 20 for all reported numbers. Horizons
  defined in **days on the reality side** (beats are not days — state this):
  primary h = 14d, secondary h = 28d.
- **Casts** (3): Europe (USA CHN RUS UKR POL BLR), Indo-Pacific (CHN TWN USA
  JPN KOR PHL), and one **no-US panel** (e.g. IND PAK CHN IRN AFG) so role
  elections meet a week without an obvious hegemon.
- **Leakage — disclose loudly**: curated tables (WAR_AGGRESSORS, SANCTIONS,
  MOTIVES, GDP/MILEX, REVISIONIST) encode mid-2026 knowledge; `_verdict`
  thresholds were calibrated on 2026 weeks. Mitigations: restrict the campaign
  to as-of weeks where every table entry already held (2024-01 onward is safe
  for current tables); exclude threshold-calibration weeks from the test
  split; dated table snapshots as a sensitivity check; a disclosure paragraph.
- **Statistics**: windows overlap in world state → not i.i.d. Moving-block
  bootstrap (block ≈ 4 weeks) for CIs; paired per-window comparisons with
  Wilcoxon signed-rank + Cliff's delta (effect sizes mandatory at n = 20);
  exact McNemar for binary RWA vs baselines; per-cast breakdowns always, never
  only the pooled number.

### B.6 Baselines (external)

Essential: **persistence** (empty plan — floors NSD/skill);
**random-admissible portfolios** (satisfaction mode, no objective stack,
forbid-and-resolve for distinctness — isolates the stack's contribution);
**LLM portfolio** (render the identical grounding as a text brief, elicit k
schema-constrained (root, dyad) beat sequences, score under identical metrics;
additionally report the LLM portfolio's *admissibility rate* under the domain
gates — LLM beats no admissible plan realizes are themselves a finding);
**ablated variants** (ties to ΔAUC). Nice-to-have: replay-a-random-past-week.

---

## Paper claims and artifact map

1. **Diversity is bought, priced, and audited** — Fig 1: QD tradeoff curves;
   Fig 2: strict-optimum collapse vs banded portfolios; D(ε=4) in the
   abstract.
2. **The portfolio covers the behaviour space honestly** — Fig 3: coverage@k
   saturation, with exactness flags.
3. **Quality by construction, independently checked** — Table: validity n/n,
   cap utilization, ledger composition.
4. **Every component earns its complexity** — Table: 9-row ablation matrix
   with per-row falsified/confirmed predictions; (Pillar B) ΔAUC per family.
5. **Reality is admissible and rank-calibrated** — RWA on held-out windows
   with residue taxonomy; rank histograms real vs controls; 6×5 SEP matrix;
   NSD@k: full system < random-admissible < persistence; LLM comparison +
   admissibility rate.

## Threats to validity

- **Self-grading / circularity**: external DiverseScore layer + Gower↔Stability
  correlation (A.1); negative controls (B.3); grounder-only state metrics for
  the LLM baseline bypass the domain.
- **Abstraction slack** (coarse signatures make containment vacuously easy):
  controls double as a vacuity check — a containment metric that also contains
  shuffled weeks is dead; report the analytic chance-containment rate.
- **GDELT noise** (re-mentions, coverage-about-wars crowning non-belligerents):
  occurrence counting + volume floors inherited from the grounder; sensitivity
  sweep over θ.
- **Curated-table hindsight**: mitigations and disclosure in B.5.
- **Small dependent n**: block bootstrap, effect sizes, per-cast reporting.
- **Beats ≠ days**: horizons defined on the reality side in days; stated.
- **Reproducibility**: the gdelt-cache day aggregates freeze the dataset;
  publish the cache manifest (dates + hashes); fixed seeds, `-t 1`.

## Implementation roadmap

**Phase 1 (internal pillar — build now).**
1. `src/polyscene/encodings/project.lp` — reify `sig(Axis,Value)` for the 14
   spreadable axes (guarded by `query(t)` like `features.lp`); `#project
   sig/2.`; `#program band(b)` with the hard implausibility ceiling gated by
   an `activeBound(b)` external. Hard ceilings, not clasp enum bounds (the
   predecessor's lesson).
2. `src/polyscene/portfolio.py` — `PortfolioEngine`: port the predecessor
   driver (`git show 77b586d:.toremove-later/asp_diverse.py`) to the v3
   multi-shot pattern; `.generate(k, band, budget)` (banded `#project`
   enumeration + farthest-point spread on σ, UP-validated) and
   `.class_count(band, timeout) → (n, exact)`. Pin one horizon so class
   identity is stable across stages.
3. `evaluation/external.py` — DiverseScore wrapper (normalize conventions,
   local MaxMin/mean, optional MPO); `evaluation/diversity.py` (σ, Gower,
   entropy, DCR); `evaluation/sweep.py` (the QD grid runner);
   `evaluation/coverage.py`; `evaluation/quality.py` +
   `evaluation/degeneracy.py`.
4. Later in phase 1: `evaluation/ablate.py` (encoding text surgery),
   `evaluation/baselines.py` (greedy subselection; ForbidIterative stretch),
   `evaluation/report.py`.

**Phase 2 (external pillar).**
`examples/cameo/reality.py` (RealizedWeek + the five control generators);
`src/polyscene/encodings/recognition.lp` + `examples/cameo/recognition.lp`
(coverage objective engine-side, signature projection topic-side); a
`mode='recognize'` path in `engine.py`; `evaluation/campaign.py` (seed:
`git show 4929d54:src/backtest.py`); `evaluation/calibrate.py`;
`evaluation/llm_baseline.py`. Budget: ~60 windows × 6 conditions × 3 casts ≈
1,100 recognition solves — a weekend on one machine once the day cache is
warm.

**Verification anchors.** Toy topic at B = 0 must reproduce the one-class
collapse (40 optima, one σ) with the optimum `[-7, -9, -19, -3, 20]`
unchanged; the network-free `imaginary-conflict.lp` fixture at h = 6 must keep
`[-21, -9, -27, -13, 0, 20]` and yield a P₄(5) whose scenarios all pass UP
validation with distinct signatures; pairwise matrices symmetric,
zero-diagonal, in [0, 1]; class count monotone in B; coverage exact on toy.

**Known risks.** `#project` × optimality interactions (use hard band
ceilings); confirm `SequentialSimulator` accepts the post-compilation problem
on one instance before the sweep; `participant_concentration` and `max_fanout`
remain undefinable under the one-rule feature constraint (nested aggregates) —
noted, out of scope.
