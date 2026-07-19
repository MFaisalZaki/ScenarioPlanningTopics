# The scenario encoding

Eight files, one job: turn a compiled planning task into a generator
of **realistic stories** of a time window — one news-style event per
beat, causally connected, every beat inside the envelope of what the
news actually reported. The engine deliberately attaches **no
probability** to what it tells: the record *gates* the story
(admissible or not), it does not price it, and which admissible
story comes back is decided by structure — the focal question,
breadth, the narrative shapes. One file per rule group, always
loaded together; every optional group is inert without its enabling
fact, and `defaults.lp` supplies the standing facts, so the shipped
generator asks the full question with no flags:

| File | Job | Enabled by |
|---|---|---|
| `defaults.lp` | the standing configuration: elected focal, lexicographic breadth, all four shapes, the realism floor — as facts | always |
| `pacing.lp` | the horizon is a window, not a quota; lulls under `allowLulls`; the tightest-telling beat minimum | always (`tightestTelling` switches on the beat minimum) |
| `soundness.lp` | one connected plot; landmarks (lull-aware); horizon-scaled repetition cap; closed-world falsity | always |
| `realism.lp` | the record admits every beat — surprise weights blended toward per-level base rates, conditioned on the pair's level at the previous beat, and pruned at the `surpriseMax` floor; the story's *joint* surplus over the baseline capped at the slack. Gates, not objectives | `observed/4` counts; `rootPrior/4` counts switch on the conditional envelope (`task.prior_record`) |
| `report.lp` | net changes at the window's close, plus the per-beat `interaction/4` trace, `#show`n | `hasReport` (any asker) |
| `focal.lp` | the "what about X?" question; justification machinery; the breadth objective | `focalCountry` / `electFocal` |
| `shapes.lp` | narrative constraints: escalation, crisis diplomacy, multi-theater, plot | `shape/1` facts |
| `utility.lp` | rational actors: self-harm judged by the campaign (forgiven if recovered, priced if not, forbidden past the cap), audience costs on backdowns, diversionary relief, unanswered war acts priced; winners-and-losers ledger | `defaultWeight`/`countryWeight` facts |

([`walkthrough.md`](walkthrough.md) takes one toy solve apart rule
batch by rule batch — what each file carved, derived, gated or
chose as batches are added.)

The wider pipeline:

1. **Read the news.** Real, machine-coded news events are downloaded
   from the GDELT database (`src/gdelt_grounding.py`).
2. **Set the board.** Those events are distilled into the opening state
   of a simplified world model whose action vocabulary (threaten,
   negotiate, impose sanctions, attack, cease fire, …) is based on
   CAMEO, a standard taxonomy for coding political events. The
   distilling verdicts are the grounder's own rules
   (`GdeltGrounder._verdict`, with its calibration table beside it),
   written straight into the task's initial state — the solver
   starts from a finished board. The live
   model is `src/cameo-v15/` (earlier versions stay frozen alongside).
3. **Solve.** The clingo solver fills the window subject to the rules
   in these encodings and returns a realistic sound story — under
   the standing breadth objective, the widest one the world model
   admits (`src/cameo_scenario_generator.py`, narrated by
   `src/scenario.py`).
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
−100·log₁₀(share). 100 surprise = a one-in-ten share, 300 = one in a
thousand. The engine computes surprise per beat solely to compare it
against the `surpriseMax` floor — a beat over the floor is
inadmissible, everything under it is *equally* admissible. Surprise
is never summed, never minimized, and never decoded into a
probability: realism is a gate, not a score.

### The opening state — inferred by the grounder, not derived here

The board the story starts from — the security-ladder level per
pair, open channels, earned partnerships, discontent, war footings
and, on standing wars, the aggressor of record — is classified by
`GdeltGrounder` itself (`_verdict`/`_relations_for`, calibration
table beside them: the same rules the history walk and the backtest
judge windows with) and written straight into the task's initial
state before compilation. The encodings receive a finished world:
no opening-state facts, no in-solve derivation, and validation and
narration see the same board by construction. The in-conflict
threshold, for instance, asks for a quad-4 share ≥ .30 *and* a mean
tone ≤ −1.5, cross-multiplied onto raw integer counts
(`10*q4 >= 3*n and g100 <= -150*n`) — RUS-UKR's 500-event, −3.75,
.42-share week opens at war, `mobilized` follows ("whoever is at
war is on a war footing"), and a pair too thin to classify opens
`neutral` after one longer look.

### `pacing.lp` — the horizon is a window, not a quota

At most one event per beat (`{occurs(A,t) : action(A)} 1.` — the base
encoding's exactly-one rule is filtered out by the driver); a beat
with no event ends the story, a stop is a commitment (no picking back
up after a pause), and the empty story is not a scenario. The window
is how long the world gets, not how long the story must be: extra
beats appear when a constraint needs them (a shape, the focal
question, breadth), a story may rest early on a landmark — and
under `tightestTelling` (a standing default) the beat count is
*minimized* below breadth: beats are unpriced, so without it any
lasting change is self-justifying padding and the window simply
fills; with it, the widest admissible story is told in the fewest
beats that carry it.

Under **`allowLulls`** (driver-emitted on horizons above 6) the
commitment relaxes: a mid-story quiet beat is a slow week, legal,
and the story's end is its *last event* (the lull-aware ending rules
in `soundness.lp`'s check part take over the landmark gate; the
leading lull stays forbidden — pure symmetry breaking: a story that
starts late is the same story told later).

**Example.** With horizon 5, `occurs` at beats 1 and 2 and nothing at
beat 3 is a two-beat story — beats 4–5 must stay quiet (no resuming).
At horizon 13 with `allowLulls`, `recover — quiet — recover` is a
legal three-beat span: the pause is a slow week in a long window,
and the narration prints it as one.

### `soundness.lp` — the story is one connected plot

Encoded as constraints on `occurs`/`caused` chains:

- **Connectivity**: every event after the first involves an actor
  already in the cast, or reads a fact an earlier event wrote.
- **Forward motion**: every beat changes the world (a no-op is not a
  beat), and no beat erases *everything* its predecessor did —
  reversals need an intervening beat.
- **Narrative repetition**: no beat repeats its predecessor, and no
  identical event is told more than twice per story — repetition is
  padding, not plot. (The cap scales: one more telling per four
  beats of horizon beyond 11.)
- **Provoked concessions**: `concede-demand` is a response event — S
  buying peace with T needs T to have *pressed* S earlier in the
  story (a demand, threat, sanction or war act, the `pressing/1`
  table). The record usually supports the pressure; the story must
  show it — no payoff without setup.
- **Endings**: a story that stops early must stop on a *landmark* (a
  stabilizing move or a punchline — ceasefire, attack, a treaty, a
  government falling, a liberation …); an open thread at the horizon
  is a legitimate cliffhanger. No story ends mid-protest. Under
  justification (a focal question or `shape("plot")`) the goal
  defines done instead, and any justified beat may end the story.

**Example.** `recover(cedra)` then `demand(borvia, alden)` is killed
by connectivity: beat 2 shares no actor with beat 1 and reads
nothing beat 1 wrote — two headlines, not a story. Replace beat 2
with `provide-aid(cedra, borvia)` and it passes: the aid reads
cedra's rebuilt economy, so beat 1 *caused* beat 2 to be possible.

### `realism.lp` — the news record admits every beat

The observed event record enters as RAW COUNT facts (`observed/4`,
dumped by the driver straight from `task.event_record`), and the
encoding derives the integer *surprise* weights itself: `eventCost/4`
is −100·log10 of each event class's smoothed share on each acting
pair, computed by the embedded `@surprise` helper; `observable/3` +
`mutualEvent/1` (dumped from `CAMEOScenarioGenerator.OBSERVABLE`) say
which pair the feed scores each action on. The weights feed exactly
one verdict — the **floor**:

```prolog
:- stepCost(t, W), surpriseMax(M), W > M, acted(t).
```

A beat wildly against the record is out; everything under the floor
is equally admissible, and nothing is summed or minimized. Further
embedded helpers live in `soundness.lp`: `@base` folds compiled
action-variant names (`name_0`, `name_1` from or-preconditions) back
to the lifted names the weight table uses, and `@q`/`@pddl` spell the
dash↔underscore boundary — the driver dumps task-vocabulary values
wrapped in `@q`, and the shown report vocabulary goes back out
through `@pddl`, so the spelling never leaks into Python.

**Example.** Say a pair produced 20 scored events this week, 4 of
them sanctions moves (root 17) and none of them war moves (root 19).
With smoothing 20, `@surprise(n, total, 20)` weighs one beat of each:

```
impose-sanctions:  -100·log10((4+1)/(20+20)) =  90   (share ~1/8)
attack:            -100·log10((0+1)/(20+20)) = 160   (never reported)
```

Under the bare floor `surpriseMax(300)` both are admissible — the
floor prunes only classes the record actively argues against, at
share < 1/1000: an unreported class on a pair with a thousand
reports.

**With base rates — the conditional envelope.** The uniform
smoothing above has an honest weakness: it judges the never-observed
flat — attack between two silent countries weighs 130, the same as
any other unobserved class, and the envelope cannot tell "rare this
week" from "rare in history". With `rootPrior/4` facts (dumped dense
from `task.prior_record`: on dyad-windows standing at each ladder
level, how often each root got reported the following window, plus
the domestic pool `"any"`), the table gains a level column and the
blend replaces the flat +1:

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
(`pairLevelAt`, the envelope's own ungated copy of the per-beat
ladder track), so a story that escalates a dyad is judged anew on
every later beat: an attack from `neutral` weighs the archive's rare
tail (~400, under the priors-mode `surpriseMax(500)`), the same
attack after two escalating beats weighs the `hostile` row's base
rate. War is admissible exactly where the story has earned it — and
`@blend` floors the prior share at 1e-5 (= 500), so a rare-but-
forced move always stays inside the priors floor; only pair evidence
*actively against* a move (a heavily reported pair that never
reported that class) can prune it. Under priors every event beat
must find a judgment: a prior table missing a root admits **no
story** (the `priced` guard) rather than telling ungated beats. With
no `rootPrior` facts the bare `eventCost/4` table above stands,
bit-for-bit.

**The pair-history gate.** The level rows are pair-blind: they say
how often *tense dyads in general* get threatened, never that THIS
pair does not do that — so a globally common class can land on a
pair whose own record refutes it. The walk therefore also emits
each directed pair's own class record (`pairPrior/4` + dense
`pairVolume/3`, anchor window included so the week's own reports
count in a class's favor), and a second, independent verdict rides
alongside the floor: `pairHistCost` is the smoothed share of the
class in the pair's own reporting (smoothing 50), and a beat over
the `pairFloor` (200, `defaults.lp`) is out however cheap its level
row — at that setting a pair needs ~120 reported events before
absence starts to convict, one or two stray codings on a deep
record do not acquit, and ~1.5% of the pair's reporting does. Thin
pairs are innocent: with little record there is nothing to refute.

Two refinements ride on the gate. **The severity split**: GDELT's
root 13 pools diplomatic warnings with threats of force, so a few
warnings in any pair's archive licensed story threats the pair has
never made; threats of force (CAMEO 138x/139) score as their own
class `13f` (`GdeltGrounder._root_of`), the class the `threaten`
action reads. **The rare-class count gate**: a rare class's *share*
dilutes alike on pairs that do and don't tell it (Russia's 78
archived force threats at the US and Israel's 4 stray codings at
China are both ~0.5%), so `13f` relaxes the share floor
(`rootFloor("13f", 400)`) and instead requires a real count history
on well-reported pairs (`histMin("13f", 25, 500)`: 500+ archived
events demand 25+ occurrences). 78 is routine, 4 is coding noise —
and the gate follows the archive, not intuition: this window's
world carries real Beijing–Tehran threat rhetoric (95 occurrences),
so that class stays admissible while China→Russia (18) does not.

**The joint envelope.** Both verdicts above judge each beat *alone*,
so a story of beats each just under the floor passes while being
jointly wild. The third gate closes that: every told beat's price in
excess of a baseline (`surpriseBase` — 200 bare / 350 under priors,
`defaults.lp`) sums into `beatSurplus`, and the story's total excess
may not top `surpriseSlack(150)`. One beat at the very floor still
fits alone (500 − 350 = 150: the rare-but-forced attack survives,
but then every other beat must price ordinary); five beats at 290
against the bare record (surplus 450) are out. Still a gate — the
surplus sum is a joint log-score under the hood, but nothing is
minimized and no probability is decoded. Each told beat's price is
`#show`n as `beatCost(t, W)`, so a generated story explains where
its surprise sits — the raw material for tuning the floors.

### `shapes.lp` — narrative constraints, composable

Each `shape/1` fact carves which stories are admissible; all four are
standing defaults (`defaults.lp`), the breadth objective still picks
the widest telling *within* the shape, and multiple shapes conjoin:

- `escalation` — tension only rises, and somewhere it actually rose.
- `crisis_diplomacy` — an escalation is answered on its own dyad:
  talks open there later, or the pair steps back down.
- `multi_theater` — two beats whose scored pairs share no participant.
- `plot` — the story is ONE plot: every beat's surviving write is part
  of what the window ends up changing, or feeds a later justified beat
  through a causal link (the focal justification with the goal
  generalized to all net changes).

A shape the encoding does not know admits no story at all rather than
silently unconstraining.

**Example.** Shapes are constraints, not costs — they carve, and the
objective chooses among survivors. `escalation` kills any story with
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
the fact becomes a solver *choice* — exactly one country is elected
focal, and since the breadth objective ranges over that choice too,
the elected country is the one whose standing the window can move
the most. Either way the story must leave that standing changed — a
security-ladder shift, or a tie gained or lost, net of reversals.
Focal stories are also **justified**: every beat writes part of the
answer or feeds a later justified beat through a causal link —
relevance is structural, so a beat the envelope admits is still out
if nothing needs it.

**The breadth objective** — `maximizeLadderShifts`, a standing
default — is one line:

```prolog
#maximize { 1@2, C : focalLadderMoved(C), maximizeLadderShifts }.
```

Shift the focal ladder with as many distinct countries as the world
model, the shapes and the envelope together admit. It is the top of
the standing stack — above the tightest-telling beat minimum
(pacing.lp, priority 1): probability never gets a vote, because
none is computed. What checks its ambition is the floor — a
widening beat over `surpriseMax` is inadmissible however much
breadth it would buy (`tests/test_breadth.py` pins exactly that
veto, and the padding trim beside it).

### `utility.lp` (opt-in) — rational actors

Every country gets a utility: a weighted sum over what the world
state says about it, recomputed at every beat. A beat that leaves its
own **initiator** worse off is judged by the **campaign**, not the
beat: the loss is *forgiven* if the initiator ends the window at or
above where it began it — nations invest in conflict, and the
mobilization that buys next week's leverage should not read as
madness — and otherwise counts against the story in proportion,
at priority 0. Past `irrationalityMax(100)` (`defaults.lp`) an
unrecovered loss is **forbidden**: the rational-actor sibling of the
realism floors, so breadth can no longer buy a catastrophic beat
nothing redeems. The initiator is the event's first parameter (the
same convention the news scoring uses; population moves like
protests have no country initiator and carry no rationality
penalty). The report gains a winners-and-losers ledger
(`utilityShift/2`): each country's net utility change over the
story — and the prices themselves are `#show`n (`irrationality/2`,
`backdownAt/2`, `unansweredAggression/1`), so a told story explains
what it paid.

Three prices ride beside the state ledger, covering what the state
cannot carry:

- **backdown** — de-escalating a dyad the actor itself escalated
  earlier in the story costs standing (an audience cost). Without
  it every standoff rationally collapses at once, since stepping
  down always *improves* the state ledger.
- **diversion** — while a country's own street is in unrest, holding
  an external rival-or-worse dyad *pays*, flat per beat: the
  embattled government that points the street outward is rational,
  not merely tolerated. The default (+10) sits under the `unrest`
  weight (−15), so fomenting one's own unrest never pays.
- **unanswered aggression** — a war act (root 19, directed) told
  against a country and never answered by the window's edge — no
  later beat its target initiates back on the aggressor — prices
  the *victim's* silence. Absorbing is sometimes the move: priced,
  never forbidden.

Their standing weights live in `defaults.lp` (`backdownWeight`,
`diversionWeight`, `unansweredWeight`) — the estimator cannot learn
them, since revealed preference sees state deltas, not story
history — and `countryWeight` overrides them per country like any
feature.

**Motives — who wants what.** The features above are dispositions,
common to everyone; `motive(C, V, W)` facts are *directed and
particular*: country C is playing for world variable V at worth W
(negative: playing against it). The grounder dumps them on every
grounding (`task.motive_record`) from three sources, each
overriding the last: the **board** — a standing war carries
occupation stakes both ways (the aggressor of record plays for
`occupies`, the defender against it), a standing sanctions regime a
relief stake for its target and, where its stated objective is
policy change (`SANCTION_OBJECTIVES`), a reform stake for the
imposer; the **news** — GKG theme coverage per dyad
(`_theme_motives`: economy-themed coverage on a below-hostile dyad
mints a mutual partnership stake, sanctions-themed coverage deepens
the standing relief stake); and the **curated `MOTIVES` table** for
what neither can see (Russia against Kyiv's western alignment).
Each country's stakes are scored at the opening and the close
(`motiveAt/3`), and the difference rides the campaign judgment and
the ledger — a war that keeps the occupation pays for its beats,
and losing a stake breaks a story the state features alone would
call even. Affiliative stakes (`partners`/`allied`) also price
*conduct*: escalating against a counterparty you are playing for
costs the stake's worth per beat (`stakeViolation` — the escalatory
sibling of the backdown cost; it prices China threatening Russia
over Beijing's own Moscow-tie stake). Met stakes are `#show`n
(`motiveMet/3`), strained ones as `stakeStrained/3`. A motive
naming an uncompiled variable admits no story.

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
| `diversion` | unrest at home coinciding with a rival-or-worse dyad abroad | flat while both hold (positive: the street pointed outward; standing default `diversionWeight`) |
| `backdown` | each de-escalation of a dyad the actor itself escalated | one backdown beat (**negative**: an audience cost, priced per beat outside the state ledger; standing default `backdownWeight`) |

A weight naming any other feature admits no story at all (the
`knownFeature` guard) rather than silently penalizing nothing.

**Example.** With borvia weighting `tense_dyad` at −5, a
`demand(borvia, cedra)` beat that takes the dyad neutral→tense drops
borvia's own utility by 5 into the raw ledger (`selfHarm/2`); at the
window's close the campaign judgment reads it back —

```prolog
aheadAtClose(C) :- query(t), hasUtility, utilAt(C, 0, U0),
                   utilAt(C, t, U1), U1 >= U0.
recovered(T)    :- query(t), selfHarm(T, _), actorOf(T, C),
                   aheadAtClose(C).
irrational(T, D) :- query(t), selfHarm(T, D), not recovered(T).
#minimize { D, T, "irrationality" : irrational(T, D) }.
```

— so if borvia's pressure ends the story having won it something
(the demand conceded, the rival ground down), the beat costs
nothing; if the campaign never pays, the 5 lands at priority 0 —
*below* the breadth objective (priority 2), so among the widest
admissible stories the most rational telling wins. The
`rival_economy` term is what redeems coercion in the state ledger
itself: if sanctions cost the imposer 2 economy-weighted points
but grind a rival's economy by 4 with `rival_economy` at −3, the net
delta is positive and the beat never enters the ledger at all.

Where the weights come from: `ground(include_utilities=True)` —
`UtilityEstimator` in `src/gdelt_grounding.py` learns them from the
grounding window itself by revealed preference (given the state each
country was in and the menu of moves it had, the moves it made
reveal what it values), fitted as a logit shrunk toward the
estimator's `PRIOR` profile. One thin week moves each weight only
where it carries evidence; everything else keeps the prior. Off by
default.

One honest caveat: the campaign judgment reads the window's edge,
not the beat's own future — a sacrifice recovered *after* the
window closes still pays its price. The window is the story; what
it cannot show, it cannot forgive.

### `report.lp` — where the world stands when the window closes

Gated on `reportChanges` (implied by a focal question or any shape;
also requestable alone), the encoding derives and `#show`s the net
changes as `change/N` atoms (first argument: the kind) the driver
reads back — already respelled to the task's dashes (`@pddl`,
`soundness.lp`), so the driver takes the strings verbatim:

- `change("shift", A, B, From, To)` — each dyad's ladder move
  (neutral / tense / hostile / in-conflict).
- `change("gained"|"lost", R, A, B)` — ties forged or cut: `partners`,
  `talks`, `allied` (symmetric), `sanctions`, `aid`, `mobilized`,
  `occupies` (directed).
- `change("dom-gained"|"dom-lost", S, G)` — per-country street
  states: discontent, protesting, repressed, uprising, reformed.

These are pure derivation rules — requesting the report never changes
which story wins.

Beside the net changes, the report also shows the story's unified
interaction trace: one `interaction(A, B, E, t)` atom per told
inter-country beat — country A did event class E to country B at
beat t. `costPair` (realism.lp) collapses every action arity to the
scored pair, so one rule covers the whole action vocabulary;
domestic beats (protests, recover, mobilize) fall out of the
country guards.

**Example.** A story that opened neutral and told
`demand(borvia, alden)` and `forge-ties(borvia, cedra)` shows

```prolog
change("shift", "borvia", "alden", "neutral", "tense")
change("gained", "partners", "borvia", "cedra")
```

— and a tie forged at beat 2 and cut at beat 4 shows nothing: the
report is NET of reversals.

## The objective stack

The stack is deliberately short — realism is a gate (the floor), not
an objective, and no probability is computed anywhere:

| Priority | Objective | Statement | Enabled by |
|---|---|---|---|
| 2 | breadth: the focal ladder shifted with as many countries as possible | `#maximize { 1@2, C : focalLadderMoved(C), ... }` | `maximizeLadderShifts` (a standing default) |
| 1 | the tightest telling: fewest acted beats | `#minimize { 1@1, t : acted(t), ... }` | `tightestTelling` (a standing default) |
| 0 | the rational-actor ledger, summed: unrecovered self-harm (the campaign judgment), backdown audience costs, unanswered war acts | `#minimize { D, T, "irrationality" : irrational(T, D) }` + the `"backdown"` and `"unanswered"` terms | `defaultWeight`/`countryWeight` facts (opt-in) |

Two gates stand beside the stack rather than in it: the realism
floors (per-beat and joint — `realism.lp`) and the irrationality cap
(`irrationalityMax`, with utilities on) — inadmissibility, not cost,
so breadth can never outbid them.

The middle level exists because beats are unpriced: any beat whose
effect survives to the report is self-justifying under
`shape("plot")`, so without it the window fills with admissible
padding. With it, every beat must buy breadth, satisfy a shape, or
scaffold a beat that does. With nothing enabled (a bare test,
defaults stripped) nothing is optimized at all: the solve is pure
satisfaction and the first sound admissible story is the answer —
one admissible story is as good as another.

**Worked example** (the standing question on the toy window —
`tests/test_standing.py` pins it). The record: alden and borvia
traded war reports, cedra talked at everyone. Breadth asks for the
focal ladder to end shifted with as many countries as possible; on
three countries the maximum is two, and the envelope admits a story
that reaches it; the tightest telling then trims it to the
five beats that carry it — alden rebuilds at home, extends aid to
borvia (the rebuilding funds it), borvia presses demands on alden
and on cedra (the two shifts), and borvia and cedra open direct
talks (the answered escalation). Five is provably the minimum:
two shifts, one answer, one second theater, one justification for
it. Every beat sits inside the floor — and no number claims to say
how likely all that is.

## Options → facts → effect

Every knob reaches the encoding as facts — the standing question
(elected focal, breadth, all four shapes) as `defaults.lp`'s own
facts, everything task-dependent emitted by the driver
(`CAMEOScenarioGenerator._facts`); the table maps `main.py` flags to
what actually changes in the solve.

| CLI option | Fact(s) emitted | Effect |
|---|---|---|
| `--gdelt C1 C2 …` | the task itself + `observed/4` counts (+ the `observable/3` table) | grounds the world from GDELT for these countries and gates every beat against the observed record |
| `--as-of DATE` | (shapes the record) | anchor the window historically — reproducible from the cache |
| `--horizon N` | grounding of `step(1..N)`; `allowLulls` above 6 | the window length in beats — beats are weeks (a maximum, not a quota); long horizons pace with legal lulls and a scaled repetition cap |
| `--history-weeks N` (default 26) | dense `rootPrior/4` + `pairPrior/4` + `pairVolume/3` (`task.prior_record`, the `HistoryEstimator` walk) | the realism base rates: the envelope goes level-conditional and prior-blended — war admissible where the story has earned it — the floor loosens to 500 to match the blend's honest tails, and the pair-history gate switches on (`pairFloor(200)`): classes a well-reported pair's own record refutes are out. `0` = the bare record envelope at floor 300, no gate |
| `--utilities` (`ground(include_utilities=True)`) | `defaultWeight/2`, `countryWeight/3` | rational-actor pricing: unrecovered initiator self-harm counts against the telling (below breadth) and is forbidden past `irrationalityMax`; backdowns, diversion and unanswered war acts price alongside (their standing weights in `defaults.lp`); the report gains the winners-and-losers ledger and the per-beat price atoms. The state weights are learned from the grounding window by `UtilityEstimator` (revealed preference, shrunk toward its `PRIOR`); off by default |
| *(always dumped)* `task.motive_record` | `motive/3` | directed end-state stakes — the board's standing wars/sanctions, GKG theme motives, the curated `MOTIVES` table — scored at open and close into the campaign judgment and the ledger; priced only with the weights on |
| `--budget S` | — | anytime cap: the best story found in S seconds stands in if the breadth optimum is not proven |
| *(API only)* `task.allow_lulls` | `allowLulls` | force lull pacing at short horizons (tests, experiments) |
| *(API only)* `task.prior_record` | as `--history-weeks` | hand-fed base rates — the estimator's shape, any source |
| *(default, `defaults.lp`)* | `electFocal`, `maximizeLadderShifts`, `tightestTelling`, `shape/1` ×4, `surpriseMax` (300 bare / 500 under priors), `pairFloor(200)` (under pair history), `surpriseBase`/`surpriseSlack` (the joint envelope), `irrationalityMax(100)` + the `backdownWeight`/`diversionWeight`/`unansweredWeight` prices (bite with utilities on) | every run elects the focal ("whose standing can this window move the most?"), breadth tops the stack with the beat minimum under it, all four shapes hold, and the realism floors — per-beat, pair-history and joint — stand; edit `defaults.lp` to change the standing question |
| *(API only)* `ground(domain)` | (changes the compiled task) | which world model tells the story (the driver passes the live cameo version) |
| *(API only)* `task.report_changes` | `reportChanges` | the end-of-story report alone, constraint-free — for reading open-ended stories |
| *(API only)* `task.extra_facts` | verbatim | raw facts per run — how the tests set standing-question facts (`electFocal`, `maximizeLadderShifts`, `surpriseMax`) and pin stories (`force_beat`) with `defaults.lp` stripped |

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
