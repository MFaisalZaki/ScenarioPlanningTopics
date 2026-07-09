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

## 3. The world model (`cameo-v4/domain.pddl`)

The domain is a simplified geopolitical event model based on the **CAMEO
event ontology** (Conflict and Mediation Event Observations — the coding
scheme behind news-derived event datasets such as GDELT/ICEWS). Each action
abstracts a CAMEO top-level category, so a generated timeline reads like a
coded event stream.

**Escalation ladder.** Each pair of countries (dyad) sits at exactly one
relation level:

```
cooperative <- neutral <-> tense <-> hostile <-> in-conflict
```

Escalation walks right (demand, threaten, attack); de-escalation walks left
and requires an open `talks` channel (consult under tension, third-party
mediation under hostility or war; open war cuts talks).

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
| `allied ?a ?b` | may `back-ally`: enter an ongoing war on the ally's side |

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

The domain is deliberately plain STRIPS (negation only on equality): every
consequence is explicit, grounding is cheap, and the SMT encoding stays
simple. Costs, budgets and deterrence (numeric fluents) are deferred until
the structural model is settled.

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

This project uses one signature dimension, by design:

> **`StatesStatus` — final-state diversity.** The behaviour of a future is
> the complete valuation of the four relation predicates (`tense`,
> `cooperative`, `hostile`, `in-conflict`) over every tracked dyad *at the
> final step* — false literals included. Two futures are "the same" iff
> they end in the same dyad-status vector; paths are deliberately ignored.
> Dyads are tracked one direction per pair (`combinations`), which the
> domain's symmetry invariant makes lossless.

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

**Severity stratification** (`main.py`). Behaviour classes are enumerated
in solver-preference order, which skews shallow: with 3 dyads there are far
more "somebody got tense" vectors than war vectors, so small k never
reaches war. Instead of one run of k, generation runs once per **stratum**
— a constraint on the final state:

| Stratum | Final-state constraint |
|---|---|
| `war` | some dyad `in-conflict` |
| `crisis` | some dyad `hostile`, none `in-conflict` |
| `calm` | no dyad `hostile` or `in-conflict` |

The strata partition the space of final-state vectors, and a behaviour
class *is* a final-state vector — so classes from different runs can never
coincide, and the union of the per-stratum results is exactly as diverse as
a single-run result, while guaranteeing coverage from peace to war.

**Outcome reporting.** Each returned plan is re-simulated
(`changed_facts`, `main.py`) and reported with its final-state delta — the
facts that differ from the initial state (one direction per symmetric
relation). A scenario is then a timeline *plus* its consequences, which is
what makes it readable as a story.

## 7. A worked example

One generated `war` future (horizon 10, toy problem: alden a status-quo
major power, borvia a revisionist middle power with a discontented
population, cedra a small state allied to alden):

```
 1. provide-aid(cedra, alden)          cedra invests in its ally
 2. protest(borvia-pop, borvia)        borvia's discontent surfaces
 3. provide-aid(cedra, borvia)         cedra buys goodwill next door
 4. divert(borvia, alden, borvia-pop)  borvia's leader picks a fight abroad
                                       to quiet the streets
 5. consult(borvia, alden)             channels open under tension
 6. negotiate(borvia, alden)           …and the dispute settles: détente
 7. demand(borvia, alden)              borvia re-opens the dispute
 8. threaten(borvia, alden)            escalation
 9. mobilize(borvia, alden)            force posture
10. attack(borvia, alden, alden-pop)   war; invasion sows discontent in alden

=> in-conflict(alden, borvia); cooperative(alden, cedra);
   cooperative(borvia, cedra); mobilized(borvia);
   discontent(alden-pop, alden); aid(cedra, alden); aid(cedra, borvia)
```

Every theoretical ingredient is visible: the domestic strand drives the
international one (2→4), de-escalation machinery makes a *failed détente*
arc possible (5–7), the revisionist gate explains why borvia is the
initiator throughout, the war is mutual, and the invasion's domestic
fallout (`discontent(alden-pop)`) is sitting in the final state as a hook
the next escalation could feed on. No step is filler, and the future's
behaviour class — its final dyad-status vector — is guaranteed to differ
from every other future in the set.

## 8. Deliberate design decisions

- **Final-state diversity, not path diversity.** Two futures that reach the
  same world through different routes count as one scenario. This is a
  conscious choice: the portfolio should span *outcomes*; route variety
  within an outcome is noise at this stage.
- **Symmetric dyads.** Backed by the domain invariant (§3); halves the
  tracked vector and matches how relation-level data (e.g. GDELT-derived
  statuses) is naturally symmetric.
- **Shaping via constraint-only dimensions**, never by weakening the
  diversity semantics: plausibility and readability constraints live in
  `ScenarioShape`; what counts as "different" lives only in `StatesStatus`.
- **Paused strands.** Two components exist but are on hold: (a)
  *rationality labelling* — checking per future whether its final state is
  reachable by mutually-greedy play (an ABM encoding solved under R2
  rationality; last working version at commit `b8bc266`), which would tag
  scenarios RATIONAL/IRRATIONAL instead of filtering them; and (b) *GDELT
  grounding* (`gdelt_grounding.py`) — deriving the initial state from real
  event data so futures start from the actual reported world. Both plug
  back in behind the same interfaces (a labeller consumes `scenarios.json`;
  the grounder emits a problem file, which will need to emit the v4 traits).

## 9. Limitations and directions

- **No costs or deterrence.** Mobilising, sanctioning and fighting are
  free; a mobilised defender deters nothing. The clean fix is numeric
  fluents (economy/capacity budgets) — deferred deliberately.
- **No agency model.** A single solver chooses all countries' moves;
  nothing prevents strategically absurd (as opposed to causally impossible)
  sequences. The trait gates and reciprocity absorb much of this; the
  paused rationality labelling is the principled answer.
- **Flip-flop arcs.** State-changing but repetitive cycles
  (demand → negotiate → demand) can pad calm futures. A "no dyad revisits a
  level it left" constraint would kill them — but also genuine
  escalate–ceasefire–re-escalate arcs, so it stays out for now.
- **Single-track relations.** One ladder per dyad cannot express "cooperate
  on trade while militarily tense"; issue-area strands would need a domain
  extension.
- **Toy scale.** Three countries, horizon 10, ~1.7 s per full run — there
  is ample headroom for more countries, longer horizons, or finer strata
  before solver time becomes a concern.
