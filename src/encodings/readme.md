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
| `defaults.lp` | the standing configuration: elected focal, the breadth exchange rate, all four shapes, the surprise floor — as facts | always |
| `pacing.lp` | the horizon is a window, not a quota; lulls under `allowLulls` | always |
| `soundness.lp` | one connected plot; landmarks (lull-aware); horizon-scaled repetition cap; closed-world falsity | always |
| `plausibility.lp` | the record prices every beat — blended toward per-level base rates and conditioned on the pair's level at the previous beat; the quiet price; the `#minimize` | `observed/4` counts; `rootPrior/4` counts switch on the conditional pricing (`task.prior_record`) |
| `report.lp` | net changes at the window's close, `#show`n | `hasReport` (any asker) |
| `focal.lp` | the "what about X?" question; justification machinery; the breadth bonus | `focalCountry` / `electFocal` |
| `outcome-pricing.lp` | the window outcome priced by measured transitions | `ladderCount`/`tieCount` counts (`task.transition_record`, fed by the history walk) |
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

Under **`allowLulls`** (driver-emitted on horizons above 6 whenever a
quiet price exists) the commitment relaxes: a mid-story quiet beat is
a slow week, legal and priced, and the story's end is its *last
event* (the lull-aware ending rules in `soundness.lp`'s check part
take over the landmark gate; the leading lull stays forbidden — pure
symmetry breaking). Unpriced lulls are loud UNSAT, never free
stretching.

**Example.** With horizon 5, `occurs` at beats 1 and 2 and nothing at
beat 3 is a two-beat story — beats 4–5 must stay quiet (no resuming).
Since each event's probability is < 1, a 2-beat story is never more
expensive than the same 2 beats plus a third: extra beats must be
*forced* by a constraint (a shape, the focal question), never chosen
for color. At horizon 13 with `allowLulls` and a quiet price of 30,
`recover — quiet — recover` is a legal three-beat span costing
34 + 30 + 34: the pause is bought, not smuggled.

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

**With base rates — the conditional table.** The uniform smoothing
above has an honest weakness: it prices the never-observed flat —
attack between two silent countries reads 130 ≈ 5% a week, orders of
magnitude too cheap, and *cheaper* than on a busy pair. With
`rootPrior/4` facts (dumped dense from `task.prior_record`: on
dyad-windows standing at each ladder level, how often each root got
reported the following window, plus the domestic pool `"any"`), the
table gains a level column and the blend replaces the flat +1:

```prolog
eventCost(E, A, B, L, @blend(N, T, K, M, RC, ESS)) :-
    observable(E, R, "dyadic"), not mutualEvent(E), A != B,
    pairN(A, B, R, N), pairTotal(A, B, T), ladder(L),
    rootPrior(R, L, K, M), rootCount(RC), ess(ESS).
```

`@blend` shrinks the week's pair share toward the prior share
p0 = (K+1)/(M+RC) with equivalent sample size 10 (`priorEss/1`
overrides): share = (N + 10·p0)/(T + 10). And the join goes
*dynamic* — `stepCost` reads the pair's level **at beat t−1**
(`pairLevelAt`, pricing's own ungated copy of the per-beat ladder
track), so a story that escalates a dyad reprices every later beat
on it: attack-from-neutral costs the archive's rare tail (~400,
under the priors-mode `surpriseMax(500)`), the same attack after two
escalating beats costs the hostile row's price. The solver reasons
about escalation making war cheaper — that is the point. Under
priors every event beat must find a price: a prior table missing a
root admits **no story** (the `priced` guard) rather than telling
free beats. With no `rootPrior` facts the bare `eventCost/4` table
above stands, bit-for-bit.

**The quiet price.** `quietPrice/1` is derived the same way —
`@surprise(Q, W, 2)` over `quietCount(Q, W)`, the archive's share of
dyad-windows with nothing reported — and an explicit `quietCost/1`
fact overrides the derivation. Every quiet beat costs it: stopping
early buys its remaining quiet, and under `allowLulls` a mid-story
pause buys its week, so the probability always reads
P(events) · P(quiet beats).

### `outcome-pricing.lp` — the window outcome outranks the telling

With `ladderCount/3`/`tieCount/3` facts (raw week-over-week dyad-state
transition counts, attached as `task.transition_record` — the
history walk feeds them by default, `--history-weeks 0` withholds
them; the smoothed `transitionCost`/`tieChangeCost` weights are
derived in the encoding), every dyad's *net window outcome* — its
ladder transition, persistence included, and each symmetric tie
kept/lost/gained/none — is priced and minimized at a priority **above**
the beat-level surprise: first the most probable window outcome the
world model can realize, then the most plausible telling of it. The
reported probability becomes the window outcome's.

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
nothing needs it. `breadthBonus(50)` (a standing default) makes
breadth an *exchange rate*: each distinct country the focal ladder
ends shifted with earns 50 surprise back at the same level the
telling pays, so wide weeks win exactly when the record supports the
widening. The legacy `maximizeLadderShifts` fact instead puts
breadth at priority 2, lexicographic — and, when present, disables
the bonus.

**Example.** The two breadth objectives are one line each:

```prolog
#maximize { 1@2, C : focalLadderMoved(C), maximizeLadderShifts }.
#minimize { -W@0, C, "breadth" : focalLadderMoved(C), breadthBonus(W),
            not maximizeLadderShifts }.
```

Under the bonus, a second shift whose cheapest widening beat costs
102 is *not* taken at `breadthBonus(50)` (it earns 50, costs 102)
and *is* taken at `breadthBonus(200)` — plausibility can veto drama,
at a price the backtest can tune. Under the legacy fact a two-shift
story beats every one-shift story no matter how much cheaper the
one-shift telling is: higher levels are decided first, absolutely.
One caveat rides with the bonus: it is *inside* the priority-0 cost,
so a wide cheap week can push the model cost negative —
`Scenario.probability` clamps at 1 and the number reads as a
conviction score (utility.lp's caveat, same shape).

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
| 2 | *(legacy)* breadth: focal ladder shifted with as many countries as possible | `#maximize { 1@2, C : focalLadderMoved(C), ... }` | `maximizeLadderShifts` |
| 1 | the window outcome's probability | `#minimize { W@1, ... : outcomeCost(...) }` | `ladderCount/3` facts (fed by the history walk) |
| 0 | the telling's beat-level surprise + priced quiet + the breadth bonus + irrationality (one summed level) | `#minimize { W, t : stepCost(t, W) }`, the breadth `#minimize { -W@0, ... }`, utility's irrationality minimize | always |

**Worked example** (the walkthrough's real numbers). On the toy
window the engine floor's optimum is the one-beat `recover(cedra)`
at surprise 34. Under the LEGACY lexicographic breadth, a
two-`demand` story shifting borvia's ladder with BOTH neighbours
scores 2 at priority 2, so it wins even though its telling costs
300 — priority 0 never gets a vote against a breadth point; with the
four shapes the cheapest surviving two-shift telling needs five
beats: 654 (breadth bought the wider week for ×50 of probability,
the shapes another ×3500). Under the STANDING `breadthBonus(50)` the
same window resolves differently: the second shift's cheapest
widening beats cost more than the 50 they earn, so the optimum is
the four-beat one-shift week at 514 — ×25 more probable than the
wide telling the legacy mode forces. Both numbers are pinned by
`tests/test_standing.py`.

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
| `--horizon N` | grounding of `step(1..N)`; `allowLulls` above 6 (quiet priced) | the window length in beats — beats are weeks (a maximum, not a quota); long horizons pace with priced lulls and a scaled repetition cap |
| `--history-weeks N` (default 26) | dense `rootPrior/4`, `quietCount/2`, `ladderCount/3`, `tieCount/3` (`task.prior_record` + `task.transition_record`, the `HistoryEstimator` walk) | the realism base rates: pricing goes level-conditional and prior-blended, quiet gets its measured price, and outcome pricing switches on — reported probability becomes the window outcome's. `0` = the bare record pricing |
| `--utilities` (`ground(include_utilities=True)`) | `defaultWeight/2`, `countryWeight/3` | rational-actor pricing: initiator self-harm costs surprise, the report gains the winners-and-losers ledger, probability becomes a conviction score. The weights are learned from the grounding window by `UtilityEstimator` (revealed preference, shrunk toward its `PRIOR`); off by default |
| `--budget S` | — | anytime cap: the best story found in S seconds stands in if optimality is not proven |
| *(API only)* `task.quiet_cost` | `quietCost(W)` | overrides the derived quiet price: each quiet beat costs W surprise |
| *(API only)* `task.allow_lulls` | `allowLulls` (quiet priced) | force lull pacing at short horizons (tests, experiments) |
| *(API only)* `task.prior_record` / `task.transition_record` | as `--history-weeks` | hand-fed base rates — the estimator's shape, any source |
| *(default, `defaults.lp`)* | `electFocal`, `breadthBonus(50)`, `shape/1` ×4, `surpriseMax` (300 bare / 500 under priors) | every run elects the focal ("whose position most plausibly moves this window?"), breadth trades at 50 surprise per shifted country, all four shapes hold, and the surprise floor stands; a `maximizeLadderShifts` fact restores lexicographic breadth; edit `defaults.lp` to change the standing question |
| *(API only)* `ground(domain)` | (changes the compiled task) | which world model tells the story (the driver passes the live cameo version) |
| *(API only)* `task.report_changes` | `reportChanges` | the end-of-story report alone, constraint-free — for reading open-ended stories |
| *(API only)* `task.extra_facts` | verbatim | raw standing-question facts per run — how the tests set `electFocal`/`breadthBonus` with `defaults.lp` stripped |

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
