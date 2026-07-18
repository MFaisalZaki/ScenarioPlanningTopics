# The outcome encoding

Nine files, one job: turn a compiled planning task into a generator
of **the single most plausible story** of a time window — one
news-style event per beat, causally connected, priced against what
the news actually reported. One file per rule group, always loaded
together; every optional group is inert without its enabling fact,
and `defaults.lp` supplies the standing facts, so the shipped
generator asks the full question with no flags:

| File | Job | Enabled by |
|---|---|---|
| `defaults.lp` | the standing configuration: elected focal, breadth, all four shapes, the surprise floor — as facts | always |
| `pacing.lp` | the horizon is a window, not a quota | always |
| `soundness.lp` | one connected plot; landmarks; closed-world falsity | always |
| `plausibility.lp` | the record prices every beat; the `#minimize` | `observed/4` counts (+ `quietCost`) |
| `report.lp` | net changes at the window's close, `#show`n | `hasReport` (any asker) |
| `focal.lp` | the "what about X?" question; justification machinery | `focalCountry` / `electFocal` |
| `outcome-pricing.lp` | weekly outcome priced by measured transitions | `ladderCount`/`tieCount` counts |
| `shapes.lp` | narrative constraints: escalation, crisis diplomacy, multi-theater, plot | `shape/1` facts |
| `utility.lp` | rational actors: self-harm priced, winners-and-losers ledger | `defaultWeight`/`countryWeight` facts |

([`walkthrough.md`](walkthrough.md) takes one toy solve apart rule
batch by rule batch — what each file carved, derived, priced or
chose, with the staircase of optima as batches are added.)

The wider pipeline:

1. **Read the news.** Real, machine-coded news events are downloaded
   from the GDELT database (`src/gdelt_grounding.py`).
2. **Set the board.** Those events are distilled into the opening state
   of a simplified world model whose action vocabulary (threaten,
   negotiate, impose sanctions, attack, cease fire, …) is based on
   CAMEO, a standard taxonomy for coding political events. The live
   model is `src/cameo-v14/` (earlier versions stay frozen alongside).
3. **Solve.** The clingo solver fills the window subject to the rules
   in these encodings and returns the optimal model — the most
   plausible sound story the world model admits
   (`src/cameo_scenario_generator.py`, narrated by `src/scenario.py`).
   Before solving, `main.py` dumps the complete program to
   `sandbox/<date>.lp` — directly runnable (`clingo sandbox/<date>.lp`):
   a `#const horizon` line plus `soundness.lp`'s `#script main`
   reproduce the multi-shot solve standalone.

## How the encoding works

The driver compiles the PDDL task into plain facts: every world fact
becomes a term `variable(("hostile", "russia", "ukraine"))`, every
ground action an `action(...)` term carrying its preconditions and
effects. On top of those, a small vocabulary tells the story:

- `occurs(A, t)` — event `A` happens at beat `t`. This is the one
  genuine *choice* the solver makes; everything else follows.
- `holds(V, Val, t)` — what is true after beat `t`. Beat 0 is the
  opening state; a **closed-world rule** in `soundness.lp` makes every
  boolean fact not true at the opening explicitly false, so
  "provided nothing …" preconditions work. (The ASPPlanner package
  leaves negative preconditions "on the runtime path"; this rule IS
  that path.)
- `caused(V, Val, t)` — what the beat-`t` event wrote. The rules read
  writes, not just states: "who did what" matters to soundness.

The program is split into clingo parts: `base` (vocabulary and the
opening state), `step(t)` (grounded once per beat), and `check(t)`
(end-of-window questions, gated on the external `query(t)`). Rules are
grouped by job; every optional group is **inert unless its enabling
fact is present**, so features cost nothing when unused.

### `pacing.lp` — the horizon is a window, not a quota

At most one event per beat (`{occurs(A,t) : action(A)} 1.` — the base
encoding's exactly-one rule is filtered out by the driver); a beat
with no event ends the story, a stop is a commitment (no picking back
up after a pause), and the empty story is not a scenario. Fewer beats
multiply fewer probabilities, so the most plausible outcome often
settles early — unless quiet is priced (below).

### `soundness.lp` — the story is one connected plot

Encoded as constraints on `occurs`/`caused` chains:

- **Connectivity**: every event after the first involves an actor
  already in the cast, or reads a fact an earlier event wrote.
- **Forward motion**: every beat changes the world (a no-op is not a
  beat), and no beat erases *everything* its predecessor did —
  reversals need an intervening beat.
- **Narrative repetition**: no beat repeats its predecessor, and no
  identical event is told more than twice per story — repetition is
  padding, not plot.
- **Endings**: a story that stops early must stop on a *landmark* (a
  stabilizing move or a punchline — ceasefire, attack, a treaty, a
  government falling …); an open thread at the horizon is a
  legitimate cliffhanger. No story ends mid-protest. Under
  justification (a focal question or `shape("plot")`) the goal
  defines done instead, and any justified beat may end the story.

### `plausibility.lp` — the news record prices every beat

The observed event record enters as RAW COUNT facts (`observed/4`,
dumped by the driver straight from `task.event_record`), and the
encoding derives the integer *surprise* weights itself: `eventCost/4`
is −100·log10 of each event class's smoothed share on each acting
pair, computed by the embedded `@surprise` helper; `observable/3` +
`mutualEvent/1` (dumped from `CAMEOScenarioGenerator.OBSERVABLE`) say
which pair the feed scores each action on. The solver **minimizes
total surprise**, so the optimal model's cost *is* the story's
log-likelihood (probability = 10^(−cost/100)) — nothing computes it
in Python. A `surpriseMax` floor (`defaults.lp`) prunes single beats
wildly against the record. Opt-in, `quietCost/1` prices each beat the
story leaves quiet: stopping early is no longer free, and the
probability reads P(events) · P(quiet rest of window). Further
embedded helpers live in `soundness.lp`: `@base` folds compiled
action-variant names (`name_0`, `name_1` from or-preconditions) back
to the lifted names the weight table uses, and `@q`/`@pddl` spell the
dash↔underscore boundary — the driver dumps task-vocabulary values
wrapped in `@q`, and the shown report vocabulary goes back out
through `@pddl`, so the spelling never leaks into Python.

### `outcome-pricing.lp` (opt-in) — the weekly outcome outranks the telling

With `ladderCount/3`/`tieCount/3` facts (raw week-over-week dyad-state
transition counts, estimated by `GdeltGrounder.transitions`; the
smoothed `transitionCost`/`tieChangeCost` weights are derived in the
encoding), every dyad's *net weekly outcome* — its
ladder transition, persistence included, and each symmetric tie
kept/lost/gained/none — is priced and minimized at a priority **above**
the beat-level surprise: first the most probable weekly outcome the
world model can realize, then the most plausible telling of it. The
reported probability becomes the weekly outcome's.

### `shapes.lp` — narrative constraints, composable

Each `shape/1` fact carves which stories are admissible; all four are
standing defaults (`defaults.lp`), the objectives still pick the most
plausible telling *within* the shape, and multiple shapes conjoin:

- `escalation` — tension only rises, and somewhere it actually rose.
- `crisis_diplomacy` — an escalation is answered on its own dyad:
  talks open there later, or the pair steps back down.
- `multi_theater` — two beats whose scored pairs share no participant.
- `plot` — the story is ONE plot: every beat's surviving write is part
  of what the week ends up changing, or feeds a later justified beat
  through a causal link (the focal justification with the goal
  generalized to all net changes).

A shape the encoding does not know admits no story at all rather than
silently unconstraining.

### `focal.lp` — the "what about X?" question

A `focalCountry/1` fact demands that the story leave the focal
country's standing changed at the end. A named `focalCountry` fact
(e.g. added to `defaults.lp`) satisfies the election's exactly-one
choice, but by default the `electFocal` fact (`defaults.lp`) stands:
the fact becomes a solver *choice* — exactly one country is elected focal, and
since the objectives minimize surprise over that choice too, the
elected country is the one whose standing most plausibly changes this
window. Either way the story must leave that standing changed — a security-ladder shift, or a
tie gained or lost, net of reversals. Focal stories are also
**justified**: every beat writes part of the answer or feeds a later
justified beat through a causal link — relevance is structural, not
priced, so a beat the record makes nearly free is still out if
nothing needs it. `maximizeLadderShifts` (also a standing
default) adds a top-priority breadth objective: shift the focal
ladder with as many countries as possible, then let the lower levels
pick the telling.

### `utility.lp` (opt-in) — rational actors

Every country gets a utility: a weighted sum over what the world
state says about it, recomputed at every beat. A beat that leaves its
own **initiator** worse off is priced in proportion to the loss —
at the same objective level as event surprise, in the same units —
so self-harm is surprising, never forbidden. The
initiator is the event's first parameter (the same convention the
news pricing uses; population moves like protests have no country
initiator and carry no rationality price). The report gains a
winners-and-losers ledger (`utilityShift/2`): each country's net
utility change over the story.

The weights arrive as `defaultWeight("feature", W)` (the pooled
profile) and `countryWeight(Country, "feature", W)` (per-country
overrides) facts, merged in the encoding into each country's profile.
Each feature is something the encoding *counts* in the state; the
weight says what one unit of it is worth to that country (positive =
wants more of it, negative = wants less):

| Feature | What it counts | One unit is |
|---|---|---|
| `economy` | the country's `economy` fluent | one point of national capacity |
| `partners` | standing trade ties | one trade partnership |
| `allied` | alliances | one ally |
| `tense_dyad` | dyads the country sits in at *tense* | one standoff at that level (weight these negative) |
| `hostile_dyad` | …at *hostile* | 〃 |
| `war_dyad` | …at *in-conflict* | one war it is party to |
| `sanctioned` | sanctions regimes imposed **on** it | one regime it is under |
| `threatened` | force postures aimed **at** it (`mobilized B→C`, cameo-v10+) | one front pointed at it |
| `unrest` | its active street states — discontent, protesting and uprising each count one, so deeper unrest counts more | one active unrest state |
| `rival_economy` | each point of economy held by countries it is hostile-or-worse with | one point of a rival's strength — weight it **negative**: the rival's strength is your loss, so grinding it down is your gain. This single term is what makes coercion (sanctions, war) *instrumentally rational* rather than pure self-harm |

A weight naming any other feature admits no story at all (the
`knownFeature` guard) rather than silently pricing nothing.

Where the weights come from: `main.py --utilities` flows unchanged
into `GdeltGrounder.ground(utilities=...)`, which attaches the record
to the task. `auto` (the default) fits it from observed GDELT
behavior — revealed preference, `GdeltGrounder.utilities`, cached per
window key — in surprise-calibrated units; a FILE is a JSON of
`{"default": {feature: weight},
"COUNTRY": overrides}` (see `src/utilities-example.json`); `off`
disables the layer.

Two honest caveats: with utilities on, the reported probability
decodes surprise *plus* irrationality — a conviction score,
no longer a pure likelihood. And rationality here is myopic
(per-beat deltas): an arc that sacrifices now to win later pays a
small surcharge at the sacrifice.

### `report.lp` — where the world stands when the window closes

Gated on `reportChanges` (implied by a focal question, any shape, or
outcome pricing; also requestable alone), the encoding derives and
`#show`s the net changes as `change/N` atoms (first argument: the
kind) the driver reads back — already respelled to the task's dashes
(`@pddl`, `soundness.lp`), so the driver takes the strings verbatim:

- `change("shift", A, B, From, To)` — each dyad's ladder move
  (neutral / tense / hostile / in-conflict).
- `change("gained"|"lost", R, A, B)` — ties forged or cut: `partners`,
  `talks`, `allied` (symmetric), `sanctions`, `aid`, `mobilized`
  (directed).
- `change("dom-gained"|"dom-lost", S, G)` — per-country street
  states: discontent, protesting, repressed, uprising, reformed.

These are pure derivation rules — requesting the report never changes
which story is optimal.

## The objective stack

When several objectives are active they stack by priority; each level
is decided before the next is consulted:

| Priority | Objective | Enabled by |
|---|---|---|
| 2 | breadth: focal ladder shifted with as many countries as possible | `maximizeLadderShifts` (a standing default) |
| 1 | the weekly outcome's probability | `ladderCount/3` facts |
| 0 | the telling's beat-level surprise (+ priced quiet) | always |

## Options → facts → effect

Every knob reaches the encoding as facts — the standing question
(elected focal, breadth, all four shapes) as `defaults.lp`'s own
facts, everything task-dependent emitted by the driver
(`CAMEOScenarioGenerator._facts`); the table maps `main.py` flags to
what actually changes in the solve.

| CLI option | Fact(s) emitted | Effect |
|---|---|---|
| `--gdelt C1 C2 …` | the task itself + `observed/4` counts (+ the `observable/3` table) | grounds the world from GDELT for these countries and prices every beat against the observed record |
| `--as-of DATE` | (shapes the record) | anchor the window historically — reproducible from the cache |
| `--horizon N` | grounding of `step(1..N)` | the window length in beats (a maximum, not a quota) |
| `--budget S` | — | anytime cap: the best story found in S seconds stands in if optimality is not proven |
| *(API only)* `task.quiet_cost` | `quietCost(W)` | each quiet beat costs W surprise; busy windows extend the story (a concluded pricing experiment) |
| *(default, `defaults.lp`)* | `electFocal`, `maximizeLadderShifts`, `shape/1` ×4, `surpriseMax(300)` | every run elects the focal ("whose position most plausibly moves this window?"), breadth outranks plausibility, all four shapes hold, and the surprise floor stands; edit `defaults.lp` to change the standing question |
| *(API only)* `task.transition_record` | `ladderCount/3`, `tieCount/3` | outcome pricing on (the persistence-heavy forecast mode, parked): reported probability becomes the weekly outcome's; report on. `GdeltGrounder.transitions` estimates the record |
| `--utilities auto` (default) / `FILE` / `off` | `defaultWeight/2`, `countryWeight/3` | rational-actor pricing: initiator self-harm costs surprise, the report gains the winners-and-losers ledger, probability becomes a conviction score. `auto` fits the weights from recent GDELT behavior (revealed preference; estimated once per window key and cached), already in surprise units |
| `--domain PATH` | (changes the compiled task) | which world model tells the story (default: the live cameo version) |
| *(API only)* `task.report_changes` | `reportChanges` | the end-of-story report alone, constraint-free — for reading open-ended stories |

## References

- Schrodt, P. A. (2012). *CAMEO: Conflict and Mediation Event
  Observations — Event and Actor Codebook.* Pennsylvania State
  University. — the event taxonomy the action vocabulary is modelled on.
- Leetaru, K., & Schrodt, P. A. (2013). "GDELT: Global Data on Events,
  Location, and Tone, 1979–2012." ISA Annual Convention. Data at
  <https://www.gdeltproject.org>.
- Goldstein, J. S. (1992). "A Conflict–Cooperation Scale for WEIS Events
  Data." *Journal of Conflict Resolution*, 36(2), 369–385.
- Walt, S. M. (1987). *The Origins of Alliances.* Cornell University
  Press. — balancing and bandwagoning, the two realignment behaviours
  behind cameo-v11's `form-alliance` and `defect-to`.
- Gebser, M., Kaminski, R., Kaufmann, B., & Schaub, T. (2019).
  "Multi-shot ASP Solving with clingo." *Theory and Practice of Logic
  Programming*, 19(1), 27–82. Tooling at <https://potassco.org>.
- Abdelwahed, M. F., et al. *Behaviour Planning: A Toolkit for Diverse
  Planning.* — the diverse-planning framework this project builds on;
  the multi-scenario machinery (question election, behaviour classes,
  outlook) lives in the sibling `fbi-approach/` project.
