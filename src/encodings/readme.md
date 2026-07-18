# The outcome encoding

Ten files, one job: turn a compiled planning task into a generator
of **the single most plausible story** of a time window — one
news-style event per beat, causally connected, priced against what
the news actually reported. One file per rule group, always loaded
together; every optional group is inert without its enabling fact,
and `defaults.lp` supplies the standing facts, so the shipped
generator asks the full question with no flags:

| File | Job | Enabled by |
|---|---|---|
| `grounding.lp` | the opening state itself, derived from the raw news aggregates | `dyadStat/7` (`task.dyad_record`) |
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
   CAMEO, a standard taxonomy for coding political events. The
   distilling verdicts are themselves ASP — `grounding.lp` in this
   directory derives the dynamic opening state from the raw
   aggregates inside the main solve; Python only downloads,
   aggregates and writes the curated traits. The live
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

One unit to hold onto for every example below: **surprise** is
−100·log₁₀(probability). 100 surprise = ten times less likely,
+30 ≈ half as likely, 0 = certain. Costs ADD where probabilities
would multiply, which is why "minimize total surprise" and "maximize
the story's probability" are the same objective.

### `grounding.lp` — the opening state, derived from the news

The driver dumps one window's raw aggregates (`task.dyad_record`) as
integer facts, and pure rules derive the board the story starts
from: the security-ladder level per pair, open channels, earned
partnerships, discontent and war footings — as `initialState/2`
atoms joining the compiled task facts. Every threshold is a rational
comparison cross-multiplied onto raw counts, so no float or `@`-call
appears; the calibration table lives in the file header.

**Example.** A heavy week on one pair enters as one fact — n events,
Goldstein sum ×100, quad-3, quad-4 and consult counts:

```prolog
dyadStat(constant("russia"), constant("ukraine"), 500, -187500, 30, 210, 5).
```

The in-conflict rule asks for a quad-4 share ≥ .30 *and* a mean tone
≤ −1.5, spelled without division:

```prolog
verdict(A, B, "in_conflict") :- stat(A, B, N, G, _, Q4, _),
                                10*Q4 >= 3*N, G <= -150*N.
```

Here `10·210 = 2100 ≥ 3·500 = 1500` (share .42) and
`−187500 ≤ −150·500 = −75000` (mean −3.75): the dyad opens at war —
and `mobilized` follows by one more rule ("whoever is at war is on a
war footing"). A pair with no fact at all opens `"neutral"`.

### `pacing.lp` — the horizon is a window, not a quota

At most one event per beat (`{occurs(A,t) : action(A)} 1.` — the base
encoding's exactly-one rule is filtered out by the driver); a beat
with no event ends the story, a stop is a commitment (no picking back
up after a pause), and the empty story is not a scenario. Fewer beats
multiply fewer probabilities, so the most plausible outcome often
settles early — unless quiet is priced (below).

**Example.** With horizon 5, `occurs` at beats 1 and 2 and nothing at
beat 3 is a two-beat story — beats 4–5 must stay quiet (no resuming).
Since each event's probability is < 1, a 2-beat story is never more
expensive than the same 2 beats plus a third: extra beats must be
*forced* by a constraint (a shape, the focal question), never chosen
for color.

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

**Example.** `recover(cedra)` then `demand(borvia, alden)` is killed
by connectivity: beat 2 shares no actor with beat 1 and reads
nothing beat 1 wrote — two headlines, not a story. Replace beat 2
with `provide-aid(cedra, borvia)` and it passes: the aid reads
cedra's rebuilt economy, so beat 1 *caused* beat 2 to be possible.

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

**Example.** Say a pair produced 20 scored events this week, 4 of
them sanctions moves (root 17) and none of them war moves (root 19).
With smoothing 20, `@surprise(n, total, 20)` prices one beat of each:

```
impose-sanctions:  -100·log10((4+1)/(20+20)) =  90   (share ~1/8)
attack:            -100·log10((0+1)/(20+20)) = 160   (never reported)
```

A two-beat story telling both costs 90 + 160 = 250 at the objective:

```prolog
#minimize { W, t : stepCost(t, W) }.
```

and 250 surprise decodes to 10^(−2.5) ≈ 0.3% — exactly the product
of the two beats' smoothed shares. Minimizing the sum of surprises
IS maximizing the story's probability; the solver's model cost needs
no post-processing.

### `outcome-pricing.lp` (opt-in) — the weekly outcome outranks the telling

With `ladderCount/3`/`tieCount/3` facts (raw week-over-week dyad-state
transition counts, attached as `task.transition_record`; the
smoothed `transitionCost`/`tieChangeCost` weights are derived in the
encoding), every dyad's *net weekly outcome* — its
ladder transition, persistence included, and each symmetric tie
kept/lost/gained/none — is priced and minimized at a priority **above**
the beat-level surprise: first the most probable weekly outcome the
world model can realize, then the most plausible telling of it. The
reported probability becomes the weekly outcome's.

**Example.** History says hostile dyads stayed hostile 90 weeks out
of 100 and went to war in 8. With smoothing 4:

```
transitionCost(hostile, hostile)     = -100·log10(91/104) ≈   6
transitionCost(hostile, in_conflict) = -100·log10( 9/104) ≈ 106
```

Under `#minimize { W@1, ... : outcomeCost(...) }` a week that *ends*
a hostile dyad at war costs 106 at priority 1 against 6 for
persisting — so the solver only tells a war-outbreak week when the
world model forces one, and persistence-heavy history makes "little
changes" the default forecast. Only then does priority 0 pick the
most plausible sequence of beats realizing that outcome.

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

**Example.** Shapes are constraints, not costs — they carve, the
objectives choose among survivors. `escalation` kills any story with
a `deescalate` or `ceasefire` beat (tension may only rise) and kills
the story where no ladder ever moved up. `multi_theater` kills
`demand(borvia, cedra)` + `demand(borvia, alden)` — borvia is in
both scored pairs — and demands two beats on disjoint pairs. And
they conjoin: at horizon 2, `crisis_diplomacy` (answer the
escalation on its own dyad) plus `multi_theater` (two disjoint
dyads) is UNSATISFIABLE — the solver proves no story exists rather
than bending a shape.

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

**Example.** The breadth objective is one line:

```prolog
#maximize { 1@2, C : focalLadderMoved(C), maximizeLadderShifts }.
```

— at priority 2, score 1 per *distinct country* the focal's ladder
ends shifted with. If borvia is elected, a story shifting
borvia–alden *and* borvia–cedra scores 2 and beats every one-shift
story, no matter how much cheaper the one-shift story is at
priority 0: higher levels are decided first, absolutely. Surprise
only picks the cheapest *among* the two-shift stories.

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

**Example.** With borvia weighting `tense_dyad` at −5, a
`demand(borvia, cedra)` beat that takes the dyad neutral→tense drops
borvia's own utility by 5, and

```prolog
#minimize { D, t, "irrationality" : irrational(t, D) }.
```

adds 5 to the story's cost at priority 0 — the same level and units
as event surprise, so "borvia did something self-harming" reads
exactly like "borvia did something rarely reported": improbable, not
impossible. The `rival_economy` term is what redeems coercion: if
sanctions cost the imposer 2 economy-weighted points but grind a
rival's economy by 4 with `rival_economy` at −3, the net delta is
positive and the beat carries no penalty at all.

Where the weights come from: `ground(include_utilities=True)` —
`UtilityEstimator` in `src/gdelt_grounding.py` learns them from the
grounding window itself by revealed preference (given the state each
country was in and the menu of moves it had, the moves it made
reveal what it values), fitted as a logit shrunk toward the
estimator's `PRIOR` profile, in surprise units. One thin week moves
each weight only where it carries evidence; everything else keeps
the prior. Off by default.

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

**Example.** A week that opened neutral and told
`demand(borvia, alden)` and `forge-ties(borvia, cedra)` shows

```prolog
change("shift", "borvia", "alden", "neutral", "tense")
change("gained", "partners", "borvia", "cedra")
```

— and a tie forged at beat 2 and cut at beat 4 shows nothing: the
report is NET of reversals.

## The objective stack

When several objectives are active they stack by priority: clingo
decides each level *absolutely* before consulting the next — a
single point at a higher level beats any saving at a lower one.

| Priority | Objective | Statement | Enabled by |
|---|---|---|---|
| 2 | breadth: focal ladder shifted with as many countries as possible | `#maximize { 1@2, C : focalLadderMoved(C), ... }` | `maximizeLadderShifts` (a standing default) |
| 1 | the weekly outcome's probability | `#minimize { W@1, ... : outcomeCost(...) }` | `ladderCount/3` facts |
| 0 | the telling's beat-level surprise + priced quiet + irrationality (one summed level) | `#minimize { W, t : stepCost(t, W) }` and utility's irrationality minimize | always |

**Worked example** (the walkthrough's real numbers). On the toy
window the engine floor's optimum is the one-beat `recover(cedra)`
at surprise 34. Turn on the focal election and breadth: a
two-`demand` story shifting borvia's ladder with BOTH neighbours
scores 2 at priority 2, so it wins even though its telling costs
300 — priority 0 never gets a vote against a breadth point. Add the
four shapes and the cheapest surviving two-shift telling needs five
beats: 654. Reading it back: each level *bought* something, and the
ledger is exact — breadth bought the wider week for
10^((300−130)/100) ≈ ×50 of probability, the shapes bought narrative
coherence for another 10^((654−300)/100) ≈ ×3500 — and the solver's
final cost still decodes as the story's probability,
10^(−654/100) ≈ 2.9·10⁻⁷.

## Options → facts → effect

Every knob reaches the encoding as facts — the standing question
(elected focal, breadth, all four shapes) as `defaults.lp`'s own
facts, everything task-dependent emitted by the driver
(`CAMEOScenarioGenerator._facts`); the table maps `main.py` flags to
what actually changes in the solve.

| CLI option | Fact(s) emitted | Effect |
|---|---|---|
| `--gdelt C1 C2 …` | the task itself + `observed/4` counts (+ the `observable/3` table) | grounds the world from GDELT for these countries and prices every beat against the observed record |
| *(automatic)* `task.dyad_record` | `dyadStat/7`, `dyadStatLong/7`, `protests/2`, `actorEvents/2`, `minDyadEvents/1` | `grounding.lp` derives the dynamic opening state from the raw aggregates inside the solve; the driver copies it back onto the UP task for validation and narration |
| `--as-of DATE` | (shapes the record) | anchor the window historically — reproducible from the cache |
| `--horizon N` | grounding of `step(1..N)` | the window length in beats (a maximum, not a quota) |
| `--budget S` | — | anytime cap: the best story found in S seconds stands in if optimality is not proven |
| *(API only)* `task.quiet_cost` | `quietCost(W)` | each quiet beat costs W surprise; busy windows extend the story (a concluded pricing experiment) |
| *(default, `defaults.lp`)* | `electFocal`, `maximizeLadderShifts`, `shape/1` ×4, `surpriseMax(300)` | every run elects the focal ("whose position most plausibly moves this window?"), breadth outranks plausibility, all four shapes hold, and the surprise floor stands; edit `defaults.lp` to change the standing question |
| *(API only)* `task.transition_record` | `ladderCount/3`, `tieCount/3` | outcome pricing on (the persistence-heavy forecast mode, parked): reported probability becomes the weekly outcome's; report on. The record is week-over-week transition counts, externally estimated |
| *(API only)* `ground(include_utilities=True)` | `defaultWeight/2`, `countryWeight/3` | rational-actor pricing: initiator self-harm costs surprise, the report gains the winners-and-losers ledger, probability becomes a conviction score. The weights are learned from the grounding window by `UtilityEstimator` (revealed preference, shrunk toward its `PRIOR`); off by default |
| *(API only)* `ground(domain)` | (changes the compiled task) | which world model tells the story (the driver passes the live cameo version) |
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
