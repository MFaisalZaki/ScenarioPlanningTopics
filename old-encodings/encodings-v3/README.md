# encodings-v3 — portfolio scenario generation

A scenario-planning pipeline in the classic intuitive-logics tradition:
trajectories of the grounded cameo model are abstracted to **descriptors**
(Wack's predetermined elements, Schwartz's critical-uncertainty axes,
Dator's four futures as economy arcs), and a second solver selects a
portfolio of trajectories that spans the declared axis poles. The output
is a set of model artifacts, not forecasts.

Run it with the driver at `src/main_v3.py`:

    python src/main_v3.py --gdelt RUS UKR USA CHN IRN ISR --as-of 2026-07-18

## Files

| file | stage | role |
|---|---|---|
| `adapter.lp` | 1 | projections (`occN`, `h1/h2`, `econ`, `beatname`) over the compiled task program; closed-world completion of the initial state |
| `choice.lp` | 1 | pacing: at-most-one action per beat, absorbing stop, nonempty story (replaces the base encoding's exactly-one rule, which the driver filters out) |
| `descriptors.lp` | 1 | trajectory → descriptor abstraction (`desc/2`); enforces `predet/2` at generation time |
| `axes.lp` | 1 + 2 | USER CONFIGURATION: axis poles, portfolio size, predetermined elements |
| `portfolio.lp` | 2 only | set selection over pooled trajectories: cover every pole, maximize coverage under `relax` |

`axes.lp` loads into **both** stages (predetermined elements must gate
generation; poles drive selection). `portfolio.lp` must never load into
stage 1 — its cardinality constraint on `select/1` would make the
trajectory program unsatisfiable.

## Contract with the task program

The driver compiles the task with ASPPlanner (`seq` encoding), exactly as
the v1 pipeline does, which supplies:

- base: `variable/1`, `numVariable/1`, `initialState/2`, `has/2`
- step(t): `occurs/2`, `holds/3`, `numval/3`
- check(t): `#external query(t)`

No `.lp` file here embeds Python. The one @-function, `@canon` in
adapter.lp (strips compiled `_N` variant suffixes), is supplied by the
driver's grounding context.

## Current state

The pipeline is deliberately reduced to **one plausible-scenario path**:
the pool defaults to 1 and the earlier diversity machinery (pairwise
descriptor distance in selection, event-space blocking in generation) has
been removed. Larger pools repeat the same model until a diversity
mechanism returns — the natural re-entry point is blocking repeated
descriptor tuples in stage 1. Plausibility gating (the encodings-v2
criteria/budget layer) is not yet wired in; stage 1 currently admits
anything the domain allows.
