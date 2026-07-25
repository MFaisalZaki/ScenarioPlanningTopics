# FEATURES.md — a generic diversity feature set for the scenario engine


> **Layout note (added later).** The encoding directory has since been split
> into `core/` (the engine) and `cameo/` (the topic). Bare filenames below —
> `chain.lp`, `realism.lp`, … — now live under `core/`; `geopolitics.lp` and
> `example/` under `cameo/`. `toy/` is unchanged. This document is a record of
> the work as it was done and is otherwise left as written; `TOPIC.md` §5 has
> the current layout.

`features.lp` derives one **feature vector** per telling: a set of `feature(Axis,
Value)` atoms characterizing the finished story along axes a *set* of scenarios
could be spread across. The module enforces nothing. A driver does the
spreading — solve, record the vector, forbid the vectors already seen, re-solve.
This file says what each feature measures and, for each, **whether spreading on
it is free, costly, or a mistake**.

That last judgment is the real deliverable; the rules are the easy part.

---

## What the module is, mechanically

- **18 features, one rule each.** No helper predicate, no second rule for a
  default, no head shared between two rules. Where the one-rule rule cost real
  expressiveness, the feature is *still written the best way it can be in one
  rule* and the loss is flagged (see "Features the one-rule constraint defeated").
- **Whole-story, so `check(t)`-resident and `query(t)`-guarded, every one.** The
  driver grounds several check horizons at once; an unguarded feature would be
  computed once per grounded horizon instead of once per story. This is the same
  discipline the rest of the check part follows.
- **Raw values, never buckets.** `feature(cast_size, 2)`, never
  `feature(cast_size, large)`. Binning is the driver's policy call. This is also
  why the module declares no `#const`.
- **Generic.** No feature names a domain fluent, action class, or constant.
  Everything is read through the reification schema (`eventName`, `event1..4`,
  `involved`, `holds2`), the interface (`directed`, `actionSign`, `protagonist`,
  `antagonist`, `posit`), and engine-derived predicates (`acted`, `grounded`,
  `depth`/`protagDepth`, `castMember`, `relationShifted`, `coerciveBeat`,
  `up/downshift`, `interacted`, `implausibility`). Swap the topic file and every
  feature retargets with zero edits. The categorical features emit a domain
  *constant as a value* (`feature(protagonist, borel)`) — the value is data, the
  rule names nothing.
- **Instrumentation, not policy: adding the module does not change which stories
  are generated.** Verified, not assumed — see Validation.

---

## The objective stack these classifications are keyed to

Priority levels, highest first (clingo prints costs in this order). This is the
whole basis for FREE vs CONTESTED, so it is reproduced exactly:

| tier | module | objective | direction |
|------|--------|-----------|-----------|
| **@4** | `roles.lp` | `protagDepth(TT,D)` — protagonist chain depth, one bid per rung (depth pays quadratically) | maximize |
| **@3** | `roles.lp`, `geopolitics.lp` | `answeredSpine` (1), `engagedAntagonist` (4), `engagedSupporter` (2) — the exchange | maximize |
| **@2** | `consequence.lp` | stakes `motive` of the closing state (W each) + `castMember` (8 each) | maximize |
| **@1** | `consequence.lp` | `relationShifted` (1) + `protagonistMoved` (1) — breadth | maximize |
| **@0** | `abduction.lp` | `posit` — premises stated (1 each) | **minimize** |
| **@-1** | `budget.lp` | `implausibility` summed (W each) — the ordinariness tiebreak | **minimize** |

**The verdict rule.** Take the story at the optimum, forbid a feature's value,
re-solve. If the optimum cost drops at a **story tier (@1–@4)**, the objective
has a real preference over that axis → **CONTESTED** (name the tier). If the only
drop is at **@-1**, the objective is indifferent above the ordinariness tiebreak
→ **FREE** — this is exactly how the brief treats "which families fired" (a
projection of the @-1 charge). If the axis is a **magnitude of story quality**
(total charge, thread-starts), spreading it manufactures bad stories →
**NOT AN AXIS**.

---

## The diff

`diff -r encodings-v6 encodings-v7`:

```
Only in encodings-v7: FEATURES.md
Only in encodings-v7: features.lp
```

Nothing else differs. Every other file — including `sequential-horizon.lp`,
which is not in the encoding directory at all (it is vendored under
`venv/.../aspplanners/plasp/encodings/` and read from there) — is byte-identical.

**On the "load-order line."** There is none to change. The driver loads the
encoding by globbing the directory — `cameo_scenario_generator.py`:
`ENCODINGS = sorted(filter(lambda f: f.endswith('.lp'), os.listdir(ENCODINGS_DIR)))`
— and its own comment notes "load order does not matter to ASP." `features.lp`
is therefore picked up automatically, and because it only *reads* existing
predicates and adds `feature/2` + `#show`, its position in the load is
immaterial. Activating v7 in place of v6 is a **one-line** change to
`ENCODINGS_DIR` in that generator, which lives *outside* the encoding directory
and so is not part of `diff -r`. I have **not** made it — the brief said leave the
current set untouched, and v7 is behavior-preserving, so when to switch is the
driver's call.

---

## Per-feature entries

Format: rule · what it measures · type/range · classification · discrimination
example. Ranges marked **(observed)** come from the runs in Validation;
**(predicted)** are reasoned from the encoding and marked as such.

### Structural

#### 1. `story_length` — CONTESTED @4
```prolog
feature(story_length, N) :- query(t), N = #count{ TT : acted(TT) }.
```
Told-beat count. Numeric, `[min_len, horizon]` = `[3, t]`. **CONTESTED @4/@2/@1:**
length is not maximized directly, but every tier that is — depth, cast, breadth —
needs beats to happen in, so the optimum runs to the horizon. *Observed:* forbidding
`story_length=6` dropped @4 depth (−21→−15). **Discrimination:** a 4-beat
sanction-then-settle vs a 6-beat version with two extra escalation rungs.

#### 2. `protagonist_depth` — CONTESTED @4
```prolog
feature(protagonist_depth, D) :- query(t), D = #max{ DD : protagDepth(_,DD) }.
```
Depth of the deepest causal chain the protagonist stands in. Numeric, `[1, t]`.
**CONTESTED @4 — this is exactly what `@4` maximizes.** The brief's stated case:
spreading on it directly buys shallower stories. Keep it only as a knowing trade.
*Observed:* forbidding `=6` dropped @4 (−21→−20). **Discrimination:** a six-link
chain where each beat answers the last, vs a breadth-first telling of depth 3 with
more parallel threads.

#### 3. `class_variety` — FREE
```prolog
feature(class_variety, N) :- query(t), N = #count{ N2 : eventName(N2,TT) }.
```
Distinct event classes the telling draws on. Numeric, `[1, story_length]`.
**FREE:** no tier counts distinct classes. Weak `@-1` coupling only, via
`stutter`/`retold` which price *exact* reruns. **Task-pinning caveat:** on a
6-beat, 3-country instance the optimum happens to use 6 distinct classes and any
5-class alternative loses a productive beat, so forbidding `=6` dropped @2 there
(*observed*) — that is the tiny feasible region, not an objective preference; on a
record with more classes to swap in, this is free. **Discrimination:** a story
that escalates through demand→sanction→skirmish→mediation→deescalation→aid (six
classes) vs one that reaches the same state reusing sanction twice (five).

### Continuity (a quality measure)

#### 4. `thread_starts` — NOT AN AXIS
```prolog
feature(thread_starts, N) :- query(t), N = #count{ TT : acted(TT), not grounded(TT) }.
```
Beats that open a fresh thread instead of following from an earlier beat's
consequences. Numeric, `[1, story_length]` (the opener is always one).
**NOT AN AXIS:** this is the magnitude of the `continuity`/`episodic` charge — a
coherence quality. A set spanning coherent-to-anthology is one good story and some
disjointed ones, not a diverse set. Report it; do not spread on it. *Observed:*
forbidding `=2` dropped @1. **Discrimination:** a single-spine crisis vs the same
beats reshuffled so three of them cite nothing prior.

### Temporal

#### 5. `coercion_time_mass` — FREE
```prolog
feature(coercion_time_mass, S) :- query(t), S = #sum{ TT,SS,T2 : coerciveBeat(SS,T2,TT) }.
```
Summed timesteps of serious coercion (0 if none). Pair with `coercive_beats` for a
centroid: early-escalation stories carry small mass, late-escalation ones large.
Numeric, `[0, coercive_beats × t]`. **FREE:** no tier reads *when* a beat falls;
the sole coupling is `@-1` (rearranging beats can trip a `bolt`/`ladder_jump`).
*Observed:* forbidding the optimal value dropped only @-1 (20→25) — a +5
ordinariness cost, nothing above it. **Discrimination:** two identical crises, one
opening with the skirmish (mass ≈ 1) and one saving it for the finale (mass ≈ 6).

### Tonal

#### 6. `coercive_beats` — FREE
```prolog
feature(coercive_beats, N) :- query(t),
    N = #count{ TT,C,SS,T2 : directed(C,SS,T2,TT), actionSign(C,pos) }.
```
Count of coercive (sign-pos) actor-on-actor beats. Numeric, `[0, story_length]`.
**FREE:** the exchange tier `@3` is sign-agnostic (a conciliatory spine beat scores
too), so tone is not fixed above `@-1`; coercion can trip `bolt`/`ladder_jump`
there. *Observed:* forbidding `=1` dropped only @-1 (20→25). **Discrimination:** a
hard-power telling (five coercive moves) vs a diplomatic one (one coercive, four
conciliatory) with the same cast, depth, and breadth.

#### 7. `conciliatory_beats` — FREE
```prolog
feature(conciliatory_beats, N) :- query(t),
    N = #count{ TT,C,SS,T2 : directed(C,SS,T2,TT), actionSign(C,neg) }.
```
Count of conciliatory (sign-neg) beats. Numeric, `[0, story_length]`. **FREE**, with
two soft couplings to *note*: each neg beat risks `thaw_from_nowhere` (`@-1`) if
undriven, and conciliation can *help* `@2` stakes when it satisfies an alliance
motive — so on a task whose stakes hinge on settlement this leans mildly CONTESTED
@2. *Observed here:* forbidding `=4` dropped only @-1 (20→25). **Discrimination:**
the diplomatic vs hard-power pair above, read from the other side.

#### 8. `net_stance_drift` — FREE
```prolog
feature(net_stance_drift, V) :- query(t),
    V = #sum{ 1,SS,T2,TT : upshift(SS,T2,TT) ; -1,SS,T2,TT : downshift(SS,T2,TT) }.
```
Signed net escalation across the telling: up-shifts minus down-shifts on the
domain's ranked stance ladder. Numeric, roughly `[−(pairs·t), +(pairs·t)]`; domain
supplies `stanceAt`, else silent. **FREE** above `@-1` (extreme drift trips
`drift_glut`). Terminal direction of the arc — does the world end more inflamed or
more settled — is a genuine tonal axis the objective ignores. **Task-pinning
caveat:** on the tight instance forbidding `=−4` dropped @2 (*observed*); the
de-escalatory ending was entangled with satisfying Borel's anti-sanctions stake.
**Discrimination:** a story ending in cease-fire (drift −4) vs one ending mid-siege
(drift +3).

#### 9. `opening_sign` — FREE
```prolog
feature(opening_sign, G) :- query(t),
    directed(C,SS,T2,TF), actionSign(C,G), TF = #min{ TT : acted(TT) }.
```
Sign of the opening beat. Categorical, `{pos, neutral, neg}` (empty if the first
beat is not an actor-on-actor act). **FREE** — the objective never constrains how a
story *opens*. **Task-pinning caveat:** forbidding `pos` dropped @1 on the instance
(*observed*), because the only equally-broad opener there was the skirmish.
**Discrimination:** a crisis that opens with a threat (pos) vs one that opens with a
failed overture (neg).

#### 10. `terminal_sign` — FREE
```prolog
feature(terminal_sign, G) :- query(t),
    directed(C,SS,T2,TL), actionSign(C,G), TL = #max{ TT : acted(TT) }.
```
Sign of the closing beat. Categorical, `{pos, neutral, neg}`. **FREE** structurally;
like `net_stance_drift` it can entangle with `@2` when the ending state carries the
stakes (forbidding `neg` dropped @2 on the instance, *observed*). **Discrimination:**
the same six beats ending on `provide_aid` (neg) vs resolved one beat earlier on
`negotiate` and then a final `counter_sanctions` (pos).

### Participant

#### 11. `cast_size` — CONTESTED @2
```prolog
feature(cast_size, N) :- query(t), N = #count{ C : castMember(C) }.
```
Actors who really acted in a plot-bearing beat. Numeric, `[2, #agents]`.
**CONTESTED @2 — cast is maximized at 8 apiece.** Spreading downward means casting
fewer principals than the engine wants. *Observed:* forbidding `=2` dropped @2
(−27→−19). **Discrimination:** a two-party standoff vs the same crisis with a third
country drawn in as broker — but note the engine already prefers the latter.

### Relational

#### 12. `dyads_touched` — CONTESTED @4/@3/@1
```prolog
feature(dyads_touched, N) :- query(t), N = #count{ SS,T2 : interacted(SS,T2,TT), SS < T2 }.
```
Distinct principal pairs that shared any beat. Numeric, `[1, C(#agents,2)]`.
**CONTESTED:** correlates with breadth `@1` and the exchange `@3`, and — as the data
showed — with depth `@4` (which pairs interact shapes the chain). *Observed:*
forbidding `=3` dropped @4 (−21→−15). **Discrimination:** a crisis confined to one
dyad (with a broker touching it) vs one spilling onto a second front.

#### 13. `relation_kinds` — FREE
```prolog
feature(relation_kinds, N) :- query(t), N = #count{ R : relationShifted(R,_,_) }.
```
Distinct dyadic relation *types* that changed (`hostile` vs `partners` vs
`sanctions`…), a projection of breadth. Numeric, `[0, #fluent-names]`. **FREE:**
breadth `@1` counts changed *tuples*, not distinct *kinds*; given the tuple count
fixed, the number of kinds is free to vary — the same move the brief makes for
"which families fired." **Task-pinning caveat:** forbidding `=7` dropped @1 on the
instance (*observed*), the feasible region again being a near-point.
**Discrimination:** two equally-broad stories, one that only ratchets hostility and
sanctions (2 kinds), one that also flips alliances and opens talks (4 kinds).

### Categorical

#### 14. `protagonist` — CONTESTED (role election)
```prolog
feature(protagonist, F) :- query(t), protagonist(F).
```
Whose story it is. Categorical, domain agents. When the record does not pin a focal
country, `geopolitics.lp` *elects* one (`1 { electedFocal(C) : focalNominee(C) } 1`)
and the whole stack resolves the choice — the elected protagonist is the one that
enables the best story. **CONTESTED (election):** forcing a different protagonist
generally forces a worse stack. *It is FREE among ties* — tasks admitting several
role assignments at the same optimum. *Observed:* on the instance the role is
*pinned by a fact*, so forbidding it was UNSAT (task-forced, not objective).
**Discrimination:** the same regional crisis told as Aterra's story vs as Cyra's.
This is often the difference a planning audience cares about most.

#### 15. `antagonist` — CONTESTED (role election)
```prolog
feature(antagonist, A) :- query(t), antagonist(A).
```
The opposing force. Categorical, domain agents; several allowed. Elected like the
protagonist (`electedAntagonist`) and resolved by `@3`/`@4`, against which the
exchange and depth are measured. **CONTESTED (election)**, FREE among ties.
*Observed:* pinned by fact on the instance → UNSAT when forbidden.
**Discrimination:** Aterra's crisis with Borel as the adversary vs with Cyra as the
adversary and Borel a client.

#### 16. `posited_premise` — FREE (identity) / CONTESTED @0 (presence)
```prolog
feature(posited_premise, A) :- query(t), posit(A).
```
Which unobservable premise, if any, the telling assumed (emits nothing if none).
Categorical, the domain's `candidatePremise` menu. **Split verdict:** *whether* a
premise is posited is CONTESTED @0 (premise-parsimony minimizes it) — spreading
presence/absence costs @0. But *which* premise, among stories that posit exactly
one, is **FREE** (@0 counts premises, not identities) — again the families move.
*Observed:* no premise was posited at the instance optimum, so absent here.
**Discrimination:** two stories both explaining the same thaw, one positing a
`quiet_understanding` between the pair, one a `domestic_turn` in the mover.

#### 17. `family_fired` — FREE
```prolog
feature(family_fired, F) :- query(t), implausibility(F,_,_,_).
```
Which implausibility *families* the telling incurred. Categorical set, the engine's
families (`contact`, `pacing`, `repetition`, `continuity`, `motivation`,
`selfinterest`, `novelty`) plus any the domain adds. **FREE — the brief's worked
case.** Two equally-plausible stories that incur their charges in *different places*
are meaningfully different tellings; this is the projection of the `@-1` sum, one
edit away from `implausibility_total` and in the opposite category. *Observed:* the
optimal set fired `{continuity, novelty}`; a different equally-costed telling could
fire `{pacing, novelty}`. **Discrimination:** two stories at total charge 20, one
paying it as one continuity break, the other as a pacing jump.

### Quality read-out

#### 18. `implausibility_total` — NOT AN AXIS
```prolog
feature(implausibility_total, S) :- query(t), S = #sum{ W,F,R,TT : implausibility(F,R,TT,W) }.
```
Total implausibility spent — identical to the `@-1` magnitude. Numeric, `[0, ΣpoolCap]`.
**NOT AN AXIS, by the brief's own worked example.** A set spanning
plausible-to-implausible is a good scenario and some bad ones. Reported so the driver
can *exclude* the bad tail, never spread across it. It is one projection away from
`family_fired`, which *is* free — that neighbouring pair is the whole lesson.

---

## Cross-set: redundancy assessment

Features expected to move together (correlations are **predicted** except where the
runs make them observable; see the degeneracy note on why the strict optimal set
cannot show them):

- **The "big story" cluster: `story_length`, `protagonist_depth`, `dyads_touched`,
  `cast_size`, `relation_kinds`, `class_variety`.** All rise together as the engine
  drives length/depth/breadth/cast to the horizon. They are near-collinear *at the
  optimum* precisely because @4–@1 pull them the same way.
- **The tone pair: `coercive_beats` and `conciliatory_beats`** sum (with neutral
  beats) to `story_length`, so within a fixed length they are near-perfectly
  anti-correlated. Keep both only if neutral beats are common; otherwise one plus
  `story_length` recovers the other.
- **`coercion_time_mass` and `coercive_beats`** correlate through the count factor;
  the *residual* (mass ÷ count = mean coercion time) is the informative part.
- **`implausibility_total` and `family_fired`** are the sum and its projection —
  *not* redundant: they land in opposite classes and the driver wants only the
  projection.

**The pair I would drop if forced: `story_length`.** `protagonist_depth` carries
almost the same signal at the optimum (both @4-driven) but is the more meaningful
of the two — it is the axis the engine actually optimizes, and the brief already
flags depth as the axis a knowing driver might trade on. `story_length` adds little
beyond it.

---

## Cross-set: degeneracy warning list

Expected near-constant across the engine's *actual optimal output*, given what the
stack forces — these will not discriminate unless the driver deliberately accepts
sub-optimal tellings:

- `story_length` → pinned at `horizon` (@4/@2/@1 all want maximal length).
- `protagonist_depth` → pinned high (@4 maximizes it).
- `cast_size` → pinned at the agent count (@2 ×8).
- `dyads_touched`, `relation_kinds` → pinned high (@1 breadth).
- `thread_starts`, `implausibility_total` → pinned low (grounding + @-1 minimize).

**The load-bearing caveat, and it is large.** In the runs, *every* feature —
including the FREE ones — was **constant across the strict optimal set** (toy: 40
optima; geopolitics: 9 optima; identical aggregates in both). The optimum is a
single point in feature space; the many optimal answer sets are relabelings with
the same vector. **Diversity therefore does not live in the strict optimal set.**
It lives in the driver's forbid-and-resolve loop, which must accept vectors that
are optimal *only after the forbidden ones are removed* — i.e. equal-cost
alternatives for FREE axes, and consciously `@-1`-suboptimal tellings for the
FREE-modulo-tiebreak axes (tone, timing). A driver that only enumerates strict
optima will see no diversity at all. This is the single most important operational
finding here.

---

## Validation

**Runnable, and run.** Harness: strip the exactly-one `occurs` rule from the
vendored `sequential-horizon.lp` (as the generator does), then solve the engine
modules + `features.lp` against a task with `clingo` 5.8, enumerating optimal
models via the clingo Python API. Two tasks: the **toy** product-launch world
(`toy/`, 3 firms, h5) and the **geopolitics** `imaginary-conflict` instance
(`example/`, 3 countries, h6).

**1 — Behaviour preservation (verified, not assumed).**

| | optimum cost | optimal story set |
|---|---|---|
| toy, without features | `(-7,-9,-19,-3,20)` | 40 stories |
| toy, with features | `(-7,-9,-19,-3,20)` | **same 40 stories** (occurs-projection identical) |
| geopolitics, without features | `(-21,-9,-27,-13,0,20)` | — |
| geopolitics, with features | `(-21,-9,-27,-13,0,20)` | identical optimum |

The optimization vector is unchanged at every priority level, and on the toy the
set of optimal stories (projected away from the new `feature/*` atoms) is
byte-for-byte identical. This matches the structural argument: the module adds only
derived atoms and `#show`, no constraint or objective.

**2 — Observed ranges/variance across the optimal set.** Near-zero, on both tasks —
reported honestly rather than hidden:

```
axis                 toy (40 optima)   geo (9 optima)     variance
story_length         5                 6                  0
protagonist_depth    2                 6                  0
class_variety        3                 6                  0
cast_size            2                 2                  0
coercive_beats       5                 1                  0
conciliatory_beats   0                 4                  0
net_stance_drift     1                 -4                 0
dyads_touched        1                 3                  0
relation_kinds       2                 7                  0
thread_starts        3                 2                  0
implausibility_total 20                20                 0
family_fired         {cont,nov,self}   {cont,nov}         (set: 2–3 values)
opening_sign / terminal_sign  pos/pos  pos/neg            constant
protagonist / antagonist      (pinned) (pinned)           constant
```

The pairwise correlation matrix is undefined — **every numeric axis is constant
within each optimal set, so no correlation can be computed.** Stating a matrix of
numbers here would be fabrication. The *predicted* correlations are in the
redundancy assessment above, marked as predicted.

**3 — The forbid-and-resolve probe (the driver's own loop), geopolitics h6.** For
each axis, forbid its optimal value and re-solve to the new optimum; the tier at
which cost drops is the classifier. This is the experiment that actually
discriminates FREE from CONTESTED, and it ran to completion:

```
axis                 forbid optimal value -> new optimum        reading
story_length         drops @4 depth   (-21 -> -15)              CONTESTED @4   ✓
protagonist_depth    drops @4 depth   (-21 -> -20)              CONTESTED @4   ✓
dyads_touched        drops @4 depth   (-21 -> -15)              CONTESTED @4   ✓
cast_size            drops @2         (-27 -> -19)              CONTESTED @2   ✓
class_variety        drops @2         (-27 -> -22)              free, task-pinned @2 *
net_stance_drift     drops @2         (-27 -> -22)              free, task-pinned @2 *
terminal_sign        drops @2         (-27 -> -22)              free, task-pinned @2 *
thread_starts        drops @1         (-13 -> -12)              NOT AN AXIS (quality) ✓
opening_sign         drops @1         (-13 -> -12)              free, task-pinned @1 *
relation_kinds       drops @1         (-13 -> -12)              free, task-pinned @1 *
coercion_time_mass   drops @-1 only   (20 -> 25)                FREE ✓
coercive_beats       drops @-1 only   (20 -> 25)                FREE ✓
conciliatory_beats   drops @-1 only   (20 -> 25)                FREE ✓
implausibility_total drops @-1 only   (20 -> 25)                NOT AN AXIS (== @-1) ✓
protagonist          UNSAT (forbidden value)                    pinned by instance fact
antagonist           UNSAT (forbidden value)                    pinned by instance fact
```

**How to read the `*` rows honestly.** The clean confirmations are the axes that
drop at `@-1` only (the three tone/timing features — genuinely FREE, the sole cost a
+5 ordinariness tiebreak) and the axes that drop at `@4`/`@2` (genuinely
CONTESTED). The `*` rows are the limit of what a **3-agent** instance can show:
`class_variety`, `net_stance_drift`, `opening_sign`, `relation_kinds` are
structurally free (the objective's rules never mention them), but the
feasible-optimal region on so small a task is nearly a single point, so forbidding
the optimal value forces a *feasibility* compromise that happens to cost a story
tier — **task-pinning, not an objective preference.** On a record with more agents
and classes there is room to vary these at equal cost; exhibiting that needs a
richer instance than the toy tasks shipped here, and I mark those confirmations
**predicted** rather than observed. `protagonist`/`antagonist` are pinned by facts
in this instance (`focalCountry(...)`), so the election that makes them CONTESTED
axes is not exercised here — also predicted.

**Net:** preservation is observed and airtight; the CONTESTED verdicts for
depth/length/cast/dyads and the FREE verdicts for the tone/timing trio are observed;
the remaining FREE and the categorical-election verdicts are reasoned from the
objective stack and marked predicted, with the reason the available instances cannot
observe them stated plainly.

---

## Features the one-rule constraint defeated

Two features I wanted are genuinely inexpressible in one rule, because they need a
**nested aggregate** (an aggregate over a set that is itself defined by a per-key
aggregate). ASP has no nested-aggregate syntax; each needs an auxiliary rule for
the inner aggregate. I did **not** split them silently or drop them — they are the
cost the constraint imposed:

- **`participant_concentration`** — the busiest actor's share of the beats, the
  Gini-flavoured "is this one country's story or a genuine multi-party crisis"
  axis. Wants `#max` over per-actor `#count`:
  ```prolog
  % ILLEGAL (nested aggregate): the inner #count would need its own rule
  feature(busiest_actor, N) :- query(t),
      N = #max{ M,A : M = #count{ TT : actor(A,TT) } }.
  ```
  Two-rule form: `actorLoad(A,M) :- query(t), agent(A), M = #count{...}.` then
  `feature(busiest_actor, N) :- N = #max{ M,A : actorLoad(A,M) }.` **This is a real
  loss** — concentration is an independent participant axis (a story can have cast 3
  yet be 80% one actor), and it is orthogonal to everything above. *Partial
  single-rule alternative:* emit the whole distribution as `feature(actor_load(A),
  M)` and let the driver compute concentration — but that changes the head to
  `feature/2` with a compound key and pushes the reduction into the driver, so I
  left it out rather than half-do it.

- **`max_fanout`** — the widest branch point in the causal graph (a beat many later
  beats lean on), the "hub vs relay chain" shape. Wants `#max` over per-beat
  out-degree `#count`:
  ```prolog
  % ILLEGAL (nested aggregate)
  feature(max_fanout, N) :- query(t),
      N = #max{ M,TT : M = #count{ T2 : chainEdge(TT,T2) } }.
  ```
  Needs the same inner-aggregate helper. **Real loss:** branching-vs-linear is a
  structural axis distinct from depth and edge-count (a depth-6 relay chain and a
  depth-3 hub-and-spoke have the same length and different shape).

Everything else fit one rule without contortion. Two features (`opening_sign`,
`terminal_sign`) lean on an aggregate-assignment-in-body (`TF = #min{...}` beside
`directed(...)`) which is legal and readable but worth noting as the least obvious
construction in the file.

**One interface predicate I would propose (but did not add).** A clean
`edge_count`/branching feature is expressible today via `chainEdge`, but a *terminal
vs early* structural axis — where in the chain the branching sits — would read more
naturally if the interface exposed a per-beat `outDegree(TT, K)` read-back. I flag
it as a proposal, per the brief; I have not added it.
