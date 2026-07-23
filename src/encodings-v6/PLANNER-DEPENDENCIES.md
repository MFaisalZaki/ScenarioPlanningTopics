# PLANNER-DEPENDENCIES.md

Every predicate the scenario engine reads from the vendored planner encoding
`sequential-horizon.lp`, which module reads it, and whether it is part of
plasp's documented fact format or an internal of the encoding.

Why this file exists: `sequential-horizon.lp` is a **vendored third-party
dependency** (`aspplanners` **0.1.0**, shipping Potassco plasp's
`encodings/sequential-horizon.lp`; the copy in this repo is replaced wholesale
on a dependency upgrade). Every predicate the engine consumes from it is a
coupling a version bump can break, and this refactor deliberately *spreads*
those couplings across modules instead of concentrating them in one file. This
inventory is what makes an upgrade checkable: after bumping `aspplanners`, re-run
the acceptance harness and re-confirm each row below.

> **The vendored copy is not stock plasp.** Two divergences matter here:
> 1. Its multi-shot `base`/`step(t)`/`check(t)` structure with `#external
>    query(t)` follows plasp's *incremental* encoding, not its fixed-horizon one.
> 2. The numeric-fluent rules (`numVariable/1`, `numPrecondition/4`,
>    `numEffect/3`, `numAssign/3`, `numGoal/3`, `numval/3`, and the `expr(V,C)`
>    comparison form) are **a local extension — not stock plasp at all.** Do not
>    assume upstream plasp docs describe the file we actually have; read it.

## Kinds

| Kind | Meaning | Upgrade risk |
|---|---|---|
| **task-fact (plasp)** | Documented plasp input fact format, emitted by the compiler / hand-authored in a task. The engine reads the raw fact. | Low — plasp's fact schema is its public contract. |
| **plasp output** | Advertised planner output. | Low — `occurs/2` is *the* plasp result; `sequential-horizon.lp` even `#show occurs/2`. |
| **encoding internal** | Derived inside the encoding, **not** advertised API. | **High** — an upstream rewrite can rename or restructure it silently. |
| **task-fact (local numeric)** | Input fact of the **local** numeric extension. | Bounded — not upstream, so a *plasp* bump won't touch it; a change to *our* numeric extension would. |
| **derived (local numeric)** | Derived by the local numeric extension. | Bounded, as above. |

## The engine's read surface

| Predicate | Kind | Engine modules that read it | Notes |
|---|---|---|---|
| `occurs/2` | **plasp output** | `scenario-core`, `reification`, `chain`, `realism` | The plan. `reification` unpacks it into `event1..event4`; `scenario-core` derives `acted`/`beatMoved`; `chain` grounds `supports`/`wroteNumeric`; `realism` derives `repeatedAction`. |
| `holds/3` | **encoding internal** (state) | `scenario-core`, `reification`, `consequence`, `realism` | The state fluent. Effectively the state API but not a fact-format guarantee. `scenario-core` writes the closed-world `false` completion at t=0 and reads it in `beatMoved`; `reification` projects `holds1`/`holds2`; `consequence`/`realism` read closing-state truth for stakes / `own_goal`. |
| `caused/3` | **encoding internal** | `scenario-core`, `chain` | Not advertised API. `scenario-core` reads it in `beatMoved`; `chain` seeds `standingWrite`. |
| `modified/2` | **encoding internal** | `chain` | Not advertised API. Read by `written/2` **after the Requirement A merge** (see below) — this is the one dependency *site* the refactor adds. |
| `numval/3` | derived (local numeric) | *(none in the engine)* | The engine core never reads it; **topics** do (e.g. `toy-launch.lp` derives `capacity` from `numval`). Listed for completeness. |
| `variable/1` | **task-fact (plasp)** | `scenario-core` | The domain's fluent declarations. Read by the closed-world completion. (The `variable((...))` *term constructor* elsewhere is the fluent-naming convention, not a read of this predicate.) |
| `initialState/2` | **task-fact (plasp)** | `scenario-core` | Read by the closed-world completion. |
| `action/1` | **task-fact (plasp)** | `scenario-core` | The at-most-one pacing choice ranges over it. (The `action((...))` term constructor in `reification` is not a read of this predicate.) |
| `precondition/3` | **task-fact (plasp)** | `chain` | `supports` reads a beat's preconditions against standing writes. |
| `postcondition/4` | task-fact (plasp) | *(none)* | Consumed only by the planner. |
| `goal/2` | task-fact (plasp) | *(none)* | Consumed only by the planner (the goal test). |
| `numEffect/3` | **task-fact (local numeric)** | `scenario-core`, `chain` | `beatMoved` (non-vacuity) and `wroteNumeric` (numeric chain edges). |
| `numAssign/3` | **task-fact (local numeric)** | `scenario-core`, `chain` | As above. |
| `numPrecondition/4` | **task-fact (local numeric)** | `chain` | `readsNumeric` — which numeric variables a guard leans on. |
| `numVariable/1` | **task-fact (local numeric)** | `scenario-core`, `chain` | The `not numVariable(V)` guard that keeps boolean and numeric fluents apart. |
| `numGoal/3` | task-fact (local numeric) | *(none)* | Consumed only by the planner. |

## The two internal couplings, and the merge

`caused/3` and `modified/2` are the two **encoding internals** the engine
depends on — neither is advertised plasp API, so both are the rows an upgrade is
most likely to break.

The engine already depended on `caused/3` before this refactor. The Requirement A
merge (`chain.lp`) changed one derivation from

```prolog
written(V,t) :- caused(V,_,t), not numVariable(V).      % re-projects caused/3
```

to

```prolog
written(V,t) :- modified(V,t), not numVariable(V).      % reuses the planner's projection
```

because `sequential-horizon.lp` already computes `modified(Variable,t) :-
caused(Variable,Value,t).` — the exact projection `written` was recomputing.
This does **not** introduce a new *kind* of risk (both are internals), but it
does add one **site** that reads `modified/2` specifically, and after the split
that site lives in `chain.lp` rather than beside the other `caused/3` reads. That
is precisely why this inventory is not optional: the coupling already existed,
but it is now spread across modules, and only a written-down surface makes the
next `aspplanners` bump checkable.

## Upgrade checklist

On an `aspplanners` bump, re-confirm in the new `sequential-horizon.lp`:

1. `occurs/2`, `holds/3`, `caused/3`, `modified/2` still exist with the same
   ar/shape (the `modified(V,t) :- caused(V,_,t)` projection especially).
2. The `base` / `step(t)` / `check(t)` part structure and `#external query(t)`
   gate are unchanged (the driver's multi-shot protocol and the engine's
   query-gating depend on them).
3. The exactly-one choice `1 {occurs(Action,t) : action(Action)} 1.` is still a
   single choice-rule head mentioning `occurs` — the driver strips exactly one
   such rule and **now fails loudly** if it finds zero or more than one
   (`cameo_scenario_generator.py`, `_is_exactly_one_occurs`).
4. The local numeric extension (`num*`, `numval/3`, `expr/2`) is still present —
   it is not upstream, so a plasp bump may drop it; the engine's numeric chain
   and non-vacuity checks need it.
