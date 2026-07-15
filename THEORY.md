# Theory: diverse geopolitical scenario generation

How this project turns a hand-written world model into a set of *diverse,
causally coherent* futures, and why each piece is there. Code pointers refer
to `src/`.

## 1. The problem

Anticipating geopolitical situations is not a prediction problem — single
point forecasts of open-ended social systems fail structurally. The useful
artefact is a *portfolio of futures*: a small set of scenarios that (a) are
each internally coherent — every event follows from the situation the
previous events created — and (b) are collectively spread over the space of
qualitatively different outcomes, from détente to war.

That reframes scenario generation as **diverse planning**:

- a *world model* defines what events are possible in which situations
  (a PDDL domain + an initial state),
- a *scenario* is a plan: a bounded sequence of events, each applicable in
  the state left by its predecessors — coherence is enforced by the planning
  semantics itself, not by post-hoc filtering,
- *diversity* is defined over a **behaviour space**: an explicit, symbolic
  statement of when two futures count as "qualitatively different",
- generation is done by the **FBI loop** (Forbid-Behaviour-Iterative,
  [pyBehaviourPlanningSMT](https://github.com/MFaisalZaki/pyBehaviourPlanningSMT)):
  find a plan, characterise its behaviour as a logical formula, forbid that
  behaviour, repeat. Diversity holds *by construction*, not by a distance
  metric.

## 2. Futures as plans, without goals

Classical planning asks "how do I reach this goal?". Scenario generation
asks "what can happen from here?" — there is no goal. The planner therefore
runs in **horizon planning mode** (`horizon_planning_mode=True`,
`main.py`): the PDDL goal is empty (trivially satisfied), and trajectories
simply run for a fixed horizon of `H` steps (currently 10). One event fires
per step, so a scenario is a timeline of `H` events.

This is state projection, not goal-directed search: the interesting output
is the trajectory itself and the final state it lands in.

## 3. The world model (`cameo-v7/domain.pddl`)

The domain is a simplified geopolitical event model based on the **CAMEO
event ontology** (Conflict and Mediation Event Observations — the coding
scheme behind news-derived event datasets such as GDELT/ICEWS). Each action
abstracts a CAMEO top-level category, so a generated timeline reads like a
coded event stream.

**Security ladder.** Each pair of countries (dyad) sits at exactly one
security level:

```
neutral <-> tense <-> hostile <-> in-conflict
```

Escalation walks right (demand, threaten, attack); de-escalation walks left
and requires an open `talks` channel (consult under tension, third-party
mediation under hostility or war; open war cuts talks).

**Two-track relations.** Orthogonal to the ladder, each dyad may hold a
symmetric economic tie, `(partners ?a ?b)` — standing trade partnership.
Any combination is legal, so *tense + partners* (US–China) is expressible,
which a single five-level ladder could not say. The tracks are coupled
through events, not levels: `provide-aid` and `forge-ties` establish the
tie, sanctions and war *sever* it — decoupling is an explicit event whose
mark persists to the final state — and trade partners of both sides
qualify as mediation brokers. Because `demand` keys on the ladder only, a
revisionist can pressure its own trade partner (in earlier revisions the
`cooperative` ladder level blocked that forever). The tie is tracked in
the behaviour signature (§5), so futures where a dyad decouples and
futures where it stays coupled are different behaviour classes by
construction.

**Dependence asymmetry (v7).** The tie stays boolean, but a directed
static trait, `(dependent ?a ?b)` — "?a's economy leans on ?b", curated
only where the asymmetry is stark, strictly one direction per pair —
prices *who needs whom more* into the event that severs the tie. Cutting
off a partner that depends on you (`sanction-dependent`) is leverage: the
dependent loses 2 economy points to the imposer's 1, so a dominant
partner can strangle a dependent minnow below the war floors alone, no
coalition needed. Sanctioning the partner *you* depend on
(`sanction-supplier`) is self-harm at a premium: the imposer loses 2 to
the target's 1. Where a dependence direction is on record, the plain
symmetric package is inapplicable — the cost profile is *forced*, not an
option the solver may skip (the encoding has no conditional effects, so
the price discrimination is action-split, like `mediate` /
`mediate-conflict`). Both variants require the standing tie, so the
premium prices the severing only; follow-up packages on a severed dyad
fall back to the plain action. Entangled peers (USA–CHN: stark
dependence both ways) get no entry by curation — mutual dependence is
not asymmetry — and their decoupling stays symmetric pain. Because the
trait is static it never enters the behaviour signature: it sharpens
costs without multiplying behaviour classes.

**Reciprocity (symmetric-by-invariant relations).** Every action updates
*both* directions of a dyad, and problems initialise both directions
equally — so relations are mutual by construction: there is no future where
A is at war with B while B is neutral towards A. The action's parameter
order still records *who initiated* the event, which is what the timeline
reports. This invariant is also what licenses the behaviour space to track
one direction per pair (§5).

**Heterogeneous countries.** Static traits, set once in the problem file,
make countries behave differently:

| Trait | Effect |
|---|---|
| `revisionist ?c` | may initiate disputes from neutral (`demand`) |
| `adjacent ?a ?b` | ground `attack` requires a shared border |
| `major-power ?c` | may `strike` at range (no border needed) |
| `allied ?a ?b` | may `back-ally` (side politically with a warring ally) and `join-war` (enter the war itself — the third war-entry gate besides a border and strike range) |
| `dependent ?a ?b` | directed: ?a's economy leans on ?b — routes tie-severing through the asymmetric sanction variants (leverage / self-harm) |

Status-quo countries are not passive: they escalate *in response* —
`condemn` foreign repression, `back-ally`, `divert`, or counter-escalate
once a dyad is already tense. The world pushes back.

**Cross-strand causality.** A domestic strand (discontent → protest →
crackdown/concede) is coupled to the international one:

- `impose-sanctions` and invasion (`attack`/`strike`) sow `discontent` in
  the target's population — foreign pressure has domestic consequences;
- `divert` models diversionary escalation: a leader facing protests picks a
  foreign dispute to rally the public (protest pauses, the grievance stays);
- `crackdown` produces `repressed`, which lets outsiders `condemn` — a
  domestic choice with international consequences.

These couplings are where emergent narratives come from: e.g. sanctions on
one country ending up, three causal steps later, as a war against a third.

**Costs and deterrence.** One numeric fluent, `(economy ?c)` — a national
capacity pool — prices the use of force:

- *guns vs butter*: `mobilize` requires economy ≥ 2 and costs 1. Its
  adversary parameter is a license (arming needs a standing hostile dyad),
  not an aiming: the war footing is national and fungible across fronts —
  forces raised over one standoff can fight another, and a mobilized
  defender deters all comers;
- *deterrence*: attacking a **mobilized** defender requires a clear
  margin — $\mathit{economy}(s) > \mathit{economy}(t) + 1$ — while an
  unmobilized target can be surprise-attacked by anyone meeting the war
  floor. A mobilized defender fights at a premium; and because mobilising
  itself costs the point it protects, the margin is exactly what keeps
  arming from ever making a peer *more* attackable than staying unarmed.
  The margin gates `join-war` too, so an ally without it against a
  mobilized aggressor is deterred from direct entry and can only fund the
  war — patrons fund, peers fight;
- *attrition*: `attack`/`strike` drain both sides, and the `offensive`
  action (sustained fighting) grinds economies while sowing war-weariness
  `discontent`. Once the floor is unaffordable, only mediation and
  ceasefire remain applicable on that dyad: wars *burn out*, and "who
  blinks first" is expressed as reachability, not preference;
- *sanction pain*: a fresh package costs both sides 1 — the imposer pays
  in trade, and standing regimes are already priced into the grounded
  economies, so a package shaves rather than halves. Strangling a rival
  below the war floors still disarms it without a shot, but takes a
  coalition (each imposer pays 1 while the target pays per package) or a
  minnow target;
- *sanction capacity*: initiating a package needs the weight to
  squeeze — $\mathit{economy}(s) + 2 > \mathit{economy}(t)$ — so a
  hostile minnow can no longer shave a superpower point-for-point
  (sanctions used to be the one power tool every country wielded
  equally). Retaliation is exempt: a standing package from the target
  makes the answer admissible at any weight — counter-sanctions are
  answered behaviour, not initiation (Russia's 2014 counter-embargo on a
  far larger EU). Near-peers clear the margin, so the coalition story
  above survives; the dependence-severing variants are exempt too — the
  tie is the leverage, not raw size;
- *patronage*: `provide-aid` transfers a point, so a small ally can only
  wage war while a patron funds it. The first transfer establishes the
  partners tie (without moving the security ladder); further transfers
  flow only while the receiver is mobilized — sustained wartime
  patronage, but no peacetime aid-spam (numeric effects are exempt from
  the no-vacuous-steps check, so unrestricted repetition would be
  admissible padding).

De-escalation is deliberately free — the exhausted party can always blink.
Because generation is goal-free (§2), costs shape the *reachable set* of
futures rather than any agent's choices: an economically strangled country
does not "decide" not to mobilise, it *cannot*.

Everything else is deliberately plain STRIPS (negation only on equality):
every consequence is explicit and the SMT encoding stays simple. The
numeric strand is the one exception, and it is what pypmt (planning modulo
theories) is built for — linear arithmetic over per-step fluent variables.
Adding it switches the library's compilation path from the Fast Downward
reachability grounder to UP's grounder plus the disjunctive-conditions
remover, which is also what compiles the deterrence `or` away.

## 4. Planning as satisfiability

Generation runs on a **bounded SMT encoding** of the world model (z3, via
`pypmt`; assembled in `BehaviourSpaceSMT`). After grounding — a
reachability grounder instantiates action/predicate schemas and prunes
fluents that can never become true — the encoder builds, for horizon `H`:

- a boolean variable $f_t$ for every grounded fluent $f$ and step
  $t \in 0..H$, constrained at $t=0$ to the initial state;
- a boolean variable $a_t$ for every grounded action $a$ and step $t$, with
  $a_t \Rightarrow \mathit{pre}(a)_t \wedge \mathit{eff}(a)_{t+1}$;
- **frame axioms**: a fluent changes between $t$ and $t+1$ only if some
  action that changes it fired at $t$;
- **sequential semantics**: at most one action per step, no gaps (an action
  at $t$ requires an action at $t-1$, so plans are a prefix of the horizon).

A satisfying assignment *is* a valid trajectory; reading off the true
$a_t$ variables yields the event timeline. Everything else in this project
— diversity, shaping, strata — is expressed as extra constraints on this
one formula.

## 5. Behaviour spaces and the FBI loop

**Dimensions.** A behaviour space is a set of *dimensions*
(`bspace_dims.py`). Each dimension contributes (i) constraints added to the
encoding, and (ii) an `expr(model)` function that, given a found plan's
model, returns a formula pinning down *this plan's value* on the dimension.
The conjunction of all dimensions' values is the plan's **behaviour
class**.

This project uses two signature dimensions:

> **`StatesStatus` — final-state diversity.** The behaviour of a future is
> the complete valuation of the tracked relation predicates (the ladder
> levels `tense`, `hostile`, `in-conflict`, plus the economic tie
> `partners`) over every tracked dyad *at the
> final step* — false literals included. Two futures are "the same" iff
> they end in the same dyad-status vector. Dyads are tracked one direction
> per pair (`combinations`), which the domain's symmetry invariant makes
> lossless.

> **`EventArcs` — decisive-event diversity** (always on). The
> signature additionally records one *ever-fired* boolean per tracked event
> group: who invaded/struck whom and who entered whose war
> (`attack`/`strike`/`back-ally`/`join-war`, projected onto initiator and
> target), and how each domestic crisis resolved
> (`concede`/`crackdown`/`divert`, projected onto the country). Final-state
> diversity alone lets two futures tell the identical story — same
> invasion, same crackdown — while differing in an incidental dyad;
> with arcs in the signature, futures must differ in their decisive events
> or their outcome. Combining dimensions refines behaviour classes, so
> every guarantee below is unchanged; the trade-off is that at small k two
> futures may share a final state while differing as stories.

Because the behaviour is the *complete* vector, forbidding a behaviour
excludes exactly one final-state configuration — the all-neutral vector is
its own class too. (A dimension constraint additionally requires at least
one dyad to leave neutral: the do-nothing future is witnessed by the empty
plan, which the FBI library cannot distinguish from an exhausted space.)

**The FBI loop** (`ForbiddenBehaviorSMTPlanner.plan(k)`):

```
B <- {}                                # forbidden behaviour classes
while |plans| < k:
    check formula under assumption ¬(b1 ∨ … ∨ bn)   # bi ∈ B
    if UNSAT: break                    # behaviour space exhausted
    extract plan p from the model
    b <- ⋀ dim.expr(model)             # p's behaviour class
    B <- B ∪ {b};  plans <- plans ∪ {p}
```

Every iteration must land in a *new* behaviour class, so the k futures are
pairwise diverse **by construction** — no similarity metric, no
post-selection. If the space exhausts before k, a second phase relaxes to
"seen behaviours, unseen plans" and fills the remainder with same-class
variants (it never triggers at this project's settings).

## 6. From diverse plans to convincing scenarios

Diversity alone produces correct but *unconvincing* output, for a
mechanical reason: per behaviour class, the SMT solver returns whatever
model is easiest — typically a 1–3 event trajectory, padded with idempotent
moves if forced longer. Three shaping mechanisms fix this, all implemented
as constraints on the same formula.

**Constraint-only pseudo-dimension.** `ScenarioShape` (`bspace_dims.py`)
is a dimension whose `expr()` returns `None` — it adds constraints but
never enters the behaviour signature. This is the sanctioned way to shape
*which* trajectories are admissible without changing *what counts as
different*:

1. **Full horizon** — some action must fire at the last actionable step;
   since the encoding forbids gaps, this chains back and forces all `H`
   steps to fire. No more one-event futures.
2. **No vacuous steps** — a fired action must change the state:
   $a_t \Rightarrow \bigvee_{f \in add(a)} \neg f_t \vee \bigvee_{f \in del(a)} f_t$.
   Re-protesting an already-protesting population, re-opening open talks
   and similar filler become unsatisfiable.
3. **Justified actions** — changing the state is necessary but not
   sufficient: an effect can be overwritten before anything reads it
   (talks opened then cut, enablers never consumed). Causal-chain
   justification requires every fired action to *leave a mark*: some
   effect it actually flipped must either be **read** by a later fired
   action while still holding (a causal link), or **persist** to the final
   state (a lasting mark). Because the constraint applies to *all* fired
   actions, causal links compose by themselves: a link's reader is itself
   constrained, justification flows strictly forward in time, and every
   chain must terminate in the final state — no recursive definitions
   needed. Two anchor modes: `outcome` (default) accepts a lasting mark on
   any fluent; `signature` accepts it only on the tracked relation
   predicates, forcing every chain to end in the behaviour vector itself.
   `signature` is deliberately *not* the default: it prices domestic
   subplots out of scenarios unless they feed relations, and relation
   flip-flop cycles become the cheapest admissible chains — stricter is
   not more convincing. Numeric effects count as state changes and, under
   `outcome`, as lasting marks: the deltas are nonzero constants, so the
   final value shifts (exact cancellation by a later opposite delta is the
   accepted approximation).

**Plausible representatives** (`fbi_ext.py`). Even a shaped class
contains many trajectories, and a plain SMT solver returns an arbitrary
one — which is how a broke, invaded country ends up gifting its last
economy point to a superpower: causally legal, strategically absurd.
Rather than filtering (which would weaken coverage) or hard-gating (which
would remove moves from states where they make sense), generation solves
with **MaxSMT**: `z3.Optimize` keeps every hard constraint — encoding,
dimensions, strata, forbidden classes — and adds weighted soft penalties
on *situationally* implausible moves — aid against the economic gradient,
gifting mid-war to non-allies, diversionary disputes with one's own ally,
sanctions from an empty treasury — and on narrative padding: a dyad
re-entering a relation level it already held pays per oscillation, so
repetitive flip-flop cycles lose to acyclic stories within a class. Each FBI iteration then returns the
most plausible trajectory *within* the behaviour class it explores;
diversity semantics are untouched. Weights are relative preferences, not
calibrated utilities.

**Severity stratification** (`main.py`). Behaviour classes are enumerated
in solver-preference order, which skews shallow: with 3 dyads there are far
more "somebody got tense" vectors than war vectors, so small k never
reaches war. Instead of one run of k, generation runs once per **stratum**
— a constraint on the final state. From an all-neutral start the strata
are absolute:

| Stratum | Final-state constraint |
|---|---|
| `war` | some dyad `in-conflict` |
| `crisis` | some dyad `hostile`, none `in-conflict` |
| `calm` | no dyad `hostile` or `in-conflict` |

A world grounded mid-crisis breaks absolute strata: an inherited war
satisfies "some dyad `in-conflict`" with zero war events, so the "war"
future need not be about war at all. For non-neutral initial states the
strata are therefore defined as **deltas against the initial state**
(`--strata auto` switches automatically). With W = some dyad newly at war,
A = some dyad strictly above its initial severity, R = some
initially-warring dyad now below `in-conflict`:

| Stratum | Delta constraint | Grounded reading |
|---|---|---|
| `new-war` | W | the war spreads, or a new one erupts |
| `escalation` | A ∧ ¬W | tensions rise short of new war |
| `resolution` | ¬A ∧ R | a standing war ends |
| `frozen` | ¬A ∧ ¬R | armed status quo |

Since W ⊆ A, the four cases partition the final-state space — as the
absolute strata do — and the initial state is a constant at encode time,
so a delta stratum is still a final-state constraint. Classes from
different runs therefore never coincide, and the union of the per-stratum
results is exactly as diverse as a single-run result, while guaranteeing
coverage from peace to war.

**Outcome reporting.** Each returned plan is re-simulated (`scenario.py`) and
reported with its final-state delta — the facts that differ from the
initial state (one direction per symmetric relation). A scenario is then a
timeline *plus* its consequences, which is what makes it readable as a
story.

**Prose rendering.** A presentation layer (`narrate.py`) compiles each
scenario into an analyst-style brief: a headline derived from the stratum
and the decisive events, one sentence per event with economy movements
annotated from the simulated states, and a closing paragraph read off the
final state. It is deterministic template rendering — the semantics live in
the simulation, the templates only verbalise it — and it is deliberately a
separate layer, so richer wording (e.g. an LLM pass) can replace it without
touching generation.

**Leading indicators.** Each brief closes with a *watch line*: the
earliest event that tells an analyst this future is unfolding rather than
any sibling in the portfolio (following the signpost idea in IBM's
Scenario Planning Advisor line of work — Sohrabi et al., AAAI 2017/2018).
The indicator is portfolio-relative, so `Portfolio` computes it, and
uniqueness is judged on what the news feed can distinguish, not on
internal action names: every action maps to an observable class — its
CAMEO root code plus the actors visible in the feed (`OBSERVABLE` in
`scenario.py`) — under which `attack`/`strike`/`join-war` on the same
dyad are one war signal and all three sanction variants are one coercion
signal, while mutual events (ceasefires, talks) drop the initiator
direction the news cannot see. The earliest event ruling out the most
siblings wins; when two futures share their whole observable set (same
events, different landing) the brief says so honestly instead of
inventing a tripwire. Because both the domain actions and GDELT events
are CAMEO-coded, an indicator is a runnable query against the feed, not
just prose — which is what lets the backtest score it (§9).

## 7. A worked example

One generated `war` future (horizon 10, toy problem: alden a status-quo
major power with economy 8, borvia a revisionist middle power with a
discontented population and economy 5, cedra a small state allied to alden
with economy 3):

```
 1. demand(borvia, alden)                  borvia opens the dispute
 2. threaten(borvia, alden)                borvia escalates: hostile,
                                           channels close
 3. mobilize(alden, borvia)                alden arms: 8->7
 4. strike(alden, borvia, borvia-pop)      alden strikes at range: legal
                                           as a SURPRISE attack — borvia
                                           never mobilized — alden 7->5,
                                           borvia 5->3, and the war sows
                                           discontent in borvia
 5. back-ally(cedra, borvia, alden)        cedra sides with its warring
                                           ally: hostile toward borvia
 6. protest(borvia-pop, borvia)            borvia's streets fill
 7. impose-sanctions(cedra, borvia,        cedra's package is legal ONLY
                     borvia-pop)           because war attrition dragged
                                           borvia into little cedra's
                                           weight class — 3 + 2 > 3
                                           passes where 3 + 2 > 5 had
                                           failed — borvia 3->2, cedra
                                           3->2
 8. mobilize(cedra, borvia)                cedra arms: 2->1
 9. provide-aid(alden, cedra)              the patron tops up its
                                           mobilized ally: alden 5->4,
                                           cedra 1->2
10. crackdown(borvia, borvia-pop)          borvia represses the unrest

=> in-conflict(alden, borvia); hostile(borvia, cedra);
   sanctions(cedra, borvia); aid(alden, cedra);
   mobilized(alden); mobilized(cedra); repressed(borvia-pop, borvia);
   economy(alden): 8 -> 4; economy(borvia): 5 -> 2; economy(cedra): 3 -> 2
```

Every theoretical ingredient is visible. The strands chain across levels:
the strike sows discontent, the discontent becomes protest, the protest
ends in repression — a war abroad turning into a police state at home in
three causal steps. The strike fires through the surprise branch of the
deterrence gate (borvia never mobilized), and the capacity gate does
work you can point at: cedra's sanctions package, which the gate would
have refused against pre-war borvia (3 + 2 > 5 fails), becomes legal at
step 7 exactly because two rungs of war attrition dragged borvia into
little cedra's weight class (3 + 2 > 3). The alliance
strand activates politically (`back-ally`), the patronage tap opens for
the mobilized receiver, and the war lands with borvia at 2 — below the
attack floor, sanctioned, and repressing its own population: a future
whose next tick has almost no moves left. No step is filler (each leaves
a mark), and the future's behaviour class — its final dyad-status vector
plus arcs — is guaranteed to differ from every other future in the set.

## 8. Deliberate design decisions

- **Final-state diversity first, decisive events second.** The portfolio
  must span *outcomes*; but pure final-state diversity let two futures tell
  the identical story (same invasion, same crackdown) while differing in an
  incidental dyad. The `EventArcs` dimension adds exactly the
  reader-salient path facts — who fought whom, how domestic crises
  resolved — and nothing else; step ordering and incidental diplomacy
  remain deliberately outside the signature.
- **Symmetric dyads.** Backed by the domain invariant (§3); halves the
  tracked vector and matches how relation-level data (e.g. GDELT-derived
  statuses) is naturally symmetric.
- **Shaping via constraint-only dimensions**, never by weakening the
  diversity semantics: plausibility and readability constraints live in
  `ScenarioShape`; what counts as "different" lives only in `StatesStatus`.
- **Dependence as a static trait, not a fluent.** The v7 fix for the
  economic track's missing direction: `(dependent ?a ?b)` is curated and
  static, so it costs the behaviour space nothing — no new tracked
  fluents, no class growth — and does its work purely in the sanction
  gates, as action-split cost profiles (the encoding has no conditional
  effects). The facts it buys are pinned in the harness's
  dependence-asymmetry section (a dominant partner strangles a dependent
  alone; sanctioning your supplier costs you more than them; the premium
  prices only the severing). Issue-area granularity (energy, technology,
  finance) is a deliberate *non-goal* at this altitude: the strata never
  read which sector decoupled, so splitting the tie would triple the
  editorial tables and multiply behaviour classes with reader-invisible
  distinctions — the same reasoning that keeps step ordering out of the
  arc signature.
- **Sanction initiation weight-gated, retaliation free.** A bare weight
  gate was rejected: counter-sanctions from below are real answered
  behaviour (Russia's 2014 counter-embargo), and a hard gate would also
  have silently killed every mutual sanction *exchange* between unequal
  countries. So the capacity gate (§3) carries a `(sanctions ?t ?s)`
  escape hatch — the weaker side may always answer in kind, it just
  cannot start the squeeze. The gate reads the already-calibrated
  economy ladder rather than a new curated "sanctioning power" table:
  one fewer editorial knob, and the harness's orderings keep it honest.
- **Real-data grounding** (`gdelt_grounding.py`, live): the initial state
  is derived from the GDELT event stream — dyad relations from mean
  Goldstein scores and conflict-class shares, open channels (`talks`) from
  the consult-event share on tense-or-worse dyads, domestic discontent
  from protest volume as a share of a country's total event volume (an
  absolute count only ever flags the country with the loudest media) —
  plus curated tables for what the event stream cannot give (adjacency,
  alliances, standing sanctions regimes, major-power reach, revisionism,
  war-capability economies from a 2:1 military-expenditure:GDP log
  blend), and `mobilized` for countries already at war. Futures then
  start from the world as reported, and the strata acquire real meanings:
  `war` = the war endures or spreads, `crisis` = armed truce, `calm` = a
  peace process. Grounding the model in real relations also *corrected*
  it twice: mediation originally required a neutral broker, but no real
  country is neutral toward Russia — so mediation now admits trade-partner
  brokers (which makes China the natural RUS–UKR mediator); and backing an
  ally originally required neutrality toward the aggressor, which would
  have kept the USA out of a war on its own ally — so it now fires from
  tense standing too, and the military entry is its own action
  (`join-war`), so an ally already hostile with the aggressor is not
  locked out of the war either. Toy problems hide such gates; real
  initial states exercise them.

## 9. Limitations and directions

- **Coarsely calibrated economics.** The ladder is seeded from a 2:1
  military-expenditure:GDP log blend (`gdelt_grounding.py`) and the gate
  constants are tuned against the stylized-facts harness
  (`tests/test_calibration.py`): deterrence orderings, war endurance,
  patronage and sanction pain, asserted as reachability facts — all
  currently green (the 2026-07 retune cleared the original three
  miscalibrations: the GDP-only ladder, the at-parity self-defeat of
  mobilizing, and −2 sanction packages). Still coarse by construction:
  a point reads as "one more costly move affordable", not dollars; the
  milex table is curated (PRK is an estimate, UKR's entry is the
  domestically-funded share since foreign-funded spending is patronage
  the domain models explicitly); the costs are hand-set to make the
  facts hold; and the horizon has no timescale. The harness pins
  orderings, not units — retune against it, not by eye. Economies can
  also go negative under sustained offensives — read as collapse, not a
  bug.
- **Flip-flop arcs, damped.** State-changing but repetitive cycles
  (demand → negotiate → demand) used to pad calm futures. A hard "no dyad
  revisits a level it left" constraint would also kill genuine
  escalate–ceasefire–re-escalate arcs, so the damping is a *soft* penalty
  in the plausibility layer (`fbi_ext.py`): each re-entry into a level
  the dyad already held costs 1. Within a behaviour class the acyclic
  representative wins; a class whose arc signature demands a flare-up
  (attack after a ceasefire) pays the point and still gets its future.
  The harness asserts the effect at generation level
  (`test_calm_futures_are_not_padded_with_flip_flops`).
- **A coarse economic track, direction fixed.** v6 split relations into
  the security ladder and one boolean trade tie; v7 gave the tie
  *direction*: the curated `(dependent ?a ?b)` trait prices who needs
  whom more into the severing event (leverage vs self-harm, §3), with
  the facts pinned in the harness. Still missing is *intensity*:
  severing a deep tie (USA–CHN) is one move like any other, so partial
  vs full decoupling are not distinct behaviour classes. The candidate
  fix — a second tie level, `integrated`, downgraded before severed —
  costs a tracked fluent per dyad in the signature; adopt it only if
  backtests show realized partial-decoupling moves the portfolio cannot
  represent (per-dyad move coverage, `src/backtest.py`). The
  `DEPENDENT` and `TRADE_PARTNERS` tables are editorial, like the other
  trait tables; issue areas beyond trade are a non-goal by design (§8).
- **Validation is empirical now, not aspirational.** `src/backtest.py`
  grounds at a historical date T, generates, regrounds at T+Δ and scores
  the portfolio against the realized world — ensemble verification:
  realized delta stratum, ladder distance to the nearest future, skill
  against the persistence baseline, per-dyad move coverage, and
  indicator firing — the realized interval is scanned for each future's
  leading-indicator event class (§6), asking whether the nearest
  future's tripwire actually tripped and whether the portfolio's
  indicators discriminate at all (all of them firing every window means
  they are too generic). Open questions it exists to answer: what Δ the
  horizon corresponds to (sweep 14/30/60), and whether the portfolio's
  spread beats "nothing changes" across many windows rather than one.
