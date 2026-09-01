# The Engine, From the Ground Up

This tutorial teaches the version 4 encodings completely: what the logic programs are, how a scenario is actually derived, why the solver returns the story it returns, and how to extend the engine yourself. It is a companion to the [README](README.md), which is the per-file reference; here we take one toy world and push it through every layer, atom by atom. Every solver output quoted below is real, produced by the commands shown, and every extension recipe at the end was run and verified before it was written down. All commands are run from this directory (`src/polyscene/encodings-v4`).

The running example is the toy world of the README: two farms, `ada` and `bo`, sharing a stream, and a village council, `cy`. If you have not read the README's toy world section, read it first; this tutorial assumes you know the cast, the vocabulary block, and the analyst's question, and goes deeper than the README on everything else.

## 1. The substrate: what clingo is actually given

An answer set program is facts, rules, choices, and constraints. A fact (`agent(ada).`) is unconditionally true. A rule (`head :- body.`) makes the head true whenever the body is; `not X` in a body is default negation (i.e., it holds when `X` cannot be derived, which is why the closed world must make falsity explicit). A choice rule (`{occurs(A,t) : action(A)} 1.`) lets the solver freely pick at most one of the alternatives, and these choices are the only freedom in the whole programme: everything else is deterministic consequence. A constraint (`:- body.`) forbids any answer in which the body holds. A `#minimize` statement ranks the surviving answers. That is the entire language kit the engine uses; there is no hidden machinery.

The engine is written for clingo's multi-shot layout, so every file is divided into up to three parts. `#program base` is grounded once and holds everything time-independent: the vocabulary, the derived stakes, state 0. `#program step(t)` is grounded once per time step with `t` substituted, and holds everything that happens *at* a step: the beat choice, the effects, the charges. `#program check(t)` is grounded for the queried horizon and holds everything judged *at the end*: the instruments, the budget, the focal web. The atom `query(t)` is an external that the driver switches on for the horizon actually asked, which is what lets one grounding serve while the horizon is extended; every check rule guards on it.

Below the engine sits the compiled planning task. In production it is a PDDL domain and problem ground by the planner; in the toy it is `examples/toy.lp`, which plays the same role with a dozen hand-compiled actions, so you can read the whole contract in one file. The contract is small. The task declares its objects:

```prolog
variable(variable(("penalty", ada, bo))).          % a boolean state variable
variable(variable(("water", bo))).              % a numeric one ...
numVariable(variable(("water", bo))).           % ... flagged as such
action(action(("divert", ada, bo))).            % a ground action
```

its physics, one row per precondition and effect:

```prolog
precondition(action(("divert",X,Y)), variable(("penalty",X,Y)),
             value(variable(("penalty",X,Y)),true))   :- action(action(("divert",X,Y))).
postcondition(action(("divert",X,Y)), effect(unconditional), variable(("feud",X,Y)),
             value(variable(("feud",X,Y)),true))   :- action(action(("divert",X,Y))).
numEffect(action(("divert",X,Y)), variable(("water",Y)), -2) :- action(action(("divert",X,Y))).
```

and its dynamics, four rules that any planner-side stub must provide: effects fire (`caused(V,Val,t) :- occurs(A,t), postcondition(A,effect(unconditional),V,Val).`), preconditions bind (`:- occurs(A,t), precondition(A,V,Val), not holds(V,Val,t-1).`), and inertia carries the untouched (`holds(V,Val,t) :- caused(V,Val,t).` together with `holds(V,Val,t) :- holds(V,Val,t-1), not modified(V,t).`). Note the shape this gives the whole system: `occurs/2` is the only choice, `caused/3` is the only way the world changes, and `holds/3` is the only memory. Everything the engine does is derived reading from these three, and everything it forbids is a constraint over them.

## 2. The map: how the rules relate

The engine is best understood as a small number of shared buses (i.e., predicates that several files write and several files read), with each file a station on one or two of them. The overview, in dependency order top to bottom:

```
  compiled task                 analyst                    topic
  action/1 variable/1           endState trend inevitable  actionIntensity rarity
  precondition/3 ...            focal commit redLine       ladderRank pools drift ...
        │                            │                          │
        ▼                            │                          │
 ┌─ scenario-core.lp ─┐              │                          │
 │ {occurs} beatMoved │◄─────────────┼──────────────────────────┤
 └──────┬─────────────┘              │                          │
        │  occurs/2                  │                          │
        ▼                            │                          │
 ┌─ reification.lp ──────────────┐   │                          │
 │ event1..4 told/4 actor/2      │   │                          │
 └──────┬────────────────────────┘   │                          │
        │                            │                          │
        ▼        caused/3 bus        │                          │
 state: holds/3 ◄── environment.lp (drift, calendar, worldMoved)│
        │                            │                          │
        ▼                            │                          │
 ┌─ world.lp ────────────────────────────────────────────┐      │
 │ tie stanceAt capacity directed coerciveBeat warmBeat  │◄─────┤
 │ pressureStanding  (the shapes every judge reads)      │      │
 └──┬──────────┬──────────┬──────────┬────────────┬──────┘      │
    ▼          ▼          ▼          ▼            ▼             │
 chain.lp  plausibility  drivers.lp  perception  strategy.lp    │
 supports  implausibility driver/5   misperception crossed      │
 chainEdge ──────┐        driven ────► (silences the gate)      │
    │            │        chainEdge   believedHolds2 ► drivers  │
    ▼            ▼            │            │                    │
 consistency  budget.lp ◄─────┴────────────┘ (their charges)    │
 relevance    pool caps, MINIMIZE ◄─────────────────────────────┘
```

The same map as a rule-flow graph, one node per file with its exported heads, arrows meaning "reads the other's heads":

```mermaid
graph TD
  TASK["compiled task<br/>action, variable, precondition,<br/>postcondition, numEffect, initialState"]
  CORE["scenario-core.lp<br/>choice: occurs/2<br/>acted, stopped, beatMoved, caused"]
  ENV["environment.lp<br/>caused (drift, calendar)<br/>worldMoved/2, happened/2"]
  STATE["the trajectory<br/>holds/3, numval/3<br/>(effects + inertia)"]
  REIF["reification.lp<br/>event1..4, told/4,<br/>eventName/2, actor/2, holds2/4"]
  WORLD["world.lp<br/>tie, stanceAt, capacity, directed,<br/>coerciveBeat, warmBeat, pressureStanding"]
  CHAIN["chain.lp<br/>supports/2, grounded/1, chainEdge/2"]
  PLAUS["plausibility.lp<br/>implausibility/4, motiveDriven/1"]
  DRIV["drivers.lp<br/>driver/5, driven/3, drivenBy/2"]
  PERC["perception.lp<br/>misperception/4, believedHolds2/5,<br/>surprised/2, covertNow/1"]
  STRAT["strategy.lp<br/>crossed/2, respondedTo/2"]
  CONS["consistency.lp<br/>matrix, connectedness"]
  REL["relevance.lp<br/>focalWrite, focal web"]
  FORCES["driving-forces.lp<br/>trendMet, endState checks"]
  BUDGET["budget.lp<br/>pool caps, MINIMIZE"]

  TASK --> CORE
  CORE --> STATE
  ENV --> STATE
  TASK --> ENV
  STATE --> REIF
  REIF --> WORLD
  STATE --> WORLD
  REIF --> STRAT
  STATE --> FORCES
  WORLD --> PLAUS
  WORLD --> DRIV
  WORLD --> PERC
  STATE --> CHAIN
  TASK --> CHAIN
  PERC --> DRIV
  PERC --> PLAUS
  DRIV --> PLAUS
  DRIV --> CHAIN
  CHAIN --> CONS
  CHAIN --> REL
  PLAUS --> BUDGET
  CONS --> BUDGET
  ENV --> REL
```

Three buses matter more than the rest, because they are the extension points. The `caused/3` bus is how anything changes the world: the beat writes it, the environment writes it, and because both write the same bus, inertia, saturation, and chain provenance work for both without special cases. The `implausibility/4` bus is how anything is judged: six engine families write it, so can any file you add, and `budget.lp` is its only consumer. The `chainEdge/2` and `driver/5` buses are how causation and motivation are asserted: the chain writes mechanical edges, the drivers write motivational ones, a topic can write its own, and relevance and the conciliation gate read the merged result without knowing who wrote what.

## 3. The base run, traced atom by atom

The file `examples/trace.lp` is nothing but `#show` directives for the intermediate predicates, so the solver prints its own working. Run:

```
$ clingo examples/toy.lp examples/toy-question.lp examples/trace.lp ./*.lp
```

The optimum is the telling we already know (fine, divert, mediate, spend 11), but the answer now carries the whole derivation. We walk it week by week; every atom below is copied from the run.

**State 0.** The task said `trade(ada,bo)` holds and the waters are 5 and 6; the closed-world rule in `scenario-core.lp` makes every other boolean explicitly false. The engine derives its first shapes before anything happens: `tie(ada,bo,0)` and `tie(bo,ada,0)` (from `tieRel("trade")`, read in both directions), and the consistency matrix materialises its watched pair, `at(variable(("trade",ada,bo)),true,0)` and `at(variable(("feud",ada,bo)),false,0)`, which already passes the `incompatible` check at state 0.

**Week 1: `occurs(action(("fine",ada,bo)),1)`.** Reification unpacks the choice: `event2("fine",ada,bo,1)`, `told("fine",ada,bo,1)`, `actor(ada,1)`. The physics write `penalty(ada,bo)` true on the `caused` bus, and `beatMoved(1)` holds because the write is a fresh flip. The world layer reads the vocabulary against the new state: intensity 2 meets `serious_intensity`, so `coerciveBeat(ada,bo,1)`; the mark is a `pressureMark`, so `pressureStanding(ada,bo,1)`. One charge fires: `implausibility(novelty,base_rate("fine"),1,2)`. Nothing else does; in particular no `bolt`, because `tie(ada,bo,0)` held at the previous state, and the contact rule requires its absence.

**Week 2: `occurs(action(("divert",ada,bo)),2)`.** The precondition read is the important event. `divert` reads `penalty(ada,bo)` true; `chain.lp` has been recording `standingWrite(penalty(ada,bo), true, 1, t)` since week 1, so the read produces `supports(1,2)`, hence `grounded(2)` and `chainEdge(1,2)`. The effects land three writes on the bus: `feud(ada,bo)` true (so `stanceAt(ada,bo,2,2)`, the top rung), `trade(ada,bo)` false (the matrix's `at` pair flips together, and the state stays consistent), and `numval(variable(("water",bo)),4,2)` through the numeric `caused` rule. Two charges price the beat: `base_rate("divert")` at 6, and `implausibility(selfinterest, own_goal(ada, variable(("trade",ada,bo))), 2, 1)`, whose derivation is worth a tree because it crosses three files:

```
implausibility(selfinterest, own_goal(ada, trade(ada,bo)), 2, 1)      [plausibility.lp]
├── stakeLost(ada, trade(ada,bo), 2)
│   ├── motive(ada, trade(ada,bo), 4)          the topic: ada values the trade
│   ├── holds(trade(ada,bo), true, 1)          it stood last week
│   ├── not holds(trade(ada,bo), true, 2)      the diversion ended it
│   └── not worldMoved(trade(ada,bo), 2)       and no drift did it        [environment.lp]
├── actor(ada, 2)                              ada itself was on stage    [reification.lp]
└── weight (|4| + 5 - 1) / 5 = 1               stake units of 5           [tuning.lp]
```

No pacing charge fires, because `prelude` is satisfied by week 1's coercion; this is the rule (`ladder_jump`) that would have priced an unheralded top-rung move at 5.

**Week 3: `occurs(action(("mediate",cy,ada,bo)),3)`, and the calendar.** The mediation reads the standing feud, so `supports(2,3)`, `grounded(3)`. Its `told` form is the principals' normal form in action: `told("mediate",cy,ada,3)`, keyed on the first two arguments, which is what the repetition family would use had the council mediated twice. Being a `brokerSymClass`, the beat is exempt from `directed/4`, so it is neither coercive nor warm and draws only `base_rate("mediate")` at 2. Independently, `happened(dry_spell,3)` fires from the schedule, writing `worldMoved(water(ada),3)` and `worldMoved(water(bo),3)` and dropping the waters to 4 and 3. The telling stops here; `stopped(4)` and the absorbing-silence constraint keep it stopped.

**Weeks 4 and 5: the world alone.** The feud stood at week 3, so the `driftWhile` rows are due at week 4 (`4 mod 2 = 0`): `worldMoved` fires again and the waters close at `numval(water(ada),3,5)` and `numval(water(bo),2,5)`. No drift is due at week 5. Nothing in these weeks is a beat, so nothing is charged, grounded, or judged for motive.

**The check.** At `query(5)` the instruments read the finished trajectory. `trendMet(water(bo),down)` holds (2 against 6); the `endState` constraint reads `holds(feud(ada,bo),true,5)`; `inevitable("divert")` finds `eventName("divert",2)`. Relevance builds the focal web over `chainEdge`: `focalAncestor(2)` and `focalAncestor(1)` walking backwards, `focalAftermath(2)` and `focalAftermath(3)` walking forwards; every acted week is in the web. The budget sums the bill, 10 in `surprise` and 1 in `conduct`, under caps 12 and 6. The `#minimize` then defends 11 against every rival, and the README's behind-the-solver section shows that defence (each rival third act dies to the gate, the budget, or connectedness).

Two details of the trace repay attention. First, `motiveDriven(1)`, `motiveDriven(2)`, `motiveDriven(3)`: every beat is motive-clean, which the thaw gate derives as "no motivation charge fired here", and which the reciprocity and thread drivers will read later. Second, `believedPressure(A,ada,bo,1..5)` for all three agents: the believed world is computed for everyone at every step even though nobody diverges, because by default belief simply equals truth, and the sparse ledger (`misperception/4`) is empty. Beliefs cost nothing until someone is wrong.

## 4. The driver effect, end to end

This section answers, in full, how a driver changes the generated scenario. The short version: a driver is a derived *reason*, and its only powers are to silence one charge, to sign the ledger, and to add a causal edge; but silencing a charge changes costs, and costs decide the story.

Recall the situation without drivers. The third act `settle(bo,ada)` is a conciliatory beat (`warmBeat`), and the motivation family prices unexplained conciliation:

```prolog
implausibility(motivation, thaw_from_nowhere(C,S,T), t, W) :-
    directed(C,S,T,t), actionSign(C,neg), gateWeight(C,W),
    not driven(S,T,t).
```

With no driver in the programme, `driven(bo,ada,3)` is underivable, the charge fires at `gateWeight("settle",6)`, the `conduct` pool reaches 7 of 6, and the settle telling is not admissible at any position. The solver's optimum is the mediation telling at 11. Now run the same question with the driver menu switched on:

```
$ clingo examples/toy.lp examples/toy-question.lp examples/toy-drivers.lp \
        examples/trace.lp ./*.lp
```

The optimum drops to 10 and the story changes: `occurs(action(("settle",bo,ada)),3)` replaces the mediation. The trace shows exactly the derivation that did it, and it is worth reading as a proof tree, one file per indent level:

```
driven(bo, ada, 3)                                        [drivers.lp: the gate reads this]
└── driver(bo, ada, under_pressure(ada,bo), none, 3)      [drivers.lp: the menu]
    ├── enable(drivers)                                    [toy-drivers.lp: the switch]
    ├── warmBeat(bo, ada, 3)                               [world.lp]
    │   ├── directed("settle", bo, ada, 3)                 [world.lp]
    │   │   └── event2("settle", bo, ada, 3)               [reification.lp]
    │   │       └── occurs(action(("settle",bo,ada)), 3)   [the solver's one choice]
    │   └── actionSign("settle", neg)                      [topic vocabulary]
    ├── believedPressure(bo, ada, bo, 2)                   [drivers.lp, belief-aware since v4]
    │   └── believedLiveMark(bo, "penalty", ada, bo, 2)
    │       ├── believedHolds2(bo, "penalty", ada, bo, 2)     [perception.lp]
    │       │   ├── holds2("penalty", ada, bo, 2)             penalty written week 1, inertia
    │       │   └── not misperception(bo, penalty(ada,bo), false, 2)   ledger empty: public beat
    │       ├── pressureMark("penalty")                       [topic vocabulary]
    │       └── not steppedOver("penalty", ada, bo, 2)        [world.lp: no settlement yet]
    └── pressureStanding(ada, bo, 2)                       [world.lp: the pressure is real]
```

With `driven(bo,ada,3)` derivable, the `not driven(S,T,t)` literal in the gate rule fails, the charge cannot fire, and the settle costs only its rarity of 1 against the mediation's 2. That single silenced charge is the entire difference between the two stories; there is no other coupling. The run's ledger confirms the reason, and shows that the menu found four others in the same state:

```
drivenBy(3, under_pressure(ada,bo))     ada's penalty mark stands on bo, and bo can see it
drivenBy(3, told_pressure(ada,bo))      bo answers ada's told coercion (cites weeks 1 and 2)
drivenBy(3, bond(ada,bo))               ada values the trade; a settle serves the bond
drivenBy(3, told_losses(bo))            bo's water fell from its opening 6
drivenBy(3, thread(bo,ada))             the pair already has a clean interaction to continue
```

One of these does a second job. `driver(bo, ada, told_pressure(ada,bo), 1, 3)` cites week 1 (its fourth argument), and the driver rules put every citing reason on the chain bus: `chainEdge(1,3)` and `chainEdge(2,3)` appear in the trace alongside the mechanical `supports` edges. So a driver does not only permit a beat; it also explains it into the focal web, which matters under strict relevance, where a beat with only a motivational connection to the focal event would otherwise be excluded.

The general lesson for reading `drivers.lp`: every driver rule has the same skeleton, `driver(S,T,Reason,Cites,t) :- enable(drivers), warmBeat(S,T,t), <the reason's condition at t-1>`, and the three fan-out rules at the top of the file (`driven`, `drivenBy`, `chainEdge`) give every rule its three powers at once. To add a driver you write one rule; the fan-out is inherited.

## 5. Beliefs meet drivers: the marked reason

The tree above read the *believed* pressure, `believedPressure(bo,ada,bo,2)`, alongside the *true* pressure, `pressureStanding(ada,bo,2)`. In that run they agreed, because the fine was public. The v4 driver menu splits every state-reading driver into these two halves deliberately: when belief and truth agree the plain reason fires; when the condition holds only in the actor's head a marked reason, `believed(...)`, fires instead; and when the condition is true but the actor cannot see it, nothing fires, so motivation cannot smuggle in unknowable facts. To see the marked half we need an actor who is wrong about something, and the toy provides one in two files. `examples/toy-belief.lp` declares the divergence:

```prolog
believes(bo, variable(("penalty", ada, bo)), true).
```

bo opens the story convinced it has been fined, though no fine exists. And `examples/toy-apology.lp` extends the toy with a warm action for bo to take (it is also this tutorial's first extension recipe, dissected in the next section): `apologise(bo,ada)`, which reads a standing dispute and closes it. The question, `examples/toy-apology-question.lp`, demands an accusation happen and the dispute close false. Run it three ways:

```
$ clingo examples/toy.lp examples/toy-apology.lp examples/toy-apology-question.lp \
        ./*.lp -c min_len=2
UNSATISFIABLE
```

Without a reason, the apology pays its `gateWeight` of 7, the `conduct` pool bursts, and no admissible telling exists: an apology out of nowhere is not a story this record can carry. Note what did *not* happen: the engine did not tell the story anyway with a warning. Realism is a gate.

```
$ clingo examples/toy.lp examples/toy-apology.lp examples/toy-apology-question.lp \
        examples/toy-belief.lp examples/toy-drivers.lp ./*.lp -c min_len=2
Optimization: 2
OPTIMUM FOUND
```

With the belief declared and the menu on, the story exists and costs almost nothing: `accuse(ada,bo)` at week 1, `apologise(bo,ada)` at week 2. The ledger shows the reason, and shows it marked:

```
drivenBy(2, believed(under_pressure(ada,bo)))
misperception(bo, variable(("penalty",ada,bo)), true, 0)   ... persisting through week 5
```

The derivation differs from the plain tree in exactly two leaves:

```
driver(bo, ada, believed(under_pressure(ada,bo)), none, 2)     [drivers.lp, marked variant]
├── warmBeat(bo, ada, 2)                        the apology, sign neg
├── believedPressure(bo, ada, bo, 1)
│   └── believedHolds2(bo, "penalty", ada, bo, 1)
│       └── misperception(bo, penalty(ada,bo), true, 1)   ◄── declared belief, persisting
└── not pressureStanding(ada, bo, 1)            ◄── in truth, no fine was ever imposed
```

Where the plain rule demanded the pressure be real, the marked rule demands it *not* be, and stamps the reason so the reader of the scenario knows this beat runs on a misperception. The `misperception` atoms persist to the horizon because nothing in this story corrects them: no public flip of the fine variable ever happens, and no beat of bo's reads it. Had one, the trace would show `surprised(bo,t)` at the moment of correction, as the README's covert run does.

This is the perception layer's whole design visible in one example: beliefs are a sparse ledger of divergences; the drivers consume beliefs rather than truth; and the scenario's stated reasons are honest about which of them are delusions.

## 6. Extending the engine: five recipes, all verified

Everything in this section was run before it was written, and each recipe names the exact rows or rules to add and which bus they join. The general principle: you extend the engine by writing to a bus (a fact table the interface declares, or one of `implausibility/4`, `driver/5`, `chainEdge/2`, `caused/3`), almost never by editing an engine rule.

### Recipe 1: a new action class

The apology above is the worked example; `examples/toy-apology.lp` is its complete implementation. An action class needs rows on two sides. The physics side (in production, the PDDL; in the toy, hand-compiled): the `action`, its `precondition` and `postcondition` rows, and `numEffect` if it moves numbers. The vocabulary side, which is what the *engine* needs to judge it:

```prolog
actionIntensity("apologise", 0).  actionSign("apologise", neg).
gateWeight("apologise", 7).
rarity("apologise", 1).
```

The engine tells you what you forgot. Omit the `rarity` row and rerun; the answer changes from `base_rate("apologise")` at 1 to:

```
implausibility(novelty, unlisted("apologise"), 2, 3)
Optimization: 4
```

The novelty family's `unlisted` rule is a default for classes the table forgot, priced at `w_unlisted`, so a missing row is visible in every bill rather than silently free. Omit the `actionSign` row and the beat is neither warm nor coercive, so the gate, the drivers, and the pacing family all ignore it; that one is *your* responsibility, because the engine cannot know a nameless class's register.

### Recipe 2: a new driver

`examples/toy-drought.lp` is a complete topic-supplied driver, one rule:

```prolog
#program step(t).
driver(S,T,drought_truce,none,t) :- warmBeat(S,T,t), happened(dry_spell,TT), TT <= t.
```

In words: once the dry spell has happened, conciliation needs no further justification, whoever offers it. Note what the rule did not need: no edit to `drivers.lp`, no `enable(drivers)` (the switch gates the generic menu, not the bus), and no wiring, because the fan-out rules read the bus wherever the atom came from. Running the base question with only this file added:

```
$ clingo examples/toy.lp examples/toy-question.lp examples/toy-drought.lp ./*.lp
occurs(action(("settle",bo,ada)),3)   drivenBy(3,drought_truce)
Optimization: 10
```

The optimum changes from the mediation telling to the settle telling, exactly as the full menu changed it, but now by the topic's own theory of motivation. A driver whose reason cites a beat (fourth argument a step rather than `none`) additionally threads `chainEdge`; use that form when the reason is an answer to something told.

### Recipe 3: a new charge family and its pool

`examples/toy-stewardship.lp` is a complete judgment extension, one rule:

```prolog
#program step(t).
implausibility(stewardship, council_onstage(M), t, 2) :- brokered(M,_,_,t).
```

In words: every appearance of the broker is slightly implausible, because councils are slow to move. The family name `stewardship` is new; nothing registers families anywhere, the atom itself is the registration. Run the base question with it and the bill grows:

```
implausibility(stewardship, council_onstage(cy), 3, 2)
unpooledFamily(stewardship)
Optimization : 13
```

Both lines matter. The charge steers the optimiser (11 became 13) even though no pool contains it, because `#minimize` reads the whole bus; but it does not *gate*, because the budget constraint sums per pool, and this family is in none. The canary `unpooledFamily(stewardship)` says so explicitly, and `-c strict_pools=1` turns that warning into an error. To make the charge count against the cap, add one row: `inPool(stewardship, conduct).`, after which the canary disappears and the `conduct` pool reads 3 of 6. This two-step is the intended workflow: a new family is first visible, then capped.

### Recipe 4: a new analyst instrument

`examples/toy-deadline.lp` is a complete instrument: a predetermined element with a deadline, which the shipped `inevitable/1` deliberately lacks.

```prolog
inevitableBy("divert", 2).

#program check(t).
deadlineMet(C,D) :- query(t), inevitableBy(C,D), eventName(C,TT), TT <= D.
:- query(t), inevitableBy(C,D), not deadlineMet(C,D).
```

The pattern to copy is the pair of rules, not the constraint alone: derive the met-condition positively, then forbid its absence. Instruments must fail loudly (a constraint over a mis-spelled class should refuse, not silently pass), and this shape gives that for free, because an unmatched `inevitableBy` derives no `deadlineMet` and the constraint fires. Verified both ways: with the deadline at 2 the base optimum is unchanged at 11 (the diversion was already at week 2); edit the deadline to 1 and the run is UNSATISFIABLE, because week 1 cannot carry a diversion (no fine stands yet). Guard every check rule on `query(t)`, or it will be evaluated at every grounded horizon.

### Recipe 5: a new topic

A topic is everything the toy's vocabulary block declared, at scale, and `interface.lp` is the checklist: it is nothing but `#defined` declarations, one per table the engine reads and one per read-back it offers, so a topic author can go down that file line by line asking "do I have a row for this". The minimum viable topic is smaller than you might expect: `agent/1`, `actionIntensity/2` and `actionSign/2` for every class, a `rarity/2` table, and the two pool tables. Everything else (ladders, ties, marks, capacities, motives, drift, covert classes, the consistency matrix) switches on a layer when declared and leaves it quiet when not, which is why the engine runs the same files against the toy and against the shipped cameo board. The cameo topic under `topics/cameo/` is the full-scale instance to copy from, including the pattern of `#defined` guards for engine read-backs (`covertNow/1` and friends) that keep the topic loadable on older engine versions.

### Where things live: a routing table

| you want to | you write | it joins |
|---|---|---|
| a new action's meaning | `actionIntensity`, `actionSign`, `rarity`, `gateWeight` rows | topic vocabulary |
| a reason for conciliation | one `driver/5` rule | the driver bus |
| a new "that would not happen" | one `implausibility/4` rule, one `inPool` row | the charge bus |
| a causal link the chain cannot see | one `chainEdge/2` rule | the chain bus |
| autonomous world motion | `drift`, `driftWhile`, `scheduledEvent` rows | the `caused` bus, via the engine |
| a new hard demand on the ending | a met-rule and a constraint in `check(t)` | the instruments |
| a synchronic impossibility | one `incompatible/4` row | the matrix |
| a covert action class | one `covertClass/1` row | the perception ledger |
| a changed threshold or weight | `-c name=value`, or edit `tuning.lp` | the constants |
| a changed hard requirement | an engine file, with a README note | the engine itself |

The last row is deliberately the only one that touches the engine. In our experience every extension we have needed so far, including the environment layer, the drivers, and the perception ledger, was first prototyped as bus writes in a scratch file exactly as in these recipes, and only promoted into an engine file once it proved topic-independent. We suggest the same route: prototype beside the engine, promote into it only what more than one topic wants.

## 7. Where to go next

Read the sources in the order the map suggests: `scenario-core.lp` and `reification.lp` first (the pulse and the vocabulary), then `world.lp` (the shapes), then `plausibility.lp` with `budget.lp` (the gate), then the three criteria files, then the instrument layers. Each is short; the longest, the driver menu, is barely over a hundred lines, and the whole engine is under nine hundred. The [README](README.md) documents every file's purpose rule by rule and records the design decisions and their costs, including the two exploits (the red-line waiver and the ancestor-only focal web) that earlier versions of the strategy and relevance layers permitted, which are worth reading as case studies in how a solver will use any freedom a constraint leaves it. The experiment harness under `experiments/v4-cameo/` shows the same engine driven from Python against the compiled cameo board, which is the production shape of everything this tutorial did by hand.
