# The Polyscene Encodings, Explained Simply

This directory holds the **scenario engine**: a set of clingo (Answer Set Programming) modules that turn a compiled planning task into a *story* — a short sequence of "beats" (events) that is plausible, well-paced, and dramatically shaped. The engine is completely domain-neutral: it never names a specific country, fluent, or action. Everything it knows about the world comes through a declared interface, and a separate **topic file** (e.g. a geopolitics encoding) fills that interface in. Swap the topic file and the whole engine retargets with zero edits.

## The big picture

Think of the engine as three layers:

1. **Generation** — pick at most one action per timestep, subject to basic story hygiene (no vacuous beats, silence is final, minimum length).
2. **Judgment** — charge everything implausible. Each "that wouldn't happen" moment becomes a weighted `implausibility` charge, and the charges must fit inside budgets the domain declares.
3. **Preference** — among the stories that survive judgment, prefer the deepest, most engaged, highest-stakes telling, via a stack of ranked optimization objectives.

The objective stack, from most to least important:

| Priority | What it optimizes | Where |
|----------|-------------------|-------|
| @4 | Chain depth of the protagonist's story (deep plots beat scattered ones) | `roles.lp` |
| @3 | Exchange: two-way engagement between protagonist and antagonists | `roles.lp` |
| @2 | Stakes (actors get what they play for) and cast size | `consequence.lp` |
| @1 | Breadth: how much of the world changed | `consequence.lp` |
| @0 | Parsimony: don't posit a premise unless it's needed | `abduction.lp` |
| @-1 | Ordinariness tiebreak: spend the least implausibility | `budget.lp` |

## The files, one by one

### Core machinery

- **`scenario-core.lp`** — the irreducible core. At most one beat per timestep; every beat must actually change the world (no retelling standing facts as news); once the story goes silent it stays silent; stories have a minimum length (`min_len`, capped by the horizon); and no beat may occur past the queried horizon, where it would escape judgment.

- **`interface.lp`** — the contract between engine and domain, in both directions. The top half lists what a **topic supplies**: who the principals are (`agent`), how coercive each action class is (`actionIntensity`/`actionSign`), standing relations (`tie`), who-did-what-to-whom (`directed`), what actors want (`motive`), plus optional structure (stance ladders, pressure, rarity tables, budget pools). The bottom half lists what the topic **reads back** from the engine (reified events, derived shapes, the posited premise). Everything is `#defined`, so a topic can run against any subset of the engine — missing pieces go quiet instead of crashing.

- **`reification.lp`** — pure vocabulary. Unpacks the planner's raw `occurs/2` and `holds/3` atoms into usable forms: `event1..event4` (event name + arguments), `eventName`, `actor` (the initiator), `involved` (everyone in the beat), and `holds1`/`holds2` (named boolean fluents). Its one constraint is a safety canary: any action the schema can't unpack (arity 0 or 5+) fails loudly rather than silently escaping judgment.

- **`shapes.lp`** — small shared vocabulary several modules need: the intensity ladder's top rung, "these two interacted recently," "this was a serious coercive move," "this is a second serious move on the same pair" (a campaign), and stance movement up or down the domain's relation ladder.

- **`runtime.lp`** — the engine's single Python `#script` block (kept in one file so nothing shadows it). Provides `@base` (folds compiled action-variant names back to their lifted names — mandatory, grounding fails without it), `@q`/`@pddl` (spelling bridges between task vocabulary and encoding vocabulary), and a `main` so a dumped program can be run directly with plain `clingo`.

- **`tuning.lp`** — every `#const` in one flat file: thresholds (minimum length, contact window, what counts as "serious" or "grave") and the weight of each implausibility charge. Override any of them from the command line with `-c name=value`.

### The causal chain

- **`chain.lp`** — tracks which beat *leans on* which earlier beat. A beat is **grounded** when it reads a fact an earlier beat wrote (and nothing overwrote since), or reads a numeric resource an earlier beat moved — except the self-inflicted case, where an actor merely re-reads its own resource after spending it. These mechanical edges, plus narrative edges the topic contributes on the shared `chainEdge` bus, form chains, and `depth/2` measures how deep each chain runs. The module also issues one charge of its own: **episodic** — every beat after the opener that starts a fresh, unconnected thread pays (named after Aristotle's *Poetics*: episodes without probable or necessary sequence).

### Judgment: implausibility and budgets

- **`realism.lp`** — the generic "that wouldn't happen" charges, grouped by family:
  - **contact** — `bolt`: a serious hostile move between strangers (no tie, no recent contact).
  - **pacing** — `ladder_jump`: a maximum-intensity move with no prelude or standing pressure; `bad_faith`: stance stepping down then back up quietly within a short window; `see_saw`: a pair reversing direction more than once across the whole story; `drift_glut`: net stance drift far beyond the historical record's own churn rate.
  - **repetition** — `stutter`: the same action twice in a row; `retold`: the same event class on the same principals anywhere in the telling (including argument-swapped reruns for symmetric classes).
  - **motivation** — `thaw_from_nowhere`: a conciliatory move with no identified driver.
  - **selfinterest** — `kick_when_down`: a grave move against an already-ruined target; `own_goal`: an actor moving the world against its own declared stake.
  - **novelty** — `base_rate`: every event pays its rarity from the domain's table; `unlisted`: classes the table forgot pay a default (never free).

- **`budget.lp`** — the *single reader* of all those charges. The domain sorts families into pools (`inPool`) and caps each pool (`poolCap`); the sum of charges in a pool must not exceed its cap, and pools never trade off against each other. It also runs the bottom-of-stack tiebreak: all else equal, prefer the story that spends the least implausibility.

### Story shape: roles and outcomes

- **`roles.lp`** — the story as a contest. The **protagonist's chain depth is the top objective** (@4): each protagonist beat bids once per rung of its chain, so one deep plot beats several shallow fragments. Every declared **antagonist must actually oppose** — at least one serious, undismissed clash with the protagonist, or the model is thrown out (a bystander is not a role). And the exchange objective (@3) rewards *two-way* conflict: spine beats only score when answered, and each genuinely engaged antagonist is worth extra, so a second contested front beats digging one front deeper.

- **`consequence.lp`** — what the finished world is worth. **Stakes** (@2): score each actor's motives against the closing state. **Cast** (@2): reward each actor who acted in a beat the plot actually runs through. **Breadth** (@1): prefer stories that leave more relations changed, with a bonus for counterparts the protagonist itself moved.

### Extras

- **`abduction.lp`** — the premise-positing license. The domain offers a menu of unobservable premises (`candidatePremise`); the engine may posit **at most one**, minimized at @0 so an idle premise is never stated, and a posited premise must visibly license at least `premise_floor` beats — no ad-hoc assumptions.

- **`features.lp`** — pure read-out, changes nothing about which stories are generated. Emits a `feature(Axis, Value)` fingerprint per telling (story length, class variety, cast size, dyads touched, relation kinds, protagonist, antagonist; topics can add axes). The driver uses it to generate *diverse sets* of scenarios by ban-and-re-solve: pick spread axes, solve, forbid that fingerprint, solve again — each round yields the best story with a *new* fingerprint.

## Conventions worth knowing

- **Multi-shot structure**: rules live in `#program base` (static), `#program step(t)` (per timestep), or `#program check(t)` (whole-story judgment). Whole-story rules are guarded by `query(t)` so they only fire at the horizon actually being judged.
- **Time convention**: state predicates at time `t` describe the world *after* beat `t`; a rule judging beat `t` reads the state it found at `t-1`. `t=0` is the initial state.
- **Shared buses**: `implausibility/4` (many writers, one reader: `budget.lp`) and `chainEdge/2` (engine writes mechanical edges, topic writes narrative edges) are open predicates several files contribute to.
- **Quiet degradation**: because interface predicates are `#defined`, dropping a module or omitting an interface fill silences the rules that read it instead of causing a grounding error. The toy topic (`examples/toy/toy-launch.lp`) shows a minimal full fill.
