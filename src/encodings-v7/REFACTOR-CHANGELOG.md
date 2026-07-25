# REFACTOR-CHANGELOG.md — splitting `scenario-engine.lp` into layered modules


> **Layout note (added later).** The encoding directory has since been split
> into `core/` (the engine) and `cameo/` (the topic). Bare filenames below —
> `chain.lp`, `realism.lp`, … — now live under `core/`; `geopolitics.lp` and
> `example/` under `cameo/`. `toy/` is unchanged. This document is a record of
> the work as it was done and is otherwise left as written; `TOPIC.md` §5 has
> the current layout.

Behaviour-preserving split of the ~450-line monolith `scenario-engine.lp` into
11 modules, plus a bidirectional `interface.lp` and two defensive driver
changes. **No rule was dropped or invented**; exactly one rule was merged
(Requirement A). Semantic equivalence is demonstrated, not asserted — see
*Acceptance evidence*.

## Baseline provenance (read this first)

The working-tree `scenario-engine.lp` **changed under the refactor mid-session**:
the `@4` role objective was reverted from a `deepestChain`-bidding experiment
back to the committed `#maximize { 1@4,TT,D : protagDepth(TT,D) }` form
(consistent with the repo's "two-camp role model tried then REVERTED" history,
and matching the brief's own `roles.lp` description). All work here targets a
**frozen snapshot** of the reverted monolith:

* baseline `scenario-engine.lp`: **453 lines, md5 `208ca74e95128a615f435ce3f4651f54`**

If the on-disk monolith differed from this when you read it, re-run acceptance
against the current file before trusting the diff.

`aspplanners` version for the vendored planner: **0.1.0**. The numeric-fluent
rules in `sequential-horizon.lp` are a **local extension, not stock plasp** (see
`PLANNER-DEPENDENCIES.md`).

## Files

**Created (11 engine modules + 3 docs):**
`tuning.lp`, `runtime.lp`, `scenario-core.lp`, `reification.lp`, `shapes.lp`,
`chain.lp`, `roles.lp`, `consequence.lp`, `realism.lp`, `abduction.lp`,
`budget.lp`; `PLANNER-DEPENDENCIES.md`, `TOPIC.md`, `REFACTOR-CHANGELOG.md`.

**Modified:** `interface.lp` (added engine → topic section; relocated the
`implausibility/4` bus declaration). `../cameo_scenario_generator.py` (strip
made fail-loud).

**Removed:** `scenario-engine.lp` (fully replaced by the 11 modules; recoverable
from git HEAD). Removal is required because the driver auto-loads every `*.lp`
in this directory — leaving it would double-define every rule.

**Byte-identical / untouched:** `sequential-horizon.lp` (vendored, md5
`f6f2400806a6deef18024857f575edd4`, confirmed unchanged), `geopolitics.lp`,
`toy/*`, `example/*`.

## Module manifest — where every rule went

Format: `module` — `part`: rules. Part membership is **preserved exactly**; a
module spanning several parts reopens each with its own `#program` directive.

**Non-layer**
* `tuning.lp` — all 17 `#const`s (global; the CLI `-c` override file).
* `runtime.lp` — the single `#script (python)` block (`@base`, `@q`, `@pddl`,
  `main`), **byte-for-byte** the monolith's (39 lines, verified).

**Base modules**
* `scenario-core.lp` — *base*: closed-world completion, `#show occurs/2`. *step*:
  at-most-one `{occurs}1`, `acted`/`stopped`, three `beatMoved` rules + the
  non-vacuity constraint, the absorbing-silence constraint. *check*: min-length
  constraint, horizon fence.
* `reification.lp` — *base*: `holds1`/`holds2` at t=0. *step*: `event1..event4`,
  `eventName`, `involved`, `actor`, `holds1`/`holds2`.
* `shapes.lp` — *base*: `maxIntensity`. *step*: `interacted`,
  `recentlyInteracted`, `coerciveBeat`, `campaign`, `downshift`, `upshift`.

**Concern modules (each owns BOTH its constraints and its objectives)**
* `chain.lp` — *base*: `readsNumeric` (×2). *step*: `written` **(merged, see
  Req A)**, `standingWrite` (×2), `supports` (×2), `wroteNumeric` (×2),
  `selfInflictedNumeric`, `grounded`, `chainEdge` (mechanical edge), `depth`
  (×2). *check*: `firstBeat`, the `loose_thread` charge. Derives `depth`, does
  not bid on it.
* `roles.lp` — *step*: `protagBeat`, `spineBeat` (×2), `roleClash`. *check*:
  `protagDepth` + the `@4` maximize, `deepestChain` + `#show deepestChain/1`,
  `hasClash` + the opposition-ticket constraint, `spineBeatFrom` (×2),
  `answeredSpine` + `@3` maximize, `engagedAntagonist` + `@3` maximize,
  `#show spineBeat/1`, `#show answeredSpine/1`.
* `consequence.lp` — *check*: the stakes `@2` maximize; `relationShifted` (×2) +
  breadth `@1` maximize; `inPlot` (×2), `castMember` + cast `@2` maximize;
  `protagonistMoved` (×2) + `@1` maximize + `#show protagonistMoved/1`.
* `realism.lp` — *base*: `rarityListed`. *step*: `bolt`; `prelude` (×2) +
  `ladder_jump`; `loudBeat` (×2) + `bad_faith`; `repeatedAction` + `stutter`;
  **7** `retold` rules (event1/2/3/4 straight, event2/3 symmetric, event3
  broker-symmetric); `thaw_from_nowhere`; `motiveDriven` + `motivePriced`;
  `kick_when_down`; `stakeLost` (×2) + `own_goal`; `base_rate` + `unlisted`.
  *check*: `pairCount`, `downshiftCount`, `upshiftCount` + `drift_glut`;
  `shiftAt` (×2), `shiftBetween`, `reversal` + `see_saw`.
* `abduction.lp` — *base*: the `0 {posit} 1` choice, `@0` parsimony minimize,
  `#show assumption/1`. *step*: `carried`. *check*: the coverage-floor
  constraint.
* `budget.lp` — *base*: `#show implausibility/4`. *check*: the `@-1` ordinariness
  minimize, the per-pool cap constraint. The **only reader** of
  `implausibility/4`.

> The `retold` family has **7** rules, not the "six" named in the brief — all 7
> moved to `realism.lp`. `#show occurs/2` is emitted by both the planner and
> `scenario-core.lp` (harmless duplicate; preserved).

## Requirement A — reuse the planner, don't re-derive

**Merged (1):** `chain.lp`, `step(t)`
```prolog
- written(V,t) :- caused(V,_,t), not numVariable(V).
+ written(V,t) :- modified(V,t), not numVariable(V).
```
`sequential-horizon.lp` already computes `modified(Variable,t) :-
caused(Variable,Value,t).`, so `modified(V,t)` holds for exactly the `V` with
some `caused(V,_,t)`. `written` was re-projecting `caused/3`; it now reuses the
planner's projection. Proven identical: the 120 derived `written/2` ground atoms
are byte-identical between monolith and refactor; the only ground-program
difference is that the monolith additionally materialises 327 `#p_caused`
projection auxiliaries that the refactor no longer needs (see *Acceptance*).

**Declined merges (looked alike, are not equivalent — left as-is):**
* `wroteNumeric/2` vs `modified/2`: `wroteNumeric` requires a **non-zero** delta
  (`numEffect(A,V,D), D != 0`), whereas `modified/2` is set even by a zero-delta
  numeric effect. Not equal; merging would wrongly ground the numeric chain on
  no-op writes.
* `standingWrite/4` vs the `holds/3` frame axiom: the brief's explicit exclusion.
  `standingWrite` carries the **writing timestep as provenance** (`T1`); the
  planner's inertia does not. Different information. Both kept.

No other re-derivations of planner-computed predicates were found. (`readsNumeric`,
`interacted`, `beatMoved`, the `holds1`/`holds2` projections, etc. build *on*
planner predicates rather than duplicating a planner derivation.)

## Requirement B — the contract made bidirectional

Added a clearly-separated **engine → topic** section to `interface.lp` declaring
every engine-derived predicate a topic reads back, so any layer can be dropped
without the topic failing to ground. Existing domain → engine declarations are
unchanged.

**`#defined` added (12):**

| Predicate | Supplied by | In brief's table? |
|---|---|---|
| `holds1/3`, `holds2/4`, `event1/3`, `event2/4`, `event3/5` | `reification.lp` | yes |
| `event4/6` | `reification.lp` | **no — found by audit** (geopolitics.lp:260,447,558) |
| `interacted/3`, `campaign/3` | `shapes.lp` | yes |
| `motiveDriven/1` | `realism.lp` | yes |
| `posit/1` | `abduction.lp` | yes |
| `roleClash/2` | `roles.lp` | **no — found by audit** (geopolitics.lp:654, feeds `dismissedClash`) |
| `implausibility/4` | bus (writers: chain/realism/topic; reader: budget) | yes |

`implausibility/4`'s single declaration was **relocated** out of the "Realism
budgets" domain → engine block (where it sat beside `inPool`/`poolCap`) into the
engine → topic section as "the bus", per the brief's "bus, not a module's
export". No writer module declares it.

## Driver changes (`cameo_scenario_generator.py`)

1. **Strip made fail-loud.** The exactly-one strip is still a *tolerant* match
   (any choice-rule head mentioning `occurs`, via `_is_exactly_one_occurs`) but
   now **raises `RuntimeError` unless exactly one rule matches**. A silent
   no-match would have turned the pacing layer off and produced plausible-looking
   one-action-per-step scenarios. The rule is **not** moved, forked, or
   guard-atomed — the strip stays.
2. **No load-list change.** The driver already auto-discovers `*.lp` via
   `sorted(os.listdir)`; removing `scenario-engine.lp` and adding the 11 modules
   needs no code change. Load order is alphabetical and **verified
   order-tolerant** (below).

## Acceptance evidence

Task fixtures (self-contained, no GDELT compile): **toy** =
`toy/toy-{launch,task,roles}.lp` (h=5); **example** =
`geopolitics.lp` + `example/{cameo-schemas,imaginary-conflict}.lp` (h=6). All
runs use a copy of `sequential-horizon.lp` with the exactly-one rule stripped
(mirroring the driver).

1. **Ground-program diff** (`clingo --text`, normalised by sort): the only
   differences are the Requirement A merge — 327 monolith-only `#p_caused`
   projection rules and 120 `written(…):-#p_caused` vs `written(…):-modified`
   rewrites. The 120 derived `written/2` atoms are identical. Every other ground
   rule matches.
2. **Optimisation vectors + full optimal-model sets** (enumerated with
   `--opt-mode=optN --models=0`, projected to `#show` atoms):

   | Task | Cost (all priority levels) | # optimal models | optimal-set fingerprint |
   |---|---|---|---|
   | toy | `-7 -9 -19 -3 20` | 40 | identical (`3e8f539a…`) |
   | example | `-21 -9 -27 -13 0 20` | 8 | identical (`f9a1dcb5…`) |

   Identical across every level including `@0` and `@-1`.
3. **Layer-drop grounding** (Requirement B) on the example:
   * `abduction.lp` omitted → OPTIMUM FOUND, **no warnings**, vector loses `@0`.
   * `roles.lp` omitted → OPTIMUM FOUND, **no warnings**, vector loses `@4`/`@3`.
   * Contrast: with the pre-Requirement-B `interface.lp`, the same drops emit
     `info: atom does not occur in any rule head: posit(…)` / `roleClash(A,TT)`
     — the `#defined`s are what silence them.
4. **Structural equivalence** (comment/`#program`-stripped statement multiset):
   monolith 151 vs modules 151, differing in exactly the one merged rule.
5. **Driver-faithful run**: loading the exact alphabetical `*.lp` glob the driver
   now sees reproduces the example optimum and fingerprint.

## Notes / observations (no inline fixes)

* **No behaviour-changing bug found** in the engine. The split is purely
  structural plus the one documented merge.
* Two brief inaccuracies, recorded rather than acted on: the engine → topic table
  omits `event4/6` and `roleClash/2` (declared anyway, above); and dropping a
  layer today **warns and goes silently quiet**, it does not *fail to ground* as
  the brief phrases it — the `#defined`s convert the warning into intentional
  quiet (and stop it masking a real typo).
* **Baseline drift hazard:** the monolith was edited by another process during
  this refactor. If `scenario-engine.lp` is restored and edited further,
  re-freeze and re-run acceptance before trusting these results.
* **Pre-split prose left as-is:** `MIGRATION.md` (the v4 → v5 migration record)
  and a few topic-file comments still name `scenario-engine.lp` as shorthand for
  "the engine". They were left unchanged to avoid churning files this refactor
  otherwise doesn't touch; this changelog and `TOPIC.md` are the authoritative
  description of the split layout. Only `interface.lp`'s header parenthetical was
  updated (it is the seam file).

## Canonical load order

```
tuning.lp  runtime.lp  sequential-horizon.lp  scenario-core.lp  reification.lp
interface.lp  shapes.lp  chain.lp  roles.lp  consequence.lp
realism.lp  abduction.lp  budget.lp  <topic>.lp
```

Under clingo this order is **not load-bearing** — constants, `#defined`,
`#script` registration and rule completion are resolved globally over all loaded
files before grounding. Verified: the driver's alphabetical auto-load (with
`tuning.lp` **last**) yields byte-identical optimal-model sets on both tasks.
The order above is the dependency-sensible one for manual `clingo …` runs and for
reading.
