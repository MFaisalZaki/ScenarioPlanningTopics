# Refactor report — v4 monolith → engine / interface / domain


> **Layout note (added later).** The encoding directory has since been split
> into `core/` (the engine) and `cameo/` (the topic). Bare filenames below —
> `chain.lp`, `realism.lp`, … — now live under `core/`; `geopolitics.lp` and
> `example/` under `cameo/`. `toy/` is unchanged. This document is a record of
> the work as it was done and is otherwise left as written; `TOPIC.md` §5 has
> the current layout.

The v4 encoding (`src/encodings/*.lp`, 11 files) generated geopolitical
scenarios on a compiled plasp planning base. This refactor separates the
**generic scenario-planning machinery** from the **geopolitics content**,
joined by a thin interface, so that swapping one file retargets the whole
engine.

## The four files (dependencies flow downward)

| # | file | role | changes to retarget |
|---|------|------|---------------------|
| 1 | `sequential-horizon.lp` (plasp package) | the sequential planning base | **none** — untouched |
| 2 | `scenario-engine.lp` | generic scenario machinery — names no fluent or action class | **none** |
| 3 | `interface.lp` | the abstract predicates the engine reads and any domain supplies | **none** |
| 4 | `geopolitics.lp` | fills the interface + the irreducibly topical families | **replace this file** |

Proof that #4 is the only seam: `toy/toy-launch.lp` + `toy/toy-task.lp`
implement the *same* interface for an unrelated domain (competitive product
launches) and run on files 1–3 **byte-for-byte unchanged** (see
*Proof of genericity* below).

The litmus test applied to every rule: *does the body reference only
structural predicates (the reification schema `event1..4/holds1/holds2/
occurs/caused/…`, the causal chain, pacing, the objective stack, the
abduction mechanism, and the interface predicates) — or a content
fluent/class (`hostile`, `economy`, `ceasefire`, `escalationLevel`, CAMEO
roots)?* Structural → engine. Content → the structure becomes an engine
template over interface predicates, and the content becomes a domain fill.

---

## The interface (file 3)

The core world interface is six predicates. Every one is coupling, so each
earns its place:

| predicate | what it abstracts | why it must exist |
|---|---|---|
| `agent(A)` | the principals (countries; firms) | the compiled task also holds non-principal objects (population groups, products); every pair template must not range over them. This is the one predicate beyond the brief's suggested five — the alternative (templates ranging over *all* task objects) silently changes behavior. |
| `actionIntensity(C,L)` / `actionSign(C, pos\|neutral\|neg)` | the signed intensity ladder over action classes | powers bolt, ladder_jump, the campaign shape, the role clash, and the conciliation gate — one ladder, five templates. Geopolitics fills it from its escalation ladder; conciliatory classes are sign `neg`. |
| `tie(A,B,t)` | any standing relation, either direction | the engine only ever asks "are these two strangers?" (bolt). *Which* relations count is the domain's list. |
| `directed(C,S,T,t)` | an actor-on-actor act of class C | only the domain knows which argument positions of which schemas are (actor, target) and which are exempt (mediation, diversion). |
| `motive(A,V,W)` | what an actor plays for | already domain-neutral in form; powers the stakes objective and own_goal. |
| `capacity(A,X,t)` | a scalar health/resource level | powers kick_when_down; geopolitics fills it from `economy`, firms from market share. |

Three **optional structural** predicates (engine templates that read them go
quiet if the domain omits them): `stanceAt(A,B,R,t)` (the ranked relation
ladder as a number — powers bad_faith / see_saw / drift_glut),
`pressureStanding(A,B,t)` (a standing coercive posture accepted as
ladder-jump prelude), `driftRate(K,M)` (the record's own churn — bounds net
drift).

Seven **template fills** (content menus for engine templates):
`gateWeight/2`, `driven/3`, `chainEdge/2`, `sustainedClass/1`,
`symmetricClass/1`, `brokerSymClass/1`, `rarity/2`.

The **abduction** contract (`candidatePremise/1`, `premiseDriver/4`), the
**role** contract (`protagonist/1`, `antagonist/1`, `dismissedClash/2`),
and the **budget** contract (`inPool/2`, `poolCap/3`, `implausibility/4`).
Each is justified under *Seams* below.

---

## Deliverable 2 — migration table

Family/rule → destination → deciding predicates. "engine template" means the
*shape* moved to `scenario-engine.lp` reading interface predicates; the
*content* became a fill in `geopolitics.lp`.

### generate.lp (core + shared vocabulary + objectives)

| rule / block | → | rationale (deciding predicates) |
|---|---|---|
| `#const min_len`; closed-world init completion | engine | pacing knob; reads `variable/initialState/numVariable` — planning schema |
| `holds1/holds2` projections | engine | reification of plasp boolean fluents; no fluent names |
| `readsNumeric/2` | engine | `numPrecondition` only — planning schema |
| `event1..4`, `eventName`, `involved`, `actor` | engine | `occurs/2` unpacking — pure reification |
| `interacted`, `recentlyInteracted` | engine | `involved` + `agent`; window is `#const contact_window` |
| causal chain `written/standingWrite/supports/wroteNumeric/grounded` | engine | `caused/precondition/readsNumeric/numEffect/numAssign` only |
| `{occurs} 1`, `acted`, `stopped`, `beatMoved`, no-vacuous-step, silence-absorbing | engine | generation core; `caused/holds/numEffect/numAssign` only |
| `#maximize` motives @2; `relationShifted` breadth @1; cast bid `8@2`; ordinariness `#minimize` @-1 | engine | reads interface `motive` + reification schema + `directed` + `implausibility` |
| `#script (python)` (`@base/@q/@pddl/main`) | engine | toolchain plumbing — must live in exactly one loaded file |
| `country(C) :- has(C,type("country"))`; `agent(C):-country(C)` | domain | `type("country")` is content; fills `agent` |
| `economy` projection | domain | fluent name `"economy"`; fills `capacity` |
| `dyadExempt` facts; `dyad/4` (incl. `join_war`) | domain | class names; supplies interface `directed` |
| `tieFluent`, `affiliativeStake`, `adversarialStake` | domain | fluent names + the compiled variable-naming convention |
| `#defined escalationLevel/2` | domain | driver-fact name; fills `actionIntensity` / `actionSign` |
| `moodSettled` | domain | fluent `"discontent"`, classes `deescalate_relief`/`lift_sanctions` |

### The realism families

| family / rule | → | rationale |
|---|---|---|
| **coher** `bolt` | engine `contact/bolt` | a serious move between strangers — reads sign+intensity, `directed`, `tie`, `recentlyInteracted` only |
| **coher** `loose_thread` | engine `continuity/loose_thread` | dramaturgy — reads `acted`/`grounded` only; **most generic**, no domain grounding |
| **coher** `capitulation`, `groundless_campaign` | domain (`coher`) | `concessionClass`, `pressed`, `premiseCampaign`, the ladder-state pressure list |
| **dynam** `ladder_jump` | engine `pacing/ladder_jump` | top-rung move (`maxIntensity`) with no prelude; `in_conflict` prelude folded into domain `pressureStanding` |
| **dynam** `bad_faith`, `see_saw`, `drift_glut` | engine `pacing/*` | stance up-and-back-down / reversal / net drift — reads `stanceAt`, `driftRate` |
| **dynam** `stutter`, `retold` | engine `repetition/*` | dramaturgy — same-action / same-class reruns; `sustainedClass`/`symmetricClass`/`brokerSymClass` fills |
| **dynam** `flip_flop`, `truce_broken`, `blitz_peace`, `dangling`, `loaded_gun` | domain (`dynam`) | `deescalationBeat`, `ceasefire`, `mobilized`, `pairCalm` — named classes/fluents |
| **rational** `kick_when_down`, `own_goal` | engine `selfinterest/*` | grave move on a ruined `capacity`; moving the world against a `motive` |
| **rational** `punish_concession`, `lurch`, `wartime_recovery`, `upstream_aid`, `cross_purposes`, `coerce_stake`, `leverage_for_nothing` | domain (`rational`) | named CAMEO classes + `economy` |
| **freq** `base_rate`, `unlisted` | engine `novelty/*` | rarity-by-class mechanism; `rarity/2` fill; the CAMEO root tables stay domain |
| **motive** conciliation gate (`thaw_from_nowhere`, `talks_from_nowhere`) | engine `motivation/thaw_from_nowhere` | sign-`neg` act with no `driven` — `gateWeight` fill; `talks_from_nowhere(S,T)` → `thaw_from_nowhere("consult",S,T)` |
| **motive** the whole driver menu, registers, broker, `liveMark`, `momentum` | domain (`motivation`) | 25+ named-fluent drivers, CAMEO classes |
| **motive** `statesmanship_from_nowhere` | domain (`motivation`) | a broker beat is not a `directed` dyad; the engine gate cannot reach it |
| **doctrine** `unripe_peace`, `audience_cost`, `abandonment`, `gunboat` | domain (`doctrine`) | **kept topical entire** — Zartman/Fearon/Leeds/George map one-to-one onto named IR theories; a domain-independent analog would be false generality |
| **assume** `0{posit}1`, `@0` minimize, coverage floor, `carried` | engine | the abduction *mechanism* is generic |
| **assume** the premise menu, `premiseCampaign`, `premiseDriver`, rebuttals | domain | the *content* menu (`quiet_understanding`, `hidden_grievance`, …) |

### The roles

| block | → | rationale |
|---|---|---|
| depth objective @4, `chainEdge:-supports`, `depth`, `protagBeat`, `protagonistMoved` | engine | chain-climbing over `chainEdge` + `directed`; breadth demoted to @1 |
| spine @3, `roleClash`, exchange (`answeredSpine`, `engagedAntagonist`), opposition ticket (`hasClash`) | engine | reads `protagonist/antagonist/directed/actionIntensity/dismissedClash` |
| protagonist / antagonist / supporter **election** (record-gated) | domain | reads `observed/4`, `momentum`, `contested` — record data |
| `boughtOff` → `dismissedClash` | domain | class `concede_demand` |
| the whole **supporter** file (`helpBeat`, `spineHelp`, `disloyal`, its @3 bid) | domain | reads `patronBeat/provide_aid/form_alliance/arm_ally` — named classes (see *Seams*) |

---

## Deliverable 3 — seams (rules that reached past the interface)

Every place a would-be-generic rule touched a content fluent, and how it was
resolved.

1. **`bolt` read a 12-fluent "any relation" list** (`hostile`, `tense`,
   `in_conflict`, `sanctions`, `talks`, `partners`, `allied`, `mobilized`,
   `dependent`, `adjacent`, `aid`, `occupies`). → new interface predicate
   **`tie(A,B,t)`**; geopolitics unions its 12 fluents both ways. Justified:
   the "are they strangers?" question is genuinely generic; the fluent list
   is not.

2. **`ladder_jump` read `not holds2("in_conflict",…)` directly**, separate
   from its prelude. → folded into **`pressureStanding`**: geopolitics maps
   `in_conflict` (raw) and live `mobilized`/`sanctions` into it, and the
   engine template accepts `pressureStanding(t-1)` as prelude. De Morgan
   confirms `not(in_conflict) ∧ not(prelude₀) ≡ not(prelude)`.

3. **`bad_faith`/`see_saw`/`drift_glut` read the named ladder rungs**
   (`ladderLevelAt` over `neutral/tense/hostile/in_conflict`). → interface
   **`stanceAt(A,B,R,t)`** carries the rung as a *number*; the domain does
   the fluent→rank mapping. Engine `downshift`/`upshift` compare numbers.

4. **The conciliation gate priced named classes at two weights** (thaw = 5,
   consult = 3, summit = 0/unpriced). → interface **`gateWeight(C,W)`**: a
   sign-`neg` class with no `gateWeight` is tracked but never priced
   (reproducing summit exactly). The gate fires on `actionSign(C,neg)` +
   `gateWeight`; the reason `talks_from_nowhere(S,T)` becomes
   `thaw_from_nowhere("consult",S,T)` (documented rename).

5. **The dramaturgy exemptions were class lists** (`sustained`, `symClass`,
   `symBroker`). → interface **`sustainedClass`/`symmetricClass`/
   `brokerSymClass`**. This is the *most* generic family (no domain
   grounding at all), so only the exemption lists are content.

6. **The conciliation gate's `not driven` and the depth chain's `chainEdge`
   are domain-derived but engine-read.** → **`driven(S,T,t)`** and
   **`chainEdge(TT,t)`** are interface predicates the domain writes and the
   engine reads. The engine *adds* its own mechanical `chainEdge:-supports`
   and climbs the union. This is a genuine cross-layer recursion
   (engine `motiveDriven` ← domain `implausibility(motivation,…)` ← domain
   drivers ← engine `motiveDriven`), stratified by strictly-backward time
   and by the shared `motivation` family tag. Flagged, not hidden.

7. **`statesmanship_from_nowhere` (the mediation gate) could not be folded
   into the engine's `thaw_from_nowhere`** because a broker act
   `mediate(M,S,T)` is `dyadExempt` — not a `directed` dyad. Resolved by
   leaving it **domain-derived**, emitting `implausibility(motivation, …)`
   into the shared pool. A false "generic mediation gate" would have needed
   a 3-actor `directed` variant in the interface — more coupling than the
   one domain rule it would save.

8. **The supporter role (the brief's expected hardest seam).** `helpBeat`/
   `spineHelp`/`disloyal` read specific aid/alliance/broker classes
   (`provide_aid`, `form_alliance`, `arm_ally`, `sustain_ally`, `back_ally`,
   `join_war`, `mediate`) — not just sign + `directed`. The *opposition*
   ticket generalized cleanly (`roleClash` over `actionIntensity` +
   `dismissedClash`), so it moved to the engine. The *support* ticket did
   **not**: "help" is a positive act toward a beneficiary against a third
   party — a patronage relation with no domain-independent form. Rather than
   invent one (`supportSign`? a 3-actor `aids(patron,client,foe)`?), the
   whole supporter file **stays in `geopolitics.lp`**, its @3 bid riding the
   engine's spine tier. **Reported as conservatively-placed domain content,
   not forced generic** — this is the seam the brief said would take the
   most judgment, and the judgment is: leave it topical.

9. **Budgets.** Six per-family `#sum > b_F` constraints became **one engine
   template** over `poolCap`/`inPool`; each engine family joins the domain
   family it was split from (see below). No budget weakened.

---

## Budget pooling (behavior-preserving)

The engine owns one constraint:

```
:- query(t), poolCap(P,B,t), #sum{ W,F,R,TT : implausibility(F,R,TT,W), inPool(F,P) } > B.
```

`geopolitics.lp` declares the pools so every charge counts against exactly
the cap it did before:

| pool | families | cap |
|---|---|---|
| `p_coher` | `coher` + `contact` + `continuity` | `b_coher = 6` |
| `p_dynam` | `dynam` + `pacing` + `repetition` | `b_dynam = 8` |
| `p_rational` | `rational` + `selfinterest` | `b_rational = 6` |
| `p_freq` | `novelty` | `b_freq + 2·t` |
| `p_motive` | `motivation` | `b_motive = 6` |
| `p_doctrine` | `doctrine` | `b_doctrine = 8` |

Why it is exact: within a family, `(W,R,TT)` uniquely identifies each atom
(the reason `R` carries all distinguishing arguments), so adding `F` to the
`#sum` tuple can never merge or split charges. The pooled sum over
`{coher, contact, continuity}` has the identical multiset of weights the old
`coher` sum did. The `@-1` ordinariness `#minimize` is over *all* families
and is invariant under the renames (same weights).

---

## Behavior preservation — empirical results

`clingo 5.8.0` (Python-enabled), single-threaded, deterministic. For each
instance: the same task+driver facts fed to OLD (`src/encodings/*`) and NEW
(`scenario-engine + interface + geopolitics`). Diffed on `occurs/2` (the
story), the 20–38 shown report atoms, the optimum cost vector, and
`implausibility/4` after the documented family rename.

| instance | horizon | cost vector (identical) | occurs | report | implausibility | result |
|---|---|---|---|---|---|---|
| 2026-07-22-h5 | 5 | `[-15,-11,-161,-8,0,27]` | 5 | 30 | 8 | preserved¹ |
| 2026-07-21-h4 | 4 | `[-10,-9,-131,-10,0,27]` | 4 | 20 | 8 | **exact** |
| 2026-07-22-h6 | 6 | `[-21,-12,-161,-11,0,33]` | 6 | 38 | 10 | preserved¹ |
| 2025-10-08-h5 | 5 | `[-14,-8,-76,-4,0,29]` | 5 | 23 | 9 | **exact** |
| 2025-11-07 | 5 | `[-15,-104,-7,0,23]` | 5 | 18 | 7 | **exact** |

¹ *The single optimum differs only in which interchangeable compiled action
variant clingo prints (`mediate_1` vs `mediate_2`; or the symmetric broker
orientation `mediate(M,S,T)` vs `mediate(M,T,S)`), which `@base` folds to the
same lifted act. Confirmed by two stronger checks:*

- **Whole optimal face** (all optima enumerated, variant suffix folded):
  h5 → OLD and NEW both have **192 optimal models = 24 distinct lifted
  stories, sets identical**; h6 → both **128 models = 16 lifted stories,
  sets identical**. The refactor preserves not one optimum but the entire
  optimal face.
- **Whole feasible space** (brave consequences, optimization ignored) on
  2025-11-07: OLD and NEW derive the **identical set of 225 `implausibility`
  atoms and 298 `drivenBy` atoms** (mod rename) across *every* admissible
  story — exercising 12 templates including engine families absent from any
  optimum (`repetition/retold`, `selfinterest/kick_when_down`, `pacing/
  see_saw`+`drift_glut`, `continuity/loose_thread`).

No integrity constraint or budget was weakened; the only intended visible
change is the `implausibility/4` family tag (documented rename table), which
the renderer never keys on (`scenario.py` reads `drivenBy/2`, unchanged).

---

## Deliverable 4 — proof of genericity (the toy domain)

`toy/toy-launch.lp` (85 lines) + `toy/toy-task.lp` (a hand-authored
3-firm instance) implement the interface for **competitive product
launches**: firms as `agent`s, market/PR moves (`undercut`, `smear`,
`price_war`, `takeover` / `co_market`, `partner`) as the signed intensity
ladder, `feud`/`pricewar`/`allied`/`talks` as `tie`s, market `share` as
`capacity`. Run on files 1–3 **unchanged**:

```
clingo seq.lp scenario-engine.lp interface.lp toy/toy-launch.lp toy/toy-task.lp
```

An optimal 5-beat scenario is produced (hooli partners acme, then a mutual
price war), and brave consequences confirm the generic templates fire on
firm data — **all four the brief named, plus six more**:

| template | fires as |
|---|---|
| **bolt from the blue** | `contact/bolt("poach",acme,hooli)` — a cold move between strangers |
| **ladder jump** | `pacing/ladder_jump("takeover",acme,globex)` — the top rung with no prelude |
| **thaw from nowhere** | `motivation/thaw_from_nowhere("co_market",acme,hooli)` — an unmotivated overture |
| **dramaturgy: stutter** | `repetition/stutter("co_market")` |
| **dramaturgy: retold** | `repetition/retold("co_market",acme,globex)` |
| **dramaturgy: loose_thread** | `continuity/loose_thread(2)` |
| *(bonus)* bad_faith, see_saw, kick_when_down, base_rate | all fire correctly |

None reached into a firm-specific fluent — every one reads only interface
predicates the domain filled. **No generic family leaked content.**

*Not exercised by the toy (honest scope):* `own_goal` (needs an adverse
`motive` move — trivial to add), `novelty/unlisted` (the toy's `rarity`
table is total), `motivation/statesmanship` (no broker class — optional),
`pacing/drift_glut` (no `driftRate` — optional). These are domain-optional or
absent by construction, not leaks.

---

## Running / swapping the domain

- **Geopolitics** (behavior-identical to v4): point the driver's
  `ENCODINGS_DIR` at `src/encodings-v5/` (loads `scenario-engine.lp`,
  `interface.lp`, `geopolitics.lp`). The one-line change is the entire
  integration; `scenario.py`'s renderer needs no edits.
- **A new domain**: write a `<domain>.lp` filling `interface.lp` and drop it
  in place of `geopolitics.lp`. Files 1–3 never change.

Reproduce every number above with the harness in the session scratchpad
(`solve.py`, `diff.py`, `enum.py`, `brave.py`, `harness.sh`).
