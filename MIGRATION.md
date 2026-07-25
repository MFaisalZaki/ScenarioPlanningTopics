# Migration table — v4 encodings → engine / interface / domain

> **Historical record — this is the *plan* for the v4 → v5 split, not the
> current layout.** The paths it names (`src/encodings/scenario-engine.lp`,
> …) no longer exist: `scenario-engine.lp` was itself later split into the
> eleven concern modules that make up today's engine. For what actually
> landed, read [`src/encodings-v7/MIGRATION.md`](src/encodings-v7/MIGRATION.md)
> (the report of this same step) and
> [`src/encodings-v7/REFACTOR-CHANGELOG.md`](src/encodings-v7/REFACTOR-CHANGELOG.md)
> (the monolith → modules split). The live layout is the table in
> [`README.md`](README.md).

Target layout (dependencies flow downward):

1. `seq.lp` — `aspplanners/plasp/encodings/sequential-horizon.lp`, untouched
   (the driver already strips its exactly-one rule; nothing else changes).
2. `src/encodings/scenario-engine.lp` — generic scenario machinery.
3. `src/encodings/interface.lp` — the abstract predicates the engine reads.
4. `src/encodings/geopolitics.lp` — the geopolitics fill + topical families.

Litmus applied to every rule: *does the body reference only structural
predicates (reification schema `event1..4/holds1/holds2/occurs/caused/...`,
causal chain, pacing, objective stack, abduction mechanism, interface
predicates) — or a content fluent/class ("hostile", "economy", "ceasefire",
`thawClass`, CAMEO roots)?* Structural → engine. Content → the structure
becomes an engine template over interface predicates; the content becomes a
domain fill.

Family renaming (behavior-preserving: budgets are pooled so every charge
still counts against the same cap — see "Budget pooling" below):

| old atom | new atom |
|---|---|
| `implausibility(coher, bolt(..), ..)` | `implausibility(contact, bolt(..), ..)` |
| `implausibility(coher, loose_thread(..), ..)` | `implausibility(continuity, loose_thread(..), ..)` |
| `implausibility(dynam, ladder_jump/bad_faith/see_saw/drift_glut, ..)` | `implausibility(pacing, same reason, ..)` |
| `implausibility(dynam, stutter/retold, ..)` | `implausibility(repetition, same reason, ..)` |
| `implausibility(rational, kick_when_down/own_goal, ..)` | `implausibility(selfinterest, same reason, ..)` |
| `implausibility(freq, base_rate/unlisted, ..)` | `implausibility(novelty, same reason, ..)` |
| `implausibility(motive, thaw_from_nowhere(N,S,T), ..)` | `implausibility(motivation, thaw_from_nowhere(N,S,T), ..)` |
| `implausibility(motive, talks_from_nowhere(S,T), ..)` | `implausibility(motivation, thaw_from_nowhere("consult",S,T), ..)` |
| `implausibility(motive, statesmanship_from_nowhere(..), ..)` | `implausibility(motivation, statesmanship_from_nowhere(..), ..)` (still domain-derived) |
| `dyad(N,S,T,t)` | `directed(N,S,T,t)` (interface name; derivation stays domain) |
| `country(C)` (as engine guard) | `agent(C)` (geopolitics: `agent(C) :- country(C)`) |
| `economy(C,X,t)` (as engine read) | `capacity(C,X,t)` (geopolitics alias; `economy` stays domain-internal) |
| `hadRelationEitherWay(S,T,t)` | `tie(S,T,t-1)` (interface; state-indexed, so `t` shifts by one) |
| `ladderLevelAt(S,T,L,t)` | domain fills `stanceAt(S,T,R,t)` with numeric rank directly |
| `antagonistClash(A,TT)` | `roleClash(A,TT)` (engine); `boughtOff` → domain hook `dismissedClash/2` |

All other predicate names, reason terms, weights, priorities, and budgets are
unchanged. The renderer (`scenario.py`) consumes `implausibility/4`
generically and keys phrases only on `drivenBy/2` reasons, which are all
unchanged — no Python edits required.

## Budget pooling

The per-family `#sum > b_F` constraints become one engine template:

```
:- query(t), poolCap(P,B,t), #sum{ W,F,R,TT : implausibility(F,R,TT,W), inPool(F,P) } > B.
```

geopolitics.lp declares the pools so each charge counts against exactly the
cap it did before (reason terms are family-unique, and `F` is in the sum
tuple, so pooling cannot merge tuples that were distinct before):

| pool | families pooled | cap |
|---|---|---|
| `p_coher` | `coher` (domain) + `contact` + `continuity` (engine) | `b_coher` |
| `p_dynam` | `dynam` (domain) + `pacing` + `repetition` (engine) | `b_dynam` |
| `p_rational` | `rational` (domain) + `selfinterest` (engine) | `b_rational` |
| `p_freq` | `novelty` (engine) | `b_freq + 2*t` |
| `p_motive` | `motivation` (engine gate + domain statesmanship) | `b_motive` |
| `p_doctrine` | `doctrine` (domain) | `b_doctrine` |

No budget is weakened: same charges, same weights, same caps, same `query(t)`
gating; only the family tag inside the atom changes where noted.

## generate.lp

| rule / block | → | rationale (deciding predicates) |
|---|---|---|
| `#const min_len` | engine | pacing knob; stays a `#const` |
| closed-world completion of init (`holds(V,value(V,false),0) :- ...`) | engine | reads `variable/initialState/numVariable` — planning schema only |
| `country(C) :- has(C, type("country"))` | domain | `type("country")` is content; also fills `agent/1` |
| `holds1/holds2` projections (base + step) | engine | reification schema of plasp boolean fluents; no fluent names |
| `economy(C,X,t)` projections | domain | fluent name `"economy"`; fills `capacity/3` |
| `dyadExempt(...)` facts | domain | class names (`mediate`, `divert`) |
| `readsNumeric/2` | engine | `numPrecondition` only — planning schema |
| `#defined motive/3` + stake docs | interface | `motive/3` is the interface predicate itself |
| `tieFluent`, `affiliativeStake`, `adversarialStake` | domain | fluent names + the `(F,S,T)` variable-naming convention of this compiled domain |
| `#defined escalationLevel/2` | domain | driver-fact name; fills `actionIntensity/2` |
| `#show occurs/2`, `#show implausibility/4` | engine | reporting of structural atoms |
| `event1..event4`, `eventName`, `involved` | engine | occurs/2 unpacking — pure reification |
| `dyad/4` rules (incl. `join_war` special case) | domain | `country`, `dyadExempt`, class name `join_war`; supplies interface `directed/4` |
| `interacted`, `recentlyInteracted` | engine | `involved` + `agent/1`; window length becomes `#const contact_window` |
| causal chain: `written`, `standingWrite`, `supports`, `wroteNumeric`, `grounded` | engine | `caused/precondition/readsNumeric/numEffect/numAssign` only — confirmed planning-level |
| `{occurs} 1`, `acted`, `stopped` | engine | generation core |
| `beatMoved` + no-vacuous-step constraint | engine | `caused/holds/numEffect/numAssign` only |
| silence-is-absorbing constraint | engine | `acted/stopped` |
| `actor/2` (first-argument convention) | engine | reification convention |
| `moodSettled` + its `#show` | domain | fluent `"discontent"`, classes `deescalate_relief`/`lift_sanctions` |
| `:- query(t), not acted(min_len)` | engine | pacing |
| no-beats-past-active-horizon constraint | engine | `occurs/query` |
| `#maximize` motives @2 | engine | reads interface `motive/3` + `holds` |
| `relationShifted` + breadth `#maximize` @1 | engine | quantifies over *all* dyadic fluents via `holds2` — schema, not names |
| `inPlot`, `castMember`, cast bid `8@2` | engine | `grounded/supports/directed` |
| ordinariness `#minimize` @-1 | engine | reads `implausibility/4` |
| `#script (python)` (`@base/@q/@pddl`, `main`) | engine | toolchain plumbing (name-respelling of compiled tasks, standalone runner) — must live in exactly one loaded file |

## coher.lp

| rule / block | → | rationale |
|---|---|---|
| `hadRelation*` fluent list | domain | 12 named fluents; fills `tie/3` |
| `bolt` charge | engine (`contact`) | template: `directed` + `actionSign(pos)` + `actionIntensity>=1` + `not tie` + `not recentlyInteracted` |
| `concessionClass`, `pressed/3`, `capitulation` charge | domain | class names, `liveMark`, `hostile/in_conflict` at t=0 |
| `campaign/3` shape | engine (exported) | two `directed` beats of intensity>=2 on a pair — structural |
| `groundless_campaign` charge | domain | reads `adversarialStake`, `pressed`, `premiseCampaign` — content gates |
| `firstBeat`, `loose_thread` charge | engine (`continuity`) | dramaturgy: `acted/grounded` only — most generic family |
| `b_coher` budget constraint | engine template + domain `poolCap` | mechanism generic, cap value domain |

## dynam.lp

| rule / block | → | rationale |
|---|---|---|
| `ladderRank` facts | domain | fluent names; fills `stanceAt/4` (rank already resolved) |
| `ladderLevelAt`, `upshift`, `downshift` | engine (from `stanceAt`) | ordinal comparison over interface ranks |
| `prelude`, `ladder_jump` charge | engine (`pacing`) | template: top-intensity `directed` with no prior intensity>=2 beat and no `pressureStanding`; geopolitics folds `liveMark` **and** the `in_conflict` exemption into `pressureStanding/3` (¬a ∧ ¬b ≡ ¬(a∪b)) |
| `deescalationBeat` list | domain | class names (thaw list + ceasefire/demobilize/surrender/concede/yield) |
| `flip_flop` charges (all four) | domain | read `deescalationBeat`/`brokeredPair` — class-list content; kept conservatively (flagged seam) |
| `brokeredPair` | domain | mediation class names |
| `loudBeat`, `bad_faith` charge | engine (`pacing`) | `stanceAt` + `directed`/intensity only |
| `ceasefireBetween`, `truce_broken` charge | domain | class `"ceasefire"` |
| `repeatedAction`, `stutter` charge | engine (`repetition`) | `occurs` + fill `sustainedClass/1` |
| `sustained(...)` facts | domain | class names; fills `sustainedClass/1` (same set serves stutter's exemptions, as before) |
| `retold` charges (per-arity + symmetric + broker-symmetric) | engine (`repetition`) | `event1..4` + fills `sustainedClass/symmetricClass/brokerSymClass` |
| `symClass`/`symBroker` facts | domain | class names; fill `symmetricClass/1`, `brokerSymClass/1` |
| `conflictStarted`, `blitz_peace` charge | domain | fluent `in_conflict`, class `ceasefire` |
| `answered`, `dangling` charges | domain | read `deescalationBeat`/`ceasefire` — kept conservatively (flagged seam) |
| `loaded_gun` charge | domain | `pairCalm` + fluent `mobilized` |
| `driftRate` read, `pairCount`, shift counts, `drift_glut` charge | engine (`pacing`) | `stanceAt` + `agent` + interface data fact `driftRate/2` |
| `shiftAt/shiftBetween/reversal`, `see_saw` charge | engine (`pacing`) | pure shift-sequence shape over `stanceAt` |
| `b_dynam` constraint | engine template + domain `poolCap` | as above |

## rational.lp (the flagged seam family)

| rule / block | → | rationale |
|---|---|---|
| `kick_when_down` | engine (`selfinterest`) | reads only `directed` + `actionIntensity` + `capacity` — the one actor-consistency rule that is already interface-pure (and the engine's justification for `capacity/3`) |
| `punish_concession` | domain | class `concede_demand` |
| `capitulated`, `lurch` | domain | classes `concede_demand`/`surrender` |
| `wartime_recovery` | domain | class `recover`, fluent `in_conflict` |
| `upstream_aid` | domain | aid/ally class list + economy gradient — the seam the brief predicted; see SEAMS.md |
| `warSupport`, `crossAligned`, `cross_purposes` | domain | class list + `momentum` + tie fluents |
| `coerce_stake` | domain | `affiliativeStake` + `pressed` |
| `reliefBeat`, `leverage_for_nothing` | domain | relief classes + solo-fluent motive shape |
| `stakeLost`, `own_goal` | engine (`selfinterest`) | `motive` + `holds` + `actor` — interface-pure |
| `b_rational` constraint | engine template + domain `poolCap` | as above |

## freq.lp

| rule / block | → | rationale |
|---|---|---|
| `rarityCost` from `observable/rootRate/severity` | domain | CAMEO root joins — record-schema content; fills `rarity/2` |
| `base_rate`/`unlisted` charges, `rarityListed` | engine (`novelty`) | template over `eventName` + fill `rarity/2`; unlisted default a `#const` |
| `b_freq + 2*t` constraint | engine template + domain `poolCap(p_freq, b_freq+2*t, t)` | mechanism generic; scaling law domain |

## doctrine.lp — stays domain wholesale

All four charges (`unripe_peace`, `audience_cost`, `abandonment`, `gunboat`)
map one-to-one onto named IR theories and read named classes/fluents
(`ceasefire`, `threaten/demand/press_demands`, `renounce_alliance/defect_to`,
`major_power/revisionist/sanctions`). Forcing a domain-independent analog here
would be false generality (per the brief). Only the budget mechanism moves.

## motive.lp

| rule / block | → | rationale |
|---|---|---|
| `thawClass/talkClass/settlingClass` facts | domain | class names; fill `actionSign(_,neg)` + `gateWeight/2` |
| `pressureMark`, `liveMark`, `steppedOver`, `pairCalm`, `quarrelClosed` | domain | fluent names `mobilized/sanctions` + settling class list (settlement expiry is content-laden) |
| `observedCoop/observedTotal/momentum` | domain | CAMEO cooperation roots |
| `thawBeat`, `brokerBeat` | domain | class lists (mediation classes) |
| entire `thawDriver` menu (told_pressure … thread), `foe`, `friendlyTie`, `unquiet` | domain | the concrete driver menu is a fill by design; every rule reads named fluents/classes |
| `chainEdge` emissions beside drivers | domain | ride the domain drivers; `chainEdge/2` itself is an interface hook |
| `driven/drivenBy` emissions | domain | feed engine hooks `driven/3` (gate) and the shown ledger |
| `motiveDriven/motivePriced` | engine | mechanism: "a beat this family did not price"; reads `implausibility(motivation,..)` + `acted` |
| `brokerDriver` menu + `statesmanship_from_nowhere` charge | domain | broker-stake/tie/crisis menu is content; charge emitted under family `motivation` so the pool and `motivePriced` see it exactly as before |
| escalation/concession/patronage `drivenBy` registers | domain | class lists + fluents (renderer speech, never gated) |
| `thaw_from_nowhere` / `talks_from_nowhere` charges | engine (`motivation`) | template: `directed` + `actionSign(neg)` + fill `gateWeight/2` + `not driven(S,T,t)` |
| `b_motive` constraint | engine template + domain `poolCap` | as above |

## assume.lp

| rule / block | → | rationale |
|---|---|---|
| `candidatePremise` menu | domain | premise menu is content by design |
| `0 { posit } 1` choice | engine | at-most-one-posit mechanism |
| `premiseCampaign` teeth | domain | reads `posit` menu entries; feeds coher's charge |
| `#minimize 1@0 posit` (necessity/parsimony) | engine | objective-stack mechanism |
| `#show assumption` | engine | mechanism reporting |
| `premiseDriver` rules + `driven`/`drivenBy` emissions + rebuttal constraints | domain | menu entries, `thawBeat/escBeat` content projections; rebuttal-as-constraint stays the domain's statement about its own premises |
| `carried/2` bookkeeping + coverage floor (>= 2) | engine | mechanism; floor becomes `#const premise_floor` |

## protagonist.lp / antagonist.lp / supporter.lp

| rule / block | → | rationale |
|---|---|---|
| `protagonist :- focalCountry`, record-gated election (`newsWeight/topNewsWeight/focalNominee/electedFocal`), role sanity constraints, `#show focalCountry` | domain | `observed/4` record + `country`; supplies interface hook `protagonist/1` |
| `chainEdge(TT,t) :- supports(TT,t)` | engine | causal chain |
| `depth/2` recursion | engine | chain shape |
| `protagBeat`, `protagDepth`, depth `#maximize 1@4` | engine | `involved` + hook `protagonist/1` |
| `protagonistMoved`, breadth `#maximize 1@1`, `deepestChain` + shows | engine | `relationShifted` + `agent` + hook |
| antagonist election (`contested`, nominees), sanity constraints, `#show antagonistCountry` | domain | `observed/4`, `country` |
| `spineBeat`, `spineBeatFrom`, `answeredSpine` + `#maximize 1@3`, `engagedAntagonist` + `#maximize 4@3`, shows | engine | `directed` + role hooks only |
| `antagonistClash` → `roleClash`, `hasClash`, per-antagonist ticket constraint | engine | `directed`+intensity+roles; the concede-within-2 escape becomes domain hook `dismissedClash/2` (class `concede_demand` is content) |
| `boughtOff` | domain | class `concede_demand`; fills `dismissedClash/2` |
| supporter: everything (`supporter`, election via `momentum`, `helpBeat`, `spineHelp`, `supportiveDyad`, `disloyal`, tickets, `#maximize 2@3`) | domain | help/loyalty read patronage class lists (`arm_ally`, `provide_aid`, `form_alliance`), `patronBeat/brokerBeat` — the aid/alliance-class seam the brief predicted; kept whole rather than half-templated (see SEAMS.md) |
