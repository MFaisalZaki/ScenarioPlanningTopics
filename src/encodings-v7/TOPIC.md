# TOPIC.md — writing a topic (domain) file for the scenario engine

A **topic** file supplies one domain (geopolitics, product-launch firms, …) to
the domain-independent engine. Swapping the topic retargets the whole engine
with zero edits to it. `cameo/geopolitics.lp` is the live topic;
`toy/toy-launch.lp` is a second, deliberately tiny one that proves the families
are generic. The engine itself is everything under `core/` (§5).

The contract has two directions, both declared in `interface.lp`:

* **domain → engine** — predicates the topic **supplies** and the engine reads.
* **engine → topic** — engine-derived predicates the topic **reads back**.
  Because these are declared `#defined`, omitting an engine layer makes the
  topic's dependent rules go *quiet* instead of failing to ground.

A topic is loaded together with the engine layers (see *Load order* at the end).
It normally opens the same three program parts the engine uses: `#program base.`
(t = 0 / static facts), `#program step(t).` (per-beat), `#program check(t).`
(whole-story, query-gated).

---

## 1. What a topic MUST supply

Without these the engine has no world to judge. (Declared in `interface.lp`,
"Core world interface".)

| Predicate | Meaning |
|---|---|
| `agent(A)` | The principals whose pairwise dealings make the story. Every pair template ranges over `agent`, not over incidental task objects. |
| `actionIntensity(Class,L)` | The intensity ladder over action classes (`L ≥ 1`; the max L is "top rung"). |
| `actionSign(Class, pos\|neutral\|neg)` | Coercive / background / conciliatory. |
| `tie(A,B,t)` | Some standing relation holds on `(A,B)` in state `t` (fill symmetrically). |
| `directed(Class,Source,Target,t)` | The beat at `t` is an actor-on-actor act. Only the domain knows which schema positions are (actor, target) and which classes are exempt. |
| `motive(Actor,Var,W)` | What an actor plays for (`W>0`) / against (`W<0`). Powers the stakes objective and `own_goal`. |
| `capacity(Actor,X,t)` | A scalar health/resource level in state `t`. Powers `kick_when_down`. |

At least one `protagonist/1` (and, if you want the exchange objective and the
opposition ticket, `antagonist/1`) is needed for `roles.lp` to bite — but the
engine does not *force* their presence, so a role-free topic simply doesn't
exercise `roles.lp`.

## 2. What a topic MAY supply

Engine templates that read these go **quiet if absent** (they are `#defined`).

**Optional world structure**
`stanceAt(A,B,R,t)` (ranked stance ladder → `bad_faith`, `see_saw`,
`drift_glut`) · `pressureStanding(A,B,t)` (standing coercive posture → accepted
as `ladder_jump` prelude) · `driftRate(K,M)` (the record's churn → bounds net
drift) · `resourceOf(V,A)` (V is A's own resource → blocks self-inflicted
numeric chain grounding).

**Template content menus**
`gateWeight(Class,W)` (which neg classes the conciliation gate prices) ·
`driven(S,T,t)` (a found reason, silences the gate) · `chainEdge(TT,t)` (narrative
edges added to the engine's mechanical ones) · `sustainedClass/1`,
`symmetricClass/1`, `brokerSymClass/1` (repetition exemptions / symmetries) ·
`rarity(Class,W)` (base-rate rarity).

**Abduction** `candidatePremise(A)` (the premise menu) · `premiseDriver(S,T,A,t)`
(which beats a premise licenses). *(Rebuttal — the story must not contradict its
premise — stays in the topic as constraints over its own projections.)*

**Roles** `protagonist/1` · `antagonist/1` · `dismissedClash(A,TT)` (disqualify a
clash from punching A's opposition ticket).

**Realism budgets** `inPool(Family,Pool)` (family → pool) · `poolCap(Pool,B,t)`
(the per-pool cap, declared inside `check(t)`; may scale with `t`). A topic may
also **write** its own `implausibility(Family,Reason,t,W)` charges on the shared
bus (see §3).

## 3. What a topic MAY read back — and which module it implies

These are engine-derived. **Citing one creates a load-time dependency on the
module that supplies it** — drop that module and the topic rule goes quiet.
(Declared in `interface.lp`, "engine → topic".)

| Read-back | Supplied by | Drop that module ⇒ |
|---|---|---|
| `holds1/3`, `holds2/4` | `reification.lp` | named-fluent reads go quiet |
| `event1/3`, `event2/4`, `event3/5`, `event4/6` | `reification.lp` | beat-shape reads go quiet |
| `interacted/3`, `campaign/3` | `shapes.lp` | contact/campaign reads go quiet |
| `motiveDriven/1` | `realism.lp` | motivation-propagation reads go quiet |
| `posit/1` | `abduction.lp` | premise-conditioned rules go quiet |
| `roleClash/2` | `roles.lp` | `dismissedClash`-style rules go quiet |
| `implausibility/4` | **bus** (see below) | — |

`reification.lp` and `runtime.lp` are the base a topic leans on most heavily
(`event*`/`holds*`, and `@base`/`@q`/`@pddl`); treat them as mandatory in
practice.

**`implausibility/4` is a bus, not a module's export.** It has several writers
(`chain.lp`'s `loose_thread`, every `realism.lp` family, and topics that add
their own families) and exactly one reader (`budget.lp`, which sums it per pool
and runs the `@-1` ordinariness tiebreak). Its single `#defined` lives on the
seam in `interface.lp`. A topic that only *writes* charges needs `budget.lp`
loaded for them to be capped/scored; a topic never *reads* `implausibility/4`.

## 4. Spelling bridges

`runtime.lp` provides three grounding-time functions a topic may use: `@base(N)`
(fold a compiled action-variant name back to the lifted name), `@q(name)` (task
spelling: dashes→underscores), `@pddl(term)` (back to task vocabulary:
underscores→dashes, for shown report atoms). Using any of them makes `runtime.lp`
a dependency — but `runtime.lp` is mandatory anyway (it carries the only
`#script`).

## 5. Directory layout and load order

The split between engine and topic is a directory split:

```
encodings-v7/
  core/            the engine — every file below is domain-independent
  cameo/           the live topic (geopolitics.lp) + its instance in example/
  toy/             a second topic (product-launch firms) + its instance
  *.md, encoding-guide.*   the docs, covering both layers
```

The driver loads `core/*.lp` then `cameo/*.lp` — both layers entire, listed
explicitly rather than walked, so a stray `.lp` cannot silently join the program
and a renamed layer fails loudly instead of quietly assembling an engine with a
concern missing. The fixtures (`cameo/example/`, `toy/`) are **not** loaded by
the driver; they are alternative instances for manual runs.

The engine is order-tolerant under clingo (constants, `#defined`, `#script`
registration and rule completion are all resolved globally, verified on the toy
and example tasks), so the order below is a **reading** order, not a
requirement. For a manual `clingo …` run:

```
core/tuning.lp  core/runtime.lp  sequential-horizon.lp  core/scenario-core.lp
core/reification.lp  core/interface.lp  core/shapes.lp  core/chain.lp
core/roles.lp  core/consequence.lp  core/realism.lp  core/abduction.lp
core/budget.lp  core/features.lp  <topic>.lp
```

(`sequential-horizon.lp` is not in this directory at all — it is vendored under
`venv/.../aspplanners/plasp/encodings/` and read from there; see
`PLANNER-DEPENDENCIES.md`. `core/features.lp` is pure read-out and may be
omitted freely — see `FEATURES.md`.)

To **withdraw a layer**, remove its file from the load set (e.g. rename
`core/abduction.lp` out of `core/` to drop the premise license). The topic keeps
grounding as long as it only reads that layer's predicates through the
`core/interface.lp` `#defined` declarations.

To **add a topic**, give it its own sibling directory and point the driver's
`ENCODING_LAYERS` at it in place of `cameo` — nothing in `core/` changes.
