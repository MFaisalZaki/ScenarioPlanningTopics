# The Polyscene Encodings, Version 4

One ambition of scenario planning is for a machine to tell a plausible story about how the future might unfold. This engine is our attempt at that problem. It is given a description of the world's current state, the actions available to the actors in it, and a set of standing questions from an analyst, and it searches for a telling (i.e., a sequence of events, one per time step, that the world as modelled could actually produce) that answers those questions. Such a telling is called a scenario. We deliberately attach no probability to what the engine tells: following the scenario planning literature, a scenario is a realistic story rather than a forecast, and realism is enforced as a gate rather than computed as a score.

The literature requires three qualities of any scenario: plausibility (i.e., an informed audience would accept that the story could happen), internal consistency (i.e., the story does not contradict itself, either within a single moment or across its causal structure), and relevance (i.e., the story bears on the question the analyst actually asked). Version 4 of these encodings was rebuilt from the bare minimum so that each quality is modelled explicitly, as a constraint, in its own file. Everything else, including the world's autonomous dynamics, the actors' beliefs, and the strategies under test, arrives as data through one interface file, so that swapping the topic (i.e., the domain the engine tells stories about) requires no engine edits.

This document explains, first, how the engine works and how it projects a future; second, the purpose of every file in this directory, with the explanation mapped to the rules the file contains. The comments were removed from the programs themselves, so this document is the documentation of record. A companion document, the [tutorial](TUTORIAL.md), teaches the same engine bottom-up: the rule-dependency map, a complete atom-by-atom trace of a run, the driver effect derived end to end, and five verified recipes for extending the engine yourself. Read this document to look things up; read the tutorial to learn the system. Throughout, we use one toy topic, small enough that every rule can be shown firing on atoms short enough to read. The shipped topic, the cameo geopolitics board under `topics/cameo/`, follows exactly the same contract at a larger scale; nothing in this document is specific to the toy.

## The toy world: two farms and a stream

The toy world has three actors: two neighbouring farms, `ada` and `bo`, that share a stream, and a village council, `cy`, that can step between them. It is not merely an illustration: it ships as a runnable file, `examples/toy.lp`, with the analyst's questions in sibling files, and every solver output quoted in this document is reproduced by the commands shown.

The compiled planning task (i.e., the PDDL domain and problem, ground and translated into `action/1`, `variable/1`, `precondition/3`, `postcondition/4`, `numEffect/3`, and `initialState/2` facts) supplies the physics; `examples/toy.lp` plays this role with a dozen hand-compiled actions. The boolean fluents are `trade(X,Y)` (the farms exchange produce), `dispute(X,Y)` and `feud(X,Y)` (two grades of quarrel, `X` quarrelling with `Y`), `penalty(X,Y)` (a fine imposed by `X` stands on `Y`), and `sabotage(X,Y)` (`X` has secretly damaged `Y`'s sluice gate). The numeric fluent `water(X)` is each farm's reserve. The action classes are `accuse` (a public complaint, opening a dispute), `fine` (imposing a penalty), `divert` (turning the stream away from the neighbour, which opens a feud, ends the trade, and costs the victim two units of water), `settle` (paying off a standing penalty), `mediate(M,X,Y)` (the council brokering between the farms), `tamper` (the covert sluice damage, seen only by its perpetrator), and `inspect` (a farm examining its own sluice, which reads the covert variable and opens a dispute with the culprit). Note that no fluent shares a name with an action class: the `fine` action leaves a `penalty` mark, and the covert `tamper` action leaves a `sabotage` mark, so that a state can never be mistaken for the event that produced it. Diverting requires one's own penalty to be standing (i.e., the quarrel must have been formalised first); mediating requires a standing feud, and so does the council's own fine, because the council acts only once a quarrel is public. Initially `trade(ada,bo)` holds, `water(ada)` is 5 and `water(bo)` is 6, and everything else is false.

The engine sees none of these names. What it sees is the topic's vocabulary, a set of plain facts that tell the engine what the physics mean:

```prolog
agent(ada).  agent(bo).  agent(cy).

actionIntensity("accuse",  1).  actionSign("accuse",  pos).
actionIntensity("fine",    2).  actionSign("fine",    pos).
actionIntensity("divert",  3).  actionSign("divert",  pos).
actionIntensity("settle",  0).  actionSign("settle",  neg).
actionIntensity("tamper",  2).  actionSign("tamper",  pos).
actionIntensity("inspect", 1).  actionSign("inspect", pos).

ladderRank("dispute", 1).  ladderRank("feud", 2).
tieRel("trade").           tieFluent("trade").
pressureMark("fine").      settlingClass("settle").
brokerSymClass("mediate"). capacityFluent("water").
covertClass("tamper").     gateWeight("settle", 6).

motive(ada, variable(("trade", ada, bo)), 4).

rarity("accuse", 1).  rarity("fine",   2).  rarity("settle",  1).
rarity("mediate", 2). rarity("divert", 6).  rarity("tamper",  8).
rarity("inspect", 1).
rarityOn("fine", cy, ada, 4).

inPool(novelty, surprise).      inPool(contact, surprise).
inPool(pacing, conduct).        inPool(repetition, conduct).
inPool(motivation, conduct).    inPool(selfinterest, conduct).
inPool(knowledge, conduct).     inPool(continuity, conduct).
poolCap(surprise, 12, 5).       poolCap(conduct, 6, 5).

incompatible(variable(("trade", ada, bo)), true,
             variable(("feud",  ada, bo)), true).

driftWhile(variable(("water", ada)), -1, 2, variable(("feud", ada, bo))).
driftWhile(variable(("water", bo)),  -1, 2, variable(("feud", ada, bo))).
scheduledEvent(dry_spell, 3).
eventAdds(dry_spell, variable(("water", ada)), -1).
eventAdds(dry_spell, variable(("water", bo)),  -1).
```

Reading these top to bottom: diverting the stream is the gravest thing a farm can do (intensity 3) and the rarest thing the record has seen short of tampering (rarity 6); a standing penalty is pressure; the trade is a tie, and ada values it (the `motive` row); the two quarrel grades form a ladder; the council's mediation is a symmetric broker move; tampering is covert; a settling move with no reason behind it costs 6; a fine is ordinary between the farms but rare from the council (the `rarityOn` row, a pair-specific override of the class rate); charges pool into `surprise` (how unusual the events are) and `conduct` (how oddly the actors behave), capped at 12 and 6 respectively for a five week horizon; trading and feuding cannot both hold; and the world has its own motion, because a feud dries both farms by one unit every two weeks, and a dry spell costs each farm one unit at week 3 regardless of what anyone does.

The analyst then asks one question, as four facts:

```prolog
focal(variable(("feud", ada, bo))).
endState(variable(("feud", ada, bo)), true).
trend(variable(("water", bo)), down).
inevitable("divert").
```

In words: the exercise is about the feud (the focal declaration), the analyst wants a story that arrives at an open feud within five weeks (the end state), in which bo ends worse off for water than it began (the trend), and in which a diversion happens somewhere (the inevitable). How the world gets there is exactly what the analyst does not specify, and exactly what the engine must find.

## How the engine works

The engine is a layered answer set program solved by clingo, and its input divides into three sources. The compiled task supplies the physics: what can happen and what each happening changes. The topic supplies the vocabulary above: what each happening means and how rare it is. The analyst supplies the question. The engine layer, the files in this directory, is everything in between, and it never names a fluent or an action class; everything it knows about the toy world arrived through the facts in the previous section, via the declarations in `interface.lp`, which is the seam of the whole design.

The three scenario criteria are then divided between two enforcement styles. Hard requirements are integrity constraints: a telling that violates one is not a scenario at all, and the solver discards it. Internal consistency and relevance are of this kind, and so are the analyst's instruments; a mis-spelled variable in an end state produces unsatisfiability rather than a silently unconstrained run. Plausibility is the exception, because it is a matter of degree: it is enforced through charges (i.e., reified `implausibility(Family, Reason, Beat, Weight)` atoms) that accumulate against the topic's budget pools. A telling that exceeds a pool's cap is discarded like any other violation, but within the caps a story may spend, which is what allows rare events to be told at all. On the toy, a telling containing one diversion starts 6 units into the 12 unit `surprise` pool; a telling containing two diversions and a tampering (6 + 6 + 8) exceeds it and cannot be told at any ordering. The one optimisation criterion, at the bottom of the stack, prefers the telling that spends the least. This arrangement has a cost worth stating: because plausibility is a gate rather than a score, the engine cannot rank two admissible scenarios by likelihood, only by how much implausibility each carries. We accept this cost because it is exactly the stance the literature takes.

Unsatisfiability is therefore itself an answer, and it comes in two flavours that should be distinguished. Structural UNSAT means the question contradicts the world or itself: asking the toy for `endState(variable(("feud",ada,bo)), true)` together with `endState(variable(("trade",ada,bo)), true)` is refused before any story is told, because the consistency matrix forbids the pair. Budget UNSAT means the story exists but costs too much: asking for both a diversion and a tampering inside the 12 unit pool is refused not because the world cannot produce them but because the record (i.e., the rarity table compiled from it) will not admit that much surprise in five weeks. Re-solving with the budget inflated (`-c stress=300`) distinguishes the two cases, since a structural refusal survives any budget.

## How a future is projected

The engine projects a future as a single trajectory of states, from state 0 to the queried horizon. Four writers build it, and everything else judges it. We walk the toy question through all five weeks; every atom shown is derived by the rules exactly as written.

State 0 is the compiled initial state, completed under the closed-world assumption (i.e., every boolean the task does not list as true is made explicitly false, because preconditions need explicit falsity to read). The toy opens with `holds2("trade",ada,bo,0)`, `water(ada)` at 5, `water(bo)` at 6, and every quarrel fluent false. From the vocabulary the engine already derives `tie(ada,bo,0)` (the trade, read in both directions) and `affiliativeStake(ada,bo)` (ada's motive on a tie fluent, with positive weight).

At each step `t`, the state advances through one shared bus, the planner's `caused/3` predicate, fed by three writers. First, the beat: the solver chooses at most one action, and the effect tables write its changes. Second, the environment: drift that is due this step, and any scheduled event, write autonomously, with the beat winning any conflict over the same variable, because agency outranks momentum. Third, inertia: everything untouched persists. A fourth writer shadows all of this without touching the world: the perception layer updates each actor's beliefs, so that public changes become common knowledge while covert changes strand every non-witness on a stale value. In the telling below no covert beat occurs, so belief equals truth throughout, and the ledger stays empty.

A telling that answers the analyst's question is the following, at three beats:

| week | beat | what it changes | charges |
|------|------|-----------------|---------|
| 1 | `fine(ada,bo)` | `penalty(ada,bo)` becomes true, a standing pressure mark | novelty 2 |
| 2 | `divert(ada,bo)` | `feud(ada,bo)` true, `trade(ada,bo)` false, `water(bo)` 6 to 4 | novelty 6, selfinterest 1 |
| 3 | `mediate(cy,ada,bo)` | the council steps in; the telling stops | novelty 2 |
| 4 | (silence) | dry spell fired at 3; feud drift fires now | none |
| 5 | (silence) | nothing due | none |

Week 1 reifies to `event2("fine",ada,bo,1)` and therefore `told("fine",ada,bo,1)`; being intensity 2, it is a `coerciveBeat(ada,bo,1)`, and its mark makes `pressureStanding(ada,bo,1)`. It is loud but not surprising: the contact family does not charge it, because the farms trade, and a fine between parties with a standing tie is no bolt from the blue. Week 2 is the pivotal beat. Its precondition reads the penalty written at week 1, so the chain records `supports(1,2)`; the pacing family stays quiet, because the week 1 coercion is the prelude that a top-intensity move demands; but the self-interest family notices that ada's diversion destroyed the trade ada itself values, and prices the own goal at 1 (the motive weight 4, divided into units of 5, rounded up). The write to `feud(ada,bo)` is the focal write. Week 3 reads the standing feud, so `supports(2,3)`, and the mediation is the aftermath the feud provoked.

Then the story stops, but the world does not, and this separation is the point of the environment layer. The dry spell was scheduled for week 3 and fires whether or not anyone attends to it, taking both farms down one unit; the feud drift is due at week 4 (every second week, and the feud stood the week before), taking both down another. The close finds `water(ada)` at 3, `water(bo)` at 2, and the feud standing. Every instrument is now checked at the horizon: the end state holds, the trend holds (2 is below the opening 6, and note that the story's own beat contributed only 2 of the 4 units lost, the world contributed the rest), and the inevitable diversion was told. Relevance holds because every beat is in the focal web: weeks 1 and 2 are ancestors of the focal write and week 3 is its aftermath. Consistency holds at every state, because the diversion ended the trade in the same breath as it opened the feud; had the compiled `divert` not done so, the matrix would have rejected the telling at week 2, which would be a finding about the domain model rather than about the story. The total spend is 10 of 12 in the `surprise` pool and 1 of 6 in `conduct`.

That is the projection; what remains is why this telling and no other came out of the solver. The general character of the layer stack is that the hard files decide what is a scenario at all, and the charges decide which scenario is told; the next section shows both halves at work, on the solver's actual output.

## Behind the solver: why this telling and no other

The previous two sections walked the telling by hand. In this section we obtain the same telling from the solver, and everything quoted is real output. The toy is solved by handing clingo the physics, the question, and the engine layer together; the `runtime.lp` script grounds the base once, then the five step programmes, then the check, raises the `query(5)` external, and calls the solver:

```
$ cd src/polyscene/encodings-v4
$ clingo examples/toy.lp examples/toy-question.lp ./*.lp
```

What happens next is ordinary answer set solving, and it helps to name the two phases. Grounding turns every rule in this directory into its finite instances over the toy's atoms; from here on there is no narrative machinery left, only a propositional constraint problem in which one choice atom per week (`occurs(A,t)`) is open and everything else is consequence. Solving is conflict-driven search over those choices, and the hard constraints (the physics' preconditions, the scenario core, consistency, relevance, the instruments, the budget caps) prune candidate futures. The single `#minimize` statement then turns the survivors into an optimisation problem, solved by branch and bound (i.e., each time a model is found, its spend becomes a ceiling, and the search continues for a strictly cheaper one until none exists). The run prints, reformatted here one atom per line:

```
Answer: 1
occurs(action(("fine",ada,bo)),1)
occurs(action(("divert",ada,bo)),2)
occurs(action(("mediate",cy,ada,bo)),3)
happened(dry_spell,3)
implausibility(novelty,base_rate("fine"),1,2)
implausibility(novelty,base_rate("divert"),2,6)
implausibility(selfinterest,own_goal(ada,variable(("trade",ada,bo))),2,1)
implausibility(novelty,base_rate("mediate"),3,2)
Optimization: 11
OPTIMUM FOUND
```

This is the telling of the previous section, found in 67 milliseconds, and the answer is self-documenting: the three `occurs` atoms are the story, `happened` is the calendar firing whether or not anyone attends to it, and the four `implausibility` atoms are the itemised bill, summing to the printed 11. `OPTIMUM FOUND` is the solver's proof that no admissible telling spends less.

No cheaper or different telling exists, and the reason divides between the layers. The hard layers force most of the story's shape. The end state names `feud(ada,bo)`, and the only writer of that variable is `divert(ada,bo)`, whose precondition demands ada's standing penalty. The fine's own precondition reads only the initial state, and causal connectedness (`consistency.lp`) permits an initial-state-only beat solely at the opening. The fine must therefore be week 1 and the diversion week 2, and the solver never had a choice about either. The one genuinely open decision is the third act (`min_len` is 3), and each rival for it dies to a different layer:

| third act | fate | which layer kills it |
|-----------|------|----------------------|
| `settle(bo,ada)` | thaw with no reason, gate charge 6, `conduct` reaches 7 of 6 | plausibility gate (motivation), budget |
| `fine(cy,ada)` | a stranger's coercion, `bolt` charge 8, `surprise` reaches 20 of 12 | plausibility gate (contact), budget |
| `accuse(bo,ada)` | reads only initial values, so no earlier beat supports it | causal connectedness |
| `divert(ada,bo)` again | `stutter` 2 and `retold` 4 and another 6 of rarity | both pools burst |
| `mediate(cy,ada,bo)` | rarity 2, grounded by the feud | survives, at 11 |

That the table is exhaustive is itself checkable, because instruments are constraints: adding `refrain("mediate").` to the run returns UNSATISFIABLE, which is the engine agreeing that without the mediation no admissible story reaches the feud at all. The same one-line experiment at `-c stress=0` is also UNSATISFIABLE: no telling of this question spends nothing. Both refusals are answers, and both cost milliseconds to obtain.

The optimisation phase is easier to watch when the solver has real room to descend, and enabling the driver menu provides it, because a driven settle no longer pays the gate. Running with `examples/toy-drivers.lp` added prints four models, each strictly cheaper than the last:

```
Answer: 1   Optimization: 16
Answer: 2   Optimization: 12
Answer: 3   Optimization: 11
Answer: 4   Optimization: 10
OPTIMUM FOUND
```

The first incumbent (i.e., the best model the search holds at a given moment) is whatever admissible telling the search stumbles into first, and it is a clumsy one: ada fines, bo settles the fine off, ada fines again (paying `retold` 4 for the rerun), and only then diverts, at week 4, for a total of 16. The second incumbent drops the rerun and reverts to the mediation ending, with the settle appended at week 4, at 12. Note the settle's ledger: six reasons now stand on it, among them `drivenBy(4, brokered_channel(cy))`, the settle leaning on the mediation channel opened one week earlier. The third incumbent notices the settle was optional and drops it, rediscovering the driverless optimum at 11. The fourth notices something better: the settle can replace the mediation as the third act, because bo settling under ada's standing penalty is driven (`drivenBy(3, under_pressure(ada,bo))`, alongside `told_pressure`, `bond`, `told_losses`, and `thread`), pays no gate, and its rarity 1 undercuts the mediation's 2. The optimum falls to 10, and the story itself has changed: under the driver menu, the cheapest future is not the council stepping in but bo capitulating. This is the answer to why a scenario was generated, in general: it is the cheapest story the gates admit, and the sequence of incumbents is the solver's own record of the costlier stories it abandoned on the way.

The remaining instruments show up in the same outputs. Declaring the red-line policy of `examples/toy-redline.lp` (a diversion by ada demands the council's fine within two weeks) returns UNSATISFIABLE at the default budget. The table above already says why: the response the policy demands is a stranger's coercion, and buying the council into contact first, through a mediation, pushes novelty past the cap. The tunnel's verdict is that this deterrent cannot be executed on this record's budget. At `-c stress=150` the story exists and costs 15: the crossing at week 2 (`crossed(p1,2)` is shown), the mediation at week 3, and the council's fine at week 4, inside the window, priced at the `rarityOn` rate of 4 rather than the class rate of 2. Asking instead the covert question of `examples/toy-covert.lp` (with `-c min_len=2`) produces the perception ledger in the raw:

```
occurs(action(("tamper",ada,bo)),1)
occurs(action(("inspect",bo,ada)),2)
misperception(bo,variable(("sabotage",ada,bo)),false,1)
misperception(cy,variable(("sabotage",ada,bo)),false,1)   ... through week 5
surprised(bo,2)
implausibility(knowledge,unknowable("inspect",bo),2,6)
Optimization: 15
```

ada tampers in week 1 and both bystanders are stranded believing the sluice untouched; bo's own inspection reads the variable in week 2, which corrects its belief (`surprised(bo,2)`) but is priced 6 by the knowledge family, because bo acted on a fact it could not know; and cy, who never looks, stays wrong to the horizon. The `conduct` pool closes at exactly its cap of 6, so this story is admitted at the edge of what the budget tolerates.

Two closing remarks. First, nothing above involved reading the solver's internal data structures: the engine's `#show` directives (the beats, the bill, the ledger, the reasons, the crossings) were designed so that every atom needed to reconstruct why a telling won is in the answer itself. Second, the toy solves in milliseconds, so the branch-and-bound descent looks instantaneous; on the shipped topic at longer horizons the same descent takes minutes, the incumbents arrive one by one, and an interrupted run's best incumbent is still a valid, admissible scenario, only without the optimality proof. With the engine's behaviour established, the remainder of this document is the per-file reference.

## The files

We describe the files in dependency order: the kernel, the world projection, the judgment layers, and the instrument layers. For each file we state its purpose, illustrate it on the toy, and map the explanation to the rules the file contains.

### runtime.lp

This file holds the engine's single `#script (python)` block, and it is mandatory rather than optional, because the reification rules call `@base/1` during grounding. It defines three term functions and one entry point. The function `base` folds a compiled action-variant name back to its lifted name: the compiler splits disjunctive preconditions into `divert_0`, `divert_1` variants, and every judgment layer should see one `"divert"` class. The function `q` maps task spellings to encoding spellings (dashes to underscores), and `pddl` maps them back, which is how the shown report reaches the driver verbatim. The function `main` makes a dumped programme directly runnable by a stand-alone clingo: it grounds the base, the steps up to the dumped horizon, and the check, raises the query external, and solves. Keeping exactly one script block in the whole programme is deliberate, since clingo script blocks share a namespace and a second definition would silently shadow the first.

### reification.lp

This file is pure vocabulary: it unpacks the planner's `occurs/2` into events by arity (`event1` to `event4`, giving name plus arguments), derives `eventName/2`, `involved/2`, and `actor/2` (the initiator, by the first-parameter convention), and unpacks `holds/3` into boolean fluents by name (`holds1`, `holds2`). It also derives `told/4`, the principals' normal form: any beat of two or more arguments, keyed on its first two, which lets one rule cover arities two to four. On the toy, week 2 becomes `event2("divert",ada,bo,2)`, hence `eventName("divert",2)`, `actor(ada,2)`, `involved(bo,2)`, and `told("divert",ada,bo,2)`; the council's week 3 is the arity-3 case, `event3("mediate",cy,ada,bo,3)`, whose `told` form keys on cy and ada. The file's one constraint is the arity canary at the bottom: a beat outside the schema reifies to nothing and would escape every judgment, so `:- occurs(_,t), not eventName(_,t)` refuses to tell what the engine cannot see.

### scenario-core.lp

This file is the irreducible core: every constraint in it is a hard requirement of being a scenario. The choice rule `{occurs(Action,t) : action(Action)} 1` allows at most one beat per step (the driver strips the planner's exactly-one rule expecting this choice to replace it), and `acted/1` and `stopped/1` record the pulse. The `beatMoved` rules demand that every beat change the world (i.e., flip a fluent or move a number), with the guard `not worldMoved(V,t)` ensuring a beat cannot claim the environment's motion as its own: on the toy, a beat at week 3 could not count the dry spell's water loss as its contribution. The constraint `:- acted(t), stopped(t-1)` makes silence absorbing, so the telling above is one contiguous run of three beats and stays stopped from week 4 on. The check-time constraints enforce the minimum length (`min_len`, 3 by default, which is why the toy telling has three beats and not two) and the fence (no beat past the queried horizon, where it would escape judgment). Finally, the `caused` rules at the bottom restate the planner's numeric-delta rule, verbatim for unbounded variables and saturating at any declared `numBound/3` scale; had the toy declared `numBound(variable(("water",bo)), 0, 10)`, a diversion against an already dry farm would leave the reserve at the floor rather than drive it negative.

### interface.lp

This file is the seam between the engine and a domain, and it contains no rules at all, only `#defined` declarations. Its purpose is twofold. First, it documents the contract: everything in the toy's vocabulary block is declared here, alongside what an analyst supplies per run (the instruments) and what the engine derives for the topic to read back (the shapes, the ledger, the belief projection). Second, the declarations let any subset of the layers ground cleanly, because a `#defined` predicate that nothing supplies goes quiet instead of failing; the toy declares no `sees/2` extension and no `dyadExempt/1`, and the layers that read them simply find them empty. The cost of this design is that a genuinely mis-spelled read-back also goes quiet; we accept it for read-backs and compensate for instruments, which are constraints and fail loudly by construction.

### tuning.lp

This file holds every `#const` the engine reads, and nothing else, because clingo rejects a constant declared in two files and because this is the surface an experimenter overrides from the command line (i.e., `-c w_ladder_jump=8` raises the price of impatience without editing an engine module). The constants divide into thresholds (such as `serious_intensity`, above which a move counts as coercion; the toy's fine, at intensity 2, sits exactly on it), charge weights (one per generic charge), the plausibility knobs (`stress`, which reads every declared pool cap at a percentage, and `polish_sign`, which flips the ordinariness tiebreak into a most-implausible hunt), and the regime switches for consistency and relevance (`connected`, `relevance_strict`). On the toy, `-c stress=0` demands a telling that spends nothing and returns UNSAT, itself a finding: every story that reaches the feud must pass through at least one rare event.

### world.lp

This file derives the world projection (i.e., the predicates the judgment layers read) from the topic's vocabulary, so that the deriving rules, which were identical in every topic, live in the engine and only the fluent names arrive as data. The rules for `tie/3` read the `tieRel` table in both directions, which is how `trade(ada,bo)` shields both farms from the contact charge; `stanceAt/4` reads the ranked ladder, so the diversion's feud registers as a stance at rank 2; `capacity/3` reads the declared health function, giving `capacity(bo,4,2)` after the diversion; and `directed/4` maps two- and three-argument beats onto an actor-on-actor normal form, exempting broker classes, which is why the council's mediation is never judged as cy coercing ada. The shared shapes follow: contact memory (`interacted`, `recentlyInteracted`), serious coercion (`coerciveBeat`), the conciliatory register (`warmBeat`), stance motion raw and direction-normalised (`shiftN`), the settlement ledger (`pairCalm`, `quarrelClosed`), mediation (`brokered`), the derived stakes (`affiliativeStake`, `adversarialStake`, read structurally off `motive/3`), and the live-pressure ledger, in which a pressure mark that a settlement stepped over stops counting as pressure (`steppedOver`, `liveMark`, `pressureStanding`). On the toy, ada's fine leaves a live mark on bo, so the pair's standing pressure licenses the escalation that follows; had the farms settled in between, the same mark would be stepped over and license nothing.

### plausibility.lp

This file is the charge side of the plausibility gate. The planner guarantees only causal possibility; the literature's plausibility bar is higher, and this file models it as six generic families of "that would not happen" charges. The contact family (`bolt`) charges a serious move between strangers, read off the absence of ties and recent interaction: on the toy it stays quiet, because the farms trade, but a fine arriving from a farm bo had never dealt with would cost 8. The pacing family charges a top-rung move with no prelude (`ladder_jump`; the toy's physics already force a fine before a diversion, so the charge never fires there, and it exists precisely for domains whose physics are more permissive), a stance dip-and-recovery inside a window (`bad_faith`), repeated stance reversals (`see_saw`), and net drift beyond the record's own churn (`drift_glut`). The repetition family charges consecutive reruns (`stutter`) and same-class-same-principals retellings (`retold`, written once on `told/4`): fining bo twice would pay the second time. The motivation family (`thaw_from_nowhere`) charges a priced conciliatory beat with no driver, and derives `motiveDriven/1` for the drivers to lean on; it is why a settle out of nowhere costs the toy 6. The self-interest family charges a grave move on a ruined target (`kick_when_down`: had `water(bo)` already been at the floor, the diversion would pay 5 more) and an actor moving the world against its own stake (`own_goal`, the 1 unit ada pays for destroying its own trade), with the guard `not worldMoved(V,t)` ensuring drift is not billed to the actor on stage. The novelty family prices every beat's rarity from the record (`base_rate`, with the pair-specific `rarityOn` overriding the class-wide rate, and `unlisted` as the default for classes the table forgot); it is where 9 of the toy telling's 11 units go.

### budget.lp

This file is the admitting side of the gate and the sole reader of the charge bus. Its one constraint sums charges per pool (`inPool` maps families to pools, `poolCap` caps each pool at the queried horizon) and rejects any telling over a cap, read at `stress` percent. On the toy the telling's charges sum to 10 in `surprise` against a cap of 12 and 1 in `conduct` against a cap of 6, so it is admitted with room to spare; a second diversion would take `surprise` to 16 and the telling would not exist. Families never trade off across pools, which is deliberate: a story cannot buy an extra rare event by being unusually well behaved elsewhere. The `#minimize` at `tier_polish` is the layer's single preference, the ordinariness tiebreak that chose the 11 unit telling over the 15 unit one, and `polish_sign` flips it for the wild-card hunt (i.e., asking for the strangest admissible story instead of the tamest). The canary (`unpooledFamily/1`) names any family that fired outside every declared pool, since such charges count toward nothing and would otherwise be free; `-c strict_pools=1` hardens the canary into an error.

### chain.lp

This file derives the causal chain, mechanism only: no charge and no objective. A beat is `grounded` when it reads a standing mark an earlier beat wrote (`supports`, via `standingWrite`, which carries the writing step as provenance that the planner's own inertia does not), when a disjunctive precondition is satisfied through a holding disjunct's mark, or when a numeric guard reads a number an earlier beat moved (`wroteNumeric`), excluding the self-inflicted case in which a repeat actor reads its own resource. On the toy the chain is `supports(1,2)` (the diversion reads the fine ada wrote) and `supports(2,3)` (the mediation reads the feud the diversion opened): three beats, one connected story. Every mechanical edge also lands on `chainEdge/2`, an open bus to which the drivers and the topic add narrative edges, and which the relevance layer walks.

### consistency.lp

This file models internal consistency in its two halves. The synchronic half is the consistency matrix of the German school: `incompatible(V1,B1,V2,B2)` declares that no state may hold the two boolean readings together, and `incompatibleAtLeast` is the numeric both-high form. The toy's one row, trade against feud, is checked at every state including 0 through the `at/3` projection, which materialises only the watched variables so the matrix costs little. The telling passes because the compiled diversion ends the trade in the same step as it opens the feud; the matrix's real work is rejecting worlds where the physics forgot that, and, as a free service, cross-checking the analyst's other declarations, since an end state that contradicts a declared incompatibility is UNSAT before any story is told. The well-formedness constraints at the top fail loudly on an unknown variable or a value outside true and false. The diachronic half is causal connectedness: `firstBeat` finds the opener, and under the default regime (`connected=1`) the constraint rejects any later beat that is not grounded. Inserting a settle between ada's fine and diversion, answering nothing and read by nothing, would fail this constraint: it would not be an implausible scenario but no scenario at all. Under `connected=0` the same condition instead emits the `episodic` charge into the `continuity` family, for domains whose support edges the chain cannot yet see.

### relevance.lp

This file models relevance by making the focal question data: `focal(V)` names a compiled variable the exercise is about, loudly checked to exist. Declared, it switches on the floor: `focalWrite` collects the beats that write a focal variable, excluding the environment's writes (a number drifting with no beat about it is a world with no story), and the constraint demands at least one. On the toy the focal variable is the feud, its one write is week 2, and the exclusion matters elsewhere: had the analyst declared `water(bo)` focal, the dry spell's write would not count, because nobody did it. Under `-c relevance_strict=1`, every told beat must lie in the focal web, which the file computes as two closures over `chainEdge`: `focalAncestor` walks backwards from the focal writes (weeks 1 and 2, the causes that led to the feud) and `focalAftermath` walks forwards (weeks 2 and 3, the consequences it provokes, transitively). An earlier version used the backward closure alone, which misjudged the aftermath: the mediation is a descendant of the diversion rather than an ancestor, so strict mode rejected the very telling the question asked for. We deliberately stop short of full undirected connectivity, because mixing the directions would let an unrelated thread launder itself into relevance through one late beat that leans on both it and the focal web; the cost is that a beat whose only role is enabling aftermath (i.e., an ancestor of a descendant that never touches the focal event's own causes) remains excluded. Strict mode also inherits the chain's known blind spots and is therefore off by default. Note that relevance is deliberately a constraint rather than an objective, because an optimiser preference can prefer relevant tellings but cannot guarantee one.

### driving-forces.lp

This file inherits the literature's central classification of driving forces by impact and uncertainty, as per-run analyst facts, and it is where three of the toy question's four instruments live. Predetermined elements (i.e., forces already in motion that hold in every scenario) take two forms: `trend(V, up|down)` demands that a numeric variable close strictly beyond its opening value, with the `trendMet` rules constructed so that a trend naming no numeric variable is UNSAT rather than silently satisfied, and the toy's `trend(variable(("water",bo)), down)` is met at 2 against the opening 6; and `inevitable(C)`, with the directed `inevitableOn(C,S,T)`, demands that some beat of the named class be told, leaving the when to the solver, which is what separates a predetermined element from a scripted one. The toy's `inevitable("divert")` says a diversion happens; `inevitableOn("divert",ada,bo)` would say ada does it to bo, and the undirected form deliberately leaves that open, so a run may return bo as the diverter if the costs tie. Critical uncertainties resolved to one outcome are the `endState` family (boolean, at-least, and at-most forms), each a hard condition on the closing state; one engine run per outcome generates the literature's contrasting set, and the classic two-by-two matrix is two end states crossed, for instance feud against trade on the toy, of which the matrix row already rules one cell out. An end state also does the solver a service: anchoring the close prunes every future that does not arrive at the named tomorrow, which on the shipped topic collapses solve times from minutes to seconds.

### environment.lp

This file gives the world its own motion, separating the topic's world model (mechanism, quiet) from the analyst's claims (constraints, loud). The tables are `drift(V,D,P)` (a numeric variable moves by D every P steps), `driftWhile(V,D,P,W)` (the same, gated on a boolean read at the previous state; the toy's feud drying both farms every second week), and `scheduledEvent(E,TT)` with `eventSets` and `eventAdds` (the calendar; the toy's week 3 dry spell). The rules write through the shared `caused/3` bus, so inertia, the numeric valuation, scale saturation, and chain grounding all work without edits; the `beatWrote` rules implement the beat-wins policy by reading the compiled effect tables, so a week 4 beat that itself moved `water(bo)` would silence that week's drift on the same variable; the saturation clauses mirror the core's; and `worldMoved/2` is the read-back by which three other layers subtract the world's motion from the story's, which on the toy keeps the dry spell from counting as anyone's beat, anyone's own goal, or a focal write. Same-value boolean writes are suppressed, so a scheduled event that re-asserts a standing truth neither severs chain provenance nor reads as change. Nothing here is charged, because nothing here chose. The toy's close illustrates the payoff: the story stopped at week 3, yet the world kept drying, and the trend the analyst asked about was met by story and world together.

### drivers.lp

This file is motivation with provenance. One write on the bus, `driver(S,T,Reason,Cites,t)`, fans out into the three things a reason must do: silence the conciliation gate (`driven/3`), sign the shown ledger (`drivenBy/2`), and, when the reason cites an earlier told beat, thread the causal chain (`chainEdge/2`). The generic menu, switched on by `enable(drivers)`, holds every driver expressible in interface vocabulary alone: answered pressure (`told_pressure`, `own_campaign`), standing pressure (`under_pressure`), the bond, reciprocity, the hurting stalemate and its one-sided readings (`mutual_hurt`, `told_losses`, `strain`), the board's geometry (`common_foe`, `encircled`, `second_front`), the running thread, and the brokered channel. The toy telling contains no conciliatory beat, so no gate fires; the menu shows its purpose on the peace variant of the question. Ask instead for `endState(variable(("trade",ada,bo)), true)`, and a telling in which bo settles toward ada after the fine needs a reason, or pays the gate's 6; the rule for `under_pressure` supplies one, because ada's penalty mark stands on bo and bo can see it, so `drivenBy(t, under_pressure(ada,bo))` appears on the ledger and the settle is free. Since the perception layer was added, the four drivers that read fluent state are evaluated against the acting actor's believed world (the `believedPressure` and `believedFoe` projections built on `believedHolds2`), with three cases: (i) when the believed condition and the true condition agree, the reason is plain; (ii) when the condition holds only in the actor's head, the reason is emitted marked as `believed(...)`; and (iii) when the condition is true but unseen, no driver fires at all, which closes the side door by which motivation could smuggle in unknowable facts. Declaring `believes(bo, variable(("penalty",ada,bo)), true)` on the toy, with no fine actually imposed, drives the same settle as `believed(under_pressure(ada,bo))`, a reason true only in bo's head and marked as such. The cost of the split is a near doubling of the menu's rules; with no perception data declared, every rule is bit-identical to its truth-based original.

### perception.lp

This file models the actors' beliefs as a sparse divergence ledger. In a told scenario, seeing is believing: public beats are common knowledge, so belief equals truth by default, and the engine represents only the divergences, `misperception(A,V,B,t)`. In the main toy telling every beat is public and the ledger stays empty for all three actors at every step, at no representational cost, which is the point of sparseness. A misperception is born in one of two ways: declared (the analyst's `believes(A,V,B)`, which stands from the open where it diverges from the initial state, and fails loudly on an unknown actor or variable), or spawned. The spawning case is the toy's covert class, run for real in the covert question behind the solver: ada tampers at week 1, the beat flips `sabotage(ada,bo)`, `covertNow(1)` holds, and every agent that did not see the beat is stranded on the old value, `misperception(bo, variable(("sabotage",ada,bo)), false, 1)` and the same for cy, computed through `priorBelief` and guarded by `wrongAt` so that a change which makes a stale belief accidentally right ends it silently. Sight defaults to the beat's initiator (`sees(A,t) :- actor(A,t)`), because even the target of a covert operation may not know, and the bus is open for the topic to add detection. Self-knowledge exempts the owner position: `selfFacing` covers variables whose first argument is the agent, so ada never spontaneously misperceives its own sabotage, while bo's ignorance of what was done to it is exactly what the ledger records. A misperception dies by observation (`corrected`: a public flip, a witnessed covert flip, or the actor's own beat reading the variable), and the moment of correction is the read-back `surprised(A,t)`: the week bo's own beat first reads the tampered sluice is the week bo finds out. The one charge, in the `knowledge` family, prices a beat whose precondition reads a variable its actor misperceives; it is a charge rather than a constraint because a misperceiving actor can stumble into the right move. The file also derives `believedHolds2/5`, the believed world the drivers read.

### strategy.lp

This file wind-tunnels a strategy (i.e., subjects a course of action the analyst is considering to the futures the engine can produce). The scripted moves are constraints: `commit(A,TT)` pins the exact compiled action to a beat, `commitOn` pins a class on a pair, `refrain` and `refrainOn` forswear a class, and `sitsOut(A)` benches an actor. A pin the world cannot execute is UNSAT, which is the tunnel's verdict that the strategy does not survive contact: `commitOn("divert",ada,bo,1)` fails on the toy, because week 1 has no standing penalty for the diversion to read. The standing policy is the other half, in deterrence vocabulary: `redLine(P,C,S,T)` names the trigger and `response(P,C,X,Y,K)` the answer its crossing demands within K beats; `crossed/2` records the crossings and `respondedTo` checks the window. Declare on the toy that a diversion by ada is the council's red line and a fine on ada its response, within two weeks:

```prolog
redLine(p1, "divert", ada, bo).
response(p1, "fine", cy, ada, 2).
```

The main telling now fails, because the crossing at week 2 is followed by mediation rather than a fine, and the run behind the solver showed what happens next. At the default budget the policy is UNSATISFIABLE: the response it demands is a stranger's coercion, and its `bolt` charge, or the mediation needed to buy the council into contact first, pushes the pools past their caps. At `-c stress=150` the story exists at 15 against the undeterred 11, with the council mediating at week 3 and fining at week 4, inside the window. Either way the analyst learns what the declared deterrent actually costs, and whether the record can afford it at all. The enforcement constraint demands a response within the remaining window (i.e., by the earlier of the declared deadline and the horizon): its guard is `TT < t`, so every crossing with at least one beat of room after it must be answered, and only a crossing at the literal final beat, with no room left at all, is waived. An earlier version waived any crossing whose full window ran past the horizon, and the solver exploited it: in two experiments on the shipped topic it placed the triggering attack at the final beats precisely so the window ran off the horizon and the response was never owed. The present rule closes that loophole, at a cost worth stating: a crossing near the horizon is held to a shorter deadline than the K the policy declared, which we consider the right trade because the alternative lets the trigger's timing decide whether the strategy is tested at all. The two well-formedness constraints make half a policy a loud error.

## Selecting this layer

The engine reads its encodings directory from `ScenarioEngine.ENCODINGS_DIR`, so selecting version 4 is a one-line subclass:

```python
class V4Engine(ScenarioEngine):
    ENCODINGS_DIR = os.path.join(ScenarioEngine.HERE, 'encodings-v4')
```

The layers still absent from this version, deliberately, are the story-quality objectives (roles and consequence, so the only optimisation is the ordinariness tiebreak), the sequence-template and coherence packs, abduction, the signpost read-out, and the diversity machinery, which we intend as a plug-in above single-scenario generation. Numeric and nested beliefs, deception classes, and a validation loop against the record are open research directions rather than omissions.
