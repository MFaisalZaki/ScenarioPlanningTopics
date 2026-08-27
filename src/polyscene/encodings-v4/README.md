# The Polyscene Encodings, v4

A rework that starts over from the **bare minimum**: where v2 and v3
grew by accretion, v4 begins with only the HARD requirements a
scenario must satisfy, and everything else waits outside until it is
deliberately re-admitted.

The engine reads its layer from `ScenarioEngine.ENCODINGS_DIR`, so
selecting v4 is a one-line subclass, no engine edits:

```python
class V4Engine(ScenarioEngine):
    ENCODINGS_DIR = os.path.join(ScenarioEngine.HERE, 'encodings-v4')
```

## What a scenario MUST have

Four files, and every constraint in them is an integrity constraint —
a telling that violates one is not a scenario at all:

| file | hard requirement |
|---|---|
| `runtime.lp` | the mandatory `#script` block: `@base` (reification cannot ground without it), the `@q`/`@pddl` spelling bridges, the standalone-dump `main` |
| `reification.lp` | the vocabulary (event1..event4, told/4, eventName, involved, actor, holds1/holds2) and the **arity canary**: a beat the schema cannot unpack fails loudly instead of escaping judgment |
| `scenario-core.lp` | a complete initial state (closed-world completion); **at most one beat per step** (the pacing choice that replaces the planner rule the driver strips); **no vacuous beats** (a beat must move the world); **silence is absorbing** (one telling, not fragments); **minimum length** (`min_len`, capped by the horizon); **the fence** (no beat past the queried horizon); the **numeric scale** (deltas saturate at the topic's declared `numBound/3`) |
| `interface.lp` | the trimmed seam: `numBound/3` is the one topic-supplied declaration the core reads; the read-backs the core derives are documented and `#defined` |

`tuning.lp` carries the one constant the core reads (`min_len`).

## The driving-forces layer (`driving-forces.lp`)

The first layer re-admitted on top of the kernel, inherited from the
scenario planning literature's central move (Wack; Schwartz, *The Art
of the Long View*; van der Heijden; Schoemaker): rank the driving
forces behind the focal question by **impact × uncertainty**, and let
the two surviving classes shape the scenario set. Both classes are
hard conditions, so they belong in a hard-requirements baseline, and
both arrive as **data** — per-run facts, inert when absent, LOUD
(UNSAT) when mis-spelled:

| literature concept | instrument | constraint |
|---|---|---|
| predetermined element (numeric trend) — Wack's "rain that has already fallen in the mountains" | `trend(V, up\|down)` | V closes strictly above/below its opening value, in every telling |
| predetermined element (event in the pipeline) | `inevitable(C)`, `inevitableOn(C,S,T)` | some C-class beat is told somewhere in the window; the *when* stays the solver's |
| critical uncertainty, resolved to one outcome | `endState(V, true\|false)`, `endStateAtLeast/2`, `endStateAtMost/2` | the telling closes in that outcome — one run per outcome generates the classic contrasting set (the 2×2 matrix is two end states crossed) |

## The plausibility layer (`world.lp`, `plausibility.lp`, `budget.lp`)

Of the scenario literature's three quality requirements — plausibility,
internal consistency, relevance — this layer models **plausibility**.
The planner guarantees only causal *possibility* (every beat
executes); the plausibility bar — would an informed audience accept
this could happen? — is higher, and it is modeled as a **gate, not a
score**: no probability is attached to anything.

- `plausibility.lp` — the charge side: the six generic implausibility
  families (contact, pacing, repetition, motivation, selfinterest,
  novelty), each charge a reified `implausibility/4` tuple on the
  shared bus. Taken whole from v3.
- `budget.lp` — the admitting side: charges summed per domain-declared
  pool (`inPool`/`poolCap`), hard-capped; families never trade off
  across pools. Plus the canary (`unpooledFamily/1`, hard under
  `-c strict_pools=1`) and this layer's one preference, the
  ordinariness tiebreak (`tier_polish`), with the `stress` /
  `polish_sign` wild-card knobs.
- `world.lp` — the projection and shapes the plausibility layer reads, **trimmed**
  to what now has a reader: the ladders, tie/stance/capacity
  projection, `directed/4`, contact memory, coercive beats, stance
  motion, the live-pressure ledger. Dropped with their still-absent
  readers: campaign, warmBeat, the settlement-closure predicates,
  pressed, the derived stakes, brokered (drivers/patterns) and
  resourceOf (chain) — each returns with its layer.

A topic drives the layer entirely through data: the intensity/sign
ladder, the world tables, rarity rows, gate weights, and its pool map.
A topic that declares none of it gets no charges and no gate — the
kernel behavior, unchanged.

## The consistency and relevance layers (`consistency.lp`, `relevance.lp`, `chain.lp`)

The literature's other two quality requirements, completing the
triple. Both are hard requirements with escape valves, and both ride
the causal chain, so `chain.lp` returns **mechanism-only**
(`supports`/`grounded`/`chainEdge`; the depth objective stays out
until roles return).

**Internal consistency** (`consistency.lp`) has two halves:

- *Synchronic* — the German school's consistency matrix (von
  Reibnitz, Gausemeier): `incompatible(V1,B1,V2,B2)` and the numeric
  `incompatibleAtLeast(V1,K1,V2,K2)`, declared as data, checked at
  **every** state including t=0 (an inconsistent initial state is a
  world-model finding, delivered as UNSAT). Well-formedness is
  enforced loudly, and the matrix cross-checks the analyst's other
  declarations for free — an end state or trend contradicting a declared
  incompatibility is UNSAT before any story is told.
- *Diachronic* — causal connectedness (van der Heijden's cause–effect
  logic; Aristotle's anti-episodic charge): every beat past the
  opener must be **grounded** in the chain. `-c connected=1` (default)
  makes it hard; `-c connected=0` falls back to the v3 `episodic`
  charge in the `continuity` family (pool it like any other) — for
  domains whose support edges the chain cannot yet see.

**Relevance** (`relevance.lp`): the focal question as data —
`focal(V)`, the compiled variables the exercise is about. Declared,
it switches on the **floor**: some beat must write some focal variable (a
story where the feared thing rises then subsides still counts).
`-c relevance_strict=1` adds the strict form: every told beat must
lie in the backward chain-closure from the focal-writing beats — no
irrelevant subplots; v3's signpost closure with membership made
mandatory. Off by default, since it inherits the chain's known blind
spots. Relevance is deliberately a constraint, not an objective: an
optimizer preference cannot *guarantee* the story bears on the
question.

## The environment layer (`environment.lp`)

The world's own motion. Until this layer, every state change rode a
beat — but the literature's driving forces are substantially
*exogenous*: economies drift, elections arrive on schedule, attrition
accumulates whether or not anyone acts. The doctrine split:
**driving-forces.lp is the analyst's claims about the future** (constraints,
loud); **environment.lp is the world model of autonomous change**
(mechanism, quiet, judged by nothing — nothing chose). A
predetermined element is then typically both: a drift row (the
mechanism) and a trend row (the analyst's check that it plays out).

Declared as data — `drift(V,D,P)`, `driftWhile(V,D,P,W)`,
`scheduledEvent(E,TT)` + `eventSets`/`eventAdds` — and usable by two
authors: the topic's standing dynamics, or the analyst's injected
per-run shock (the wild card as an *event*). Semantics: the beat wins
any same-step write conflict (agency over momentum); the world does
not pause when the telling stops (the close includes trailing drift);
exogenous change writes through `caused/3`, so inertia, `numval`,
`numBound` saturation and chain grounding all work unedited. The
`worldMoved/2` read-back lets three layers subtract the world's motion
from the story's: a beat cannot hide its vacuity behind a drift tick
(scenario-core), an actor is not charged an own-goal for drift
(plausibility.lp), and drift on a focal variable does not satisfy the relevance
floor (a number drifting with no beat about it is a world with no
story).

## The perception layer (`perception.lp`)

Actors' beliefs — Wack's "gentle art of reperceiving," van der
Heijden's mental models, Jervis's misperception, war-gaming's hidden
information — as a **sparse divergence ledger**: in a told scenario,
seeing is believing, so belief equals truth by default and the engine
represents only the divergences (`misperception(A,V,B,t)`). Born by
analyst declaration (`believes(A,V,B)`, loud on mis-spelling) or by an
unseen covert change (`covertClass(C)`; default sight is the beat's
initiator only, `sees/2` an open bus for detection and briefings).
Dies by observation — a public change is common knowledge, a witnessed
covert change informs the witness, and contact with reality corrects —
and the correction moment is machine-marked: `surprised(A,t)`, the
beat where A's world-model broke. A change that makes a false belief
accidentally right ends it silently (lucky is not informed).

One charge, one new family (`knowledge`, pool it like any other):
`unknowable(N,S)` at `w_unknowable` — the beat's precondition holds in
truth but its actor believed otherwise about a variable it reads. A
charge, not a hard constraint (a misperceiving actor can stumble into
the right move), and generative in reverse: the solver steers
misperceiving actors into beats consistent with their false beliefs,
so a declared blind spot makes the actor behave believably wrong.
Round-1 limits, deliberate: booleans only; no nested beliefs; no
deception classes; the driver menu still reads the true world.

## The strategy layer (`strategy.lp`)

Wind-tunnelling completed: the scripted moves return under plain
names — `commit/commitOn` (the pinned move), `refrain/refrainOn` (the
forsworn one), `sitsOut` (the benched actor) — and the half
war-gaming actually needs is new: a strategy as a **standing
policy**, in deterrence vocabulary. `redLine(P,C,S,T)` names the
trigger; `response(P,C,X,Y,K)` the answer its crossing demands,
within K beats. Every telling that crosses the line must contain the
response (hard — a telling where the strategy does not respond is
not testing that strategy); a crossing too late to judge is waived;
a policy conflicting with a refrain or with the world is UNSAT, and
that verdict is the finding. `crossed(P,TT)` is the read-back: the
tunnel's report carries its triggers. Self-knowledge also landed in
perception.lp this round: an agent never spontaneously misperceives
a variable it *owns* (first-argument position — you know your own
posture; covert hostility *toward* you, or covertly planted unrest
in your streets, is exactly what you miss until it manifests).
Declared denial via `believes/3` is still honored, and `covertNow/1`
is exposed so topics can exempt covert beats from answerability
expectations.

What the literature has that is **deliberately not inherited here**:

- **Driving forces as standing pressures** (the STEEP/PESTLE forces
  pushing actors' behaviour): in this machinery those are `motive/3`
  rows and driver citations. With `drivers.lp` re-admitted the
  beat-level half now exists (the bus and the generic menu); the
  consequence-side reader of `motive/3` (the stakes objective) is
  still out. The force *classification* (this file) remains separable
  from the force *dynamics*.
- **Automated contrast across a scenario set** (the spread): v3's
  `features.lp` + `spreadAxis` + ban-and-re-solve. Until it is
  re-admitted, the set is generated deductively — one run per end-state
  outcome — instead of inductively.
- **Godet's probabilistic cross-impact (SMIC)**: off-doctrine — this
  engine attaches no probability to what it tells; plausibility is a gate,
  not a score.

## What was removed, and why

Everything that judges, prefers, or reads out rather than *requires* —
each is soft (weights, objectives, charges against a budget) or opt-in
in v3 already, so none is a hard requirement of scenariohood:

| v3 file | what it was | why it is out of the minimum |
|---|---|---|
| `world.lp` | table-driven world projection + shared shapes | **re-admitted** (trimmed) with the plausibility layer — see below |
| `plausibility.lp` | the implausibility families (bolt, ladder_jump, retold, ...) | **re-admitted** as the plausibility layer — see below |
| `budget.lp` | the pool caps + ordinariness tiebreak | **re-admitted** as the plausibility layer — see below |
| `chain.lp` | the causal chain + the episodic charge | **re-admitted** mechanism-only with the consistency layer — see below |
| `roles.lp` | protagonist depth, exchange objectives, role tickets | objectives; the tickets are hard only once roles are declared |
| `consequence.lp` | stakes / breadth / cast objectives | pure optimization |
| `abduction.lp` | the premise-positing license | an opt-in mechanism |
| `drivers.lp` | the driver bus + generic driver menu | **re-admitted** whole: the beat-level *why* — the driver/5 bus fans one write into `driven/3` (gate), `drivenBy/2` (ledger) and `chainEdge/2` (chain); the generic menu stays opt-in behind `enable(drivers)`. world.lp regained its readers (warmBeat, quarrelClosed, the stakes, brokered) |
| `patterns.lp` | sequence templates + coherence/dynamics packs | opt-in packs |
| `foresight.lp` | anchors, pins, signposts | the analyst's opt-in instruments (the anchor family returns in `driving-forces.lp` as `endState`, re-read as uncertainty resolution; pins and signposts wait) |
| `features.lp` | the diversity fingerprint | pure read-out |

Removal here means removal from the **baseline**, not a verdict that
the layer is worthless: the v3 sources remain in `../encodings-v3/`,
and any layer that earns its place comes back in a later v4 commit —
its `#defined` seams were designed for exactly that subset loading.

## What the minimum yields

With only these files, the engine tells *sound, well-formed* stories:
every beat executes (the planner's own semantics), the telling is one
contiguous run of 1-beat steps of at least `min_len` beats ending by
the queried horizon, every beat changes the world, and numbers respect
their declared scales. The kernel itself carries no optimization
vector — the honest baseline to measure every re-added layer against.
(With the plausibility layer loaded, the one objective so far is its
ordinariness tiebreak: among admissible tellings, the least
implausible.)
