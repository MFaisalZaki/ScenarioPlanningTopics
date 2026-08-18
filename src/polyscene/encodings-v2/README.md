# The Polyscene Encodings, v2

This directory is the second generation of the scenario engine: the same
clingo (Answer Set Programming) architecture as `encodings/` — generation,
judgment, preference — reworked so that the engine is a **generic scenario
planning engine** rather than a generic core plus a heavy per-topic rulebook.
The organizing idea of v2:

> **The engine owns every rule whose *shape* is domain-independent; the
> domain supplies *tables*, not rules, wherever tables suffice.**

A v1 topic implemented the interface by hand-writing the same projection
rules every domain needs (which fluents are ties, which rungs rank the
stance ladder, which classes settle a quarrel...) and by wiring every
driver, charge and role by hand. In v2 those rules live in the engine and
read the domain's *vocabulary tables*; a new topic is a PDDL domain, a
stack of facts, and only the rules that are irreducibly its own (named
theories, record-gated elections, domain-specific fluents).

Both layers speak the same `interface.lp` contract, so **any v1 topic runs
on v2 unchanged** (see *Compatibility* below). The engine reads its layer
from the `ScenarioEngine.ENCODINGS_DIR` class attribute, so selecting v2
is a one-line subclass, no engine edits:

```python
class V2Engine(ScenarioEngine):
    ENCODINGS_DIR = os.path.join(ScenarioEngine.HERE, 'encodings-v2')
```

## The files

| file | role | vs v1 |
|---|---|---|
| `interface.lp` | the two-way contract | extended: world tables, packs, driver bus, templates |
| `runtime.lp` | the one `#script` block (`@base`, `@q`, `@pddl`, `main`) | verbatim |
| `tuning.lp` | every `#const` | + objective weights & tier levels (v1 hardcoded them) |
| `scenario-core.lp` | pacing core + numeric scale | absorbs v1's `scale.lp` (both restate stripped planner rules) |
| `reification.lp` | `occurs`/`holds` → event vocabulary | + `told/4`, the principals' normal form |
| `world.lp` | **NEW** — table-driven world projection + shared shapes | absorbs v1's `shapes.lp`; hoists the projection layer every topic rewrote |
| `chain.lp` | the causal chain, `episodic` | **closes v1's known seam**: or-group support edges |
| `drivers.lp` | **NEW** — driver bus with provenance + generic driver menu | one `driver/5` write replaces v1's driven+drivenBy+chainEdge triples |
| `realism.lp` | the generic charge families | retold via `told/4`; shape-of-change via normalized `shiftN/4` |
| `patterns.lp` | **NEW** — `afterCharge` sequence template + coherence/dynamics packs | windowed follow-up charges become one fact each |
| `budget.lp` | pools + ordinariness tiebreak | + the `unpooledFamily` canary |
| `roles.lp` | protagonist / antagonist / **supporter** | supporter ticket, loyalty exclusion and bids hoisted from the topic |
| `consequence.lp` | stakes, cast, breadth | weights now consts |
| `abduction.lp` | the premise license | `premise_max`; premises auto-route into `driven`/`drivenBy` |
| `features.lp` | diversity axes | + tonal axes (hoisted), `peak_intensity`, `premise` |

## What v2 fixes (default-on, deliberate behavior changes)

1. **The disjunctive chain seam** (`chain.lp`). v1 documented that a beat
   licensed through a disjunctive precondition (the compiler's
   `orGroup`/`orDisjunct` vocabulary) grounded no support edge — a cut-aid
   licensed by standing hostility never *answered* the beat that opened the
   hostility, so it was wrongly charged as episodic. v2 derives the edge
   from each boolean literal of each **holding** disjunct of a *required*
   (top-level, `orGroup`-declared) group. Numeric disjunct literals and
   nested subgroups stay out: either may sit on a branch that never
   licensed the beat, and a false edge would let a beat evade judgment
   (the narrower numeric-sum seam v1 also had remains open, now
   documented in the header). `-c chain_or=0` restores v1.

2. **Stance-direction normalization** (`world.lp` → `realism.lp`). v1's
   `bad_faith` and `see_saw` guarded on `S < T` against *raw* stance
   direction, so a pair whose stance fluent happened to be stored
   anti-alphabetically silently escaped both charges; and `drift_glut`
   counted a world-shift once or twice depending on whether the domain
   stores stance fluents in one direction or both. v2 publishes
   normalized `shiftN/4` (canonical pair order, both storage directions)
   and the engine's shape-of-change templates read it; `drift_glut`
   tallies normalized shifts and doubles them to meet its ordered-pair
   allowance — **bit-identical to v1 for symmetric-storage domains**
   (the cameo case), storage-blind for the rest. Raw
   `upshift`/`downshift` are still published unchanged for topics.

3. **Symmetric 4-arg reruns** (`realism.lp`). v1's `retold` symmetric rules
   covered arities 2–3 only; the `told/4` normal form covers 2–4.

4. **The budget canary** (`budget.lp`). A charge family outside every
   declared pool was invisibly uncapped in v1. v2 shows `unpooledFamily/1`
   whenever the domain declares pools at all; `-c strict_pools=1` makes it
   a hard error (a one-flag CI gate).

## What v2 hoists (idempotent for a v1 topic)

`world.lp` re-derives, from tables, exactly what the cameo topic derives by
hand — same predicate names, same rule bodies modulo `agent`≡`country` and
`actionIntensity`≡`escalationLevel` — so for a topic that still carries its
own copies the union adds nothing (identical atoms). A migrating topic
simply deletes its copies and keeps the tables:

- `tie` ← `tieRel/1` · `stanceAt` ← `ladderRank/2` · `pressureStanding`,
  `liveMark`/`steppedOver` ← `pressureMark/1` + `settlingClass/1`
- `capacity`, `resourceOf` ← `capacityFluent/1`
- `directed` ← the event2/event3 first-two-arguments default minus
  `dyadExempt/1` (classes with another argument shape stay topic-mapped)
- the settlement ledger: `pairCalm`, `quarrelClosed`, `settledSince`,
  `pressed`
- the derived stakes: `affiliativeStake`/`adversarialStake` ← `tieFluent/1`
  + `motive/3` · mediation: `brokered` ← `brokerSymClass/1`
- the supporting-cast ticket, loyalty exclusion and bids (`roles.lp`,
  reading `supporter`/`helpBeat`/`spineHelp`/`disloyal` — the domain still
  says what helping *means*)
- the tonal diversity axes (`coercive_beats`, `conciliatory_beats`,
  `net_stance_drift`, `opening_sign`, `terminal_sign`) plus new
  `peak_intensity` and `premise`

## What v2 adds (opt-in, inert until declared)

- **The driver bus** (`drivers.lp`): `driver(S,T,Reason,Cites,t)` — one
  write yields `driven/3` (gate silence), `drivenBy/2` (the shown ledger)
  and, when `Cites` is a timestep, `chainEdge/2` (the narrative edge). v1
  topics wrote all three by hand with duplicated rule bodies.
- **The generic driver menu** (`enable(drivers).`): told_pressure,
  own_campaign, under_pressure, bond, reciprocity, mutual_hurt,
  told_losses, strain, common_foe, encircled, second_front, thread,
  brokered_channel — the half of the cameo menu that never named a domain
  fluent, now engine-owned.
- **The sequence template** (`patterns.lp`): `afterCharge(Family, Reason,
  SetA, SetB, same|rev|any, K, W)` + `classIn/2` — "a SetA beat within K
  beats after a SetB beat on the pair pays W" as one row of data. This is
  the shape of v1-cameo's flip_flop, truce_broken, punish_concession and
  lurch rules.
- **The coherence pack** (`enable(coherence).`): unprovoked_yield
  (`yieldClass/1`), groundless_campaign (waivable via `premiseLicensed/3`),
  moot_demand.
- **The dynamics pack** (`enable(dynamics).`): dangling (a serious move the
  target never answers; reduced rate at the horizon's edge), loaded_gun (a
  pressure mark a settlement stepped over, still standing at the close).
- Pack charges land in engine families `coherence`/`dynamics`: map them
  into pools with `inPool` like any family (the canary reminds you).
- **`premise_max`**: lift the at-most-one premise ceiling.
- The objective stack's weights and tiers are `#const`s: an experiment can
  reweigh or even reorder the stack from the command line.

## Compatibility

Running the cameo topic against v2 was verified on the shipped six-power
board (`experiments/horizon-sweep-2026/results/2026-01-01-h5.lp`, engine
sections swapped for v2): identical incumbent cost vector
(`-15 -17 -94 -9 0 27`), same elected roles, same chain depth, same
(absent) premise; the only new atoms are the added read-outs
(`peak_intensity`, `premise`) and the story differences are cost-equal
symmetric variants of the anytime incumbent. The packs stay silent because
cameo declares no `enable/1` and none of the new tables.

## Migrating a topic

1. Point the engine at v2 (the `ENCODINGS_DIR` subclass above).
2. Delete the topic's copies of the hoisted projection/ledger rules and
   keep (or add) the tables: `tieRel`, `ladderRank`, `pressureMark`,
   `settlingClass`, `capacityFluent`, `tieFluent`, `dyadExempt`.
3. Rewrite drivers as `driver/5` rows (one write instead of three rules);
   declare `enable(drivers).` and delete the topical duplicates of the
   generic menu.
4. Turn windowed follow-up families into `afterCharge` rows; declare
   `enable(coherence).` / `enable(dynamics).` and map the two families
   into pools.
5. Run once with `-c strict_pools=1` to prove every firing family is
   pooled.

Conventions (multi-shot parts, the time convention, the shared buses,
quiet degradation via `#defined`) are unchanged from v1 — see
`../encodings/README.md` for the long-form tour; `interface.lp` here is
the authoritative contract.
