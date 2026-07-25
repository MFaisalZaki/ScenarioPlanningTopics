# GROUNDING.md — a literature audit of the implausibility families


> **Layout note (added later).** The encoding directory has since been split
> into `core/` (the engine) and `cameo/` (the topic). Bare filenames below —
> `chain.lp`, `realism.lp`, … — now live under `core/`; `geopolitics.lp` and
> `example/` under `cameo/`. `toy/` is unchanged. This document is a record of
> the work as it was done and is otherwise left as written; `TOPIC.md` §5 has
> the current layout.

This document audits the dozen-plus templates that emit `implausibility(Family,
Reason, Time, Weight)` in the scenario engine, connecting each to published work
in **computational narrative planning**, **scenario planning / futures studies**,
and **dramaturgy / narratology** — or reporting honestly where no connection was
found.

It is an audit, not a redesign. The `implausibility/4` schema, the per-pool
budget, the priority levels, and the module boundaries are unchanged. The only
code change is **one** reason-term rename inside `encodings-v6/` (Deliverable 2),
shown in full at the end. `encodings-v5/` is untouched.

**Reading guide for the verdicts:** `GROUNDED` = a published source states this
construct; `PARTIAL` = a source states a *related but non-identical* construct
(divergence stated); `UNGROUNDED` = nothing found (where I looked is stated).
Only **one** of thirteen templates is `GROUNDED` outright. That is the honest
result, and it is the point of the exercise: most of these templates are the
author's well-judged operationalizations of general literature *principles*, not
restatements of named literature *constructs*.

Citations follow strict rules: every one carries author, year, title, venue, and
a DOI or stable URL, and is marked **[verified]** (checked against a source —
seed bibliography, or fetched/searched this session, noted per entry) or
**[UNVERIFIED]** (recalled from memory). No numeric threshold is attributed to a
source unless that source states it.

---

## Summary table

| # | Template | Family | Verdict | Anchor source(s) | One-line divergence |
|---|----------|--------|---------|------------------|---------------------|
| 1 | `bolt` | contact | **PARTIAL** | Trabasso & van den Broek 1985; Aristotle *Poetics* VII–IX | Sources concern general causal connectedness; `bolt` checks the narrower relational-setup precondition (no prior tie/contact). |
| 2 | `ladder_jump` | pacing | **PARTIAL** | Kahn 1965; McKee 1997; Aristotle VII–IX | The "escalation ladder" is a descriptive taxonomy of options, not a norm that skipping rungs is implausible. |
| 3 | `bad_faith` | pacing | **UNGROUNDED** | (looked in narrative-planning, dramaturgy, CIB) | Nearest is Aristotle XV "consistency," but that is single-agent character, not relational stance oscillation. |
| 4 | `see_saw` | pacing | **PARTIAL** | Aristotle *Poetics* XI (peripeteia) | Aristotle *values* reversal and never bounds its count; the "second reversal pays" defect is the engine's. |
| 5 | `drift_glut` | pacing | **PARTIAL** | Weimer-Jehle 2006; Ramírez & Selin 2014 | CIB checks pairwise descriptor consistency; `drift_glut` checks aggregate drift vs an empirical churn rate (engine's own formula). |
| 6 | `stutter` | repetition | **PARTIAL** | Genette 1980 (frequency) | Genette's "repeating" is discourse-level and neutral; `stutter` is fabula-level and a defect. |
| 7 | `retold` | repetition | **PARTIAL** | Genette 1980 (frequency) | Same fabula-vs-discourse divergence; the engine's rationale is also partly anti-exploit, not a literature claim. |
| 8 | `loose_thread`→**`episodic`** | continuity | **GROUNDED** | Aristotle *Poetics* IX; Trabasso & van den Broek 1985 | Aristotle's "episodic" is whole-plot; the engine charges it at beat granularity (faithful, more precise). **Renamed in v6.** |
| 9 | `thaw_from_nowhere` | motivation | **PARTIAL** | Riedl & Young 2010 (IPOCL) | IPOCL intentionality is structural (goal-subplan membership); the check is a domain-gated, driver-based proxy. |
| 10 | `kick_when_down` | selfinterest | **UNGROUNDED** | (narrative believability, rational-choice, dramaturgy) | Nearest is "characters act in self-interest," but kicking a ruined foe is as often apt cruelty as a defect; no source frames it as implausible. |
| 11 | `own_goal` | selfinterest | **PARTIAL** | Riedl & Young 2010 (IPOCL) | Defined over static utility (`motive/3`); IPOCL intentionality is over adopted goals + plan structure — strictly stronger. |
| 12 | `base_rate` | novelty | **PARTIAL** | Ramírez & Selin 2014; Aristotle XXIV | The construct (empirical base rate) is published, but charging rarity as *implausibility* is exactly what these sources dispute. |
| 13 | `unlisted` | novelty | **UNGROUNDED** | (coverage/smoothing defaults) | A default penalty for unseen classes; a data-coverage choice, no narrative/scenario construct behind it. |

Distribution: **1 GROUNDED, 9 PARTIAL, 3 UNGROUNDED.**

---

## Deliverable 1 — the grounding audit

Each rule is quoted from `realism.lp` (families contact/pacing/repetition/
motivation/selfinterest/novelty) or `chain.lp` (continuity).

### 1. `bolt` — contact — PARTIAL

```prolog
implausibility(contact, bolt(C,S,T), t, w_bolt) :-
    directed(C,S,T,t), actionSign(C,pos), actionIntensity(C,L), L >= 1,
    not tie(S,T,t-1), not recentlyInteracted(S,T,t).
```
**Claim.** A coercive move between two parties with no prior standing relation and
no recent contact is implausible ("no bolts from the blue").

**Verdict — PARTIAL.** Trabasso & van den Broek 1985 [verified, seed] show that a
narrative event's centrality and recall depend on its **causal connection** to
prior events; an event with no antecedent is peripheral. Aristotle *Poetics*
VII–IX [verified] requires events to follow one another "by probability or
necessity." Both support the general principle that an action arriving without
setup is defective.

**Divergence.** These sources are about **general causal connectedness**. `bolt`
tests a **narrower, specific** precondition — the absence of a prior *relationship*
(`tie`) or recent *contact* between the two named parties — i.e. relational setup,
not causal-chain membership (the engine tests the latter separately, as
`loose_thread`/`grounded`). So `bolt` operationalizes one facet of a broader
construct. **Standard term:** none specific; "causal/relational antecedence."

### 2. `ladder_jump` — pacing — PARTIAL

```prolog
prelude(S,T,t) :- coerciveBeat(S,T,TT), TT < t.
prelude(S,T,t) :- pressureStanding(S,T,t-1).
implausibility(pacing, ladder_jump(C,S,T), t, w_ladder_jump) :-
    directed(C,S,T,t), actionIntensity(C,M), maxIntensity(M),
    not prelude(S,T,t).
```
**Claim.** Jumping straight to the top-intensity action with no earlier serious
move and no standing pressure is implausible.

**Verdict — PARTIAL.** Kahn 1965 [verified, web search] frames conflict
intensification as a **"escalation ladder"** whose rungs are ascended toward
all-out war — the direct source of the "ladder" metaphor. McKee 1997 [verified,
seed] treats rising action via **progressive complications**. Aristotle VII–IX
[verified] again supplies probability/necessity.

**Divergence.** Kahn's ladder is a **descriptive taxonomy of escalation options**,
*not* a normative claim that skipping rungs is implausible — indeed sudden,
rung-skipping escalation is a real strategic possibility Kahn analyses. McKee's
gradualism is about dramatic tension in general. The specific rule (top rung ⇒
must have a prelude) is a reasonable but engine-original operationalization.
**Standard term:** "escalation ladder" (framework); no term for the skip.

### 3. `bad_faith` — pacing — UNGROUNDED

```prolog
loudBeat(S,T,t) :- coerciveBeat(S,T,t).
loudBeat(S,T,t) :- coerciveBeat(T,S,t).
implausibility(pacing, bad_faith(S,T), t, w_bad_faith) :-
    upshift(S,T,t), downshift(S,T,TT), TT >= t-bad_faith_window, TT < t,
    S < T, not loudBeat(S,T,t).
```
**Claim.** A relationship that steps down then back up within a short window, via
low-intensity moves, is implausible.

**Verdict — UNGROUNDED.** I looked in narrative planning (Riedl & Young; Ware's
conflict work), dramaturgy (Aristotle; McKee), and scenario planning (CIB). The
nearest gesture is Aristotle *Poetics* XV [verified] on **consistency** of
character ("even an inconsistent character must be consistently inconsistent"),
but that concerns a single agent's traits, not the oscillation of a **relational
stance**, and `bad_faith`'s specific three-beat down-then-up-within-window pattern
has no counterpart I could find. The template also carries the philosophical
baggage of "bad faith" (Sartre) with no connection to that literature. **Standard
term:** none.

### 4. `see_saw` — pacing — PARTIAL

```prolog
shiftAt(S,T,TT,up)   :- query(t), upshift(S,T,TT),   S < T.
shiftAt(S,T,TT,down) :- query(t), downshift(S,T,TT), S < T.
reversal(S,T,T2) :- shiftAt(S,T,T1,D1), shiftAt(S,T,T2,D2), D1 != D2,
                    T1 < T2, not shiftBetween(S,T,T1,T2).
implausibility(pacing, see_saw(S,T), TT, w_see_saw) :-
    query(t), reversal(S,T,TT), reversal(S,T,TT1), TT1 < TT.
```
**Claim.** One reversal of a pair's stance is a story arc; a **second** reversal on
the same pair is implausible.

**Verdict — PARTIAL.** Aristotle *Poetics* XI [verified] names **peripeteia** —
"Reversal of the Situation is a change by which the action veers round to its
opposite, subject always to our rule of probability or necessity" — as a valued
element of complex plots. The engine's design encodes exactly the supported half:
the first reversal is free ("a story arc").

**Divergence.** Aristotle *values* reversal and does **not bound the number** of
reversals. The defect the template actually charges — the **second** reversal — is
the engine's own intuition (consonant with Aristotle's "probability or necessity"
qualifier, but not stated by him). So half the template is grounded (reversal is a
legitimate arc) and half is intuition (repeated reversal is a defect). **Standard
term:** "peripeteia" (for the valued single reversal).

### 5. `drift_glut` — pacing — PARTIAL

```prolog
implausibility(pacing, drift_glut, t, (N-A)*2) :-
    query(t), downshiftCount(D), upshiftCount(U), N = |D-U|,
    driftRate(K,M), M > 0, pairCount(P), A = (P*t*K)/M + 2, N > A.
```
**Claim.** A story whose net directional stance drift exceeds what the record's own
churn rate admits is implausible.

**Verdict — PARTIAL.** Weimer-Jehle 2006 [verified] (Cross-Impact Balances) and
Gordon & Hayward 1968 [verified, seed] establish that scenarios must be
**internally consistent** — descriptor states constrain one another. Ramírez &
Selin 2014 [verified, seed] frame scenario quality as **plausibility-as-
consistency**. The intuition that a story shouldn't drift more than the world
plausibly churns is of this family.

**Divergence.** CIB checks **pairwise logical consistency** among descriptors;
`drift_glut` checks an **aggregate, quantitative** property — total
|downshifts − upshifts| against an empirical per-pair-period churn rate
(`driftRate`). The threshold and the churn formula are the engine's own; no source
states them (per citation rule 4, none is attributed to the numbers). **Standard
term:** "internal consistency" (scenario planning).

### 6. `stutter` — repetition — PARTIAL

```prolog
repeatedAction(t) :- occurs(A,t), occurs(A,t-1).
implausibility(repetition, stutter(N), t, w_stutter) :-
    repeatedAction(t), eventName(N,t), not sustainedClass(N).
```
**Claim.** The identical action in consecutive beats reads as staged/padding.

**Verdict — PARTIAL.** Genette 1980 [verified, web search] establishes **frequency**
as one of the three axes of narrative time, with the **"repeating"** modality
(narrating *n* times what happened once) a recognized category. So narrative
repetition is a named construct.

**Divergence — significant.** Genette's frequency is a **discourse-level** relation
(how many times the *telling* recounts an event) and he treats it **descriptively,
not as a defect**. `stutter` is a **fabula-level** property (the same event *occurs*
in consecutive story beats) treated as a **defect**. Both the level (fabula vs
discourse) and the valuation (defect vs neutral) diverge. **Standard term:**
"repetition / repeating frequency" (Genette).

### 7. `retold` — repetition — PARTIAL

```prolog
implausibility(repetition, retold(N,A), t, w_retold) :-
    event1(N,A,t), event1(N,A,TT), TT < t, not sustainedClass(N).
% (+ event2/3/4 variants, symmetric and broker-symmetric forms)
```
**Claim.** The same event class recurring on the same principals anywhere in the
telling reads as staged.

**Verdict — PARTIAL.** Same anchor as `stutter`: Genette 1980 [verified] frequency /
repeating narrative.

**Divergence.** Same fabula-vs-discourse and defect-vs-neutral divergence. Note
additionally that the engine's *own* rationale for `retold` (in the code comment)
is partly anti-exploit — "repetition also trivially self-grounds the causal chain,
so it must not be cheap" — which is an implementation concern, not a literature
claim. **Standard term:** "repetition" (Genette).

### 8. `loose_thread` → `episodic` — continuity — GROUNDED  *(the one rename)*

```prolog
firstBeat(TF) :- query(t), TF = #min{ TT : acted(TT) }.
implausibility(continuity, episodic(TT), TT, w_loose_thread) :-   % was loose_thread(TT)
    query(t), acted(TT), not grounded(TT), firstBeat(TF), TT > TF.
```
**Claim.** After the opener, every beat that does not causally follow from an
earlier beat's consequences is a defect ("a story is one telling, not an
anthology").

**Verdict — GROUNDED.** Aristotle *Poetics* IX [verified, fetched]: *"Of all plots
and actions the episodic are the worst. I call a plot 'episodic' in which the
episodes or acts succeed one another without probable or necessary sequence."*
This is the template's exact construct — beats that do not follow by necessity.
Aristotle VII–VIII [verified, seed] on **unity of action** is the positive form.
Trabasso & van den Broek 1985 [verified, seed] give the empirical counterpart:
causal-chain membership predicts recall, judged importance, and centrality;
non-connected events are peripheral.

**Divergence — minimal.** Aristotle's "episodic" is a **whole-plot** pathology; the
engine operationalizes it at **beat granularity** (charging each disconnected
thread-start past the opener). This is a faithful, arguably more precise,
operationalization — which is why this is the single template renamed in v6, from
`loose_thread` to Aristotle's own term **`episodic`**. **Standard term:**
"episodic" / lack of "unity of action" (Aristotle); causal "connectedness"
(Trabasso).

### 9. `thaw_from_nowhere` — motivation — PARTIAL

```prolog
implausibility(motivation, thaw_from_nowhere(C,S,T), t, W) :-
    directed(C,S,T,t), actionSign(C,neg), gateWeight(C,W),
    not driven(S,T,t).
```
**Claim.** A conciliatory act the domain prices, with no identified motivating
reason, is implausible.

**Verdict — PARTIAL.** Riedl & Young 2010 [verified, seed] make **character
believability** one of the two universal attributes of narrative, requiring each
character action to be **intentional** — part of a plan for a goal the character
has adopted (IPOCL). An unmotivated action is, by that standard, not believable.
Aristotle XV [verified] separately rejects the **deus ex machina** — an unmotivated
resolution — which unmotivated conciliation often is.

**Divergence.** IPOCL's intentionality is a **structural** requirement (every
action belongs to a goal-subplan). `thaw_from_nowhere` is a **domain-gated,
driver-based proxy**: it fires only on specific sign-negative classes the domain
prices (`gateWeight`) and is silenced by a domain-supplied `driven/3`. It captures
one slice (unmotivated conciliation) of the general requirement, using a driver
menu rather than a plan-based goal model. **Standard term:** "character
believability / intentionality" (Riedl & Young). See Deliverable 4.2.

### 10. `kick_when_down` — selfinterest — UNGROUNDED

```prolog
implausibility(selfinterest, kick_when_down(C,S,T), t, w_kick) :-
    directed(C,S,T,t), actionIntensity(C,L), L >= grave_intensity,
    capacity(T,X,t-1), X <= capacity_floor.
```
**Claim.** A maximally-grave action against a target already at/below the capacity
floor is implausible.

**Verdict — UNGROUNDED.** I looked in narrative character models (Riedl & Young
intentionality), rational-choice / IR (marginal utility of attacking a defeated
foe), and dramaturgy (McKee's principle of antagonism). The nearest is the general
"characters act in their own interest," but expending a grave move on a ruined
target is **as often dramatically apt cruelty** (a villain kicking the fallen hero)
as it is implausible — and no source I found frames it as a narrative or scenario
defect. This reads as a domain-strategic intuition (no point wasting force on the
already-beaten) rather than a literature construct. **Standard term:** none.

### 11. `own_goal` — selfinterest — PARTIAL

```prolog
stakeLost(C,V,t) :- motive(C,V,W), W > 0,
    holds(V, value(V,true), t-1), not holds(V, value(V,true), t).
% (+ symmetric W<0 case)
implausibility(selfinterest, own_goal(C,V), t, WW) :-
    stakeLost(C,V,t), actor(C,t), motive(C,V,W), WW = |W|/stake_unit.
```
**Claim.** An actor whose beat moves the world against its own declared stake is
implausible, in proportion to the stake.

**Verdict — PARTIAL.** Riedl & Young 2010 [verified, seed]: an action that works
against the actor's goals violates **character believability / intentionality**.
The construct — actors don't knowingly defeat their own goals — is grounded.

**Divergence.** `own_goal` is defined over a **static utility** (`motive/3`, a
signed weight on a world variable); it fires when a beat flips a motive-bearing
variable the wrong way. IPOCL's intentionality is defined over **adopted goals and
plan structure** and is strictly stronger: a beat can be `motive/3`-neutral yet
still non-intentional in IPOCL's sense. So `own_goal` is a weaker, utility-based
proxy for the believability construct. **Standard term:** "intentionality" (Riedl &
Young). Central to Deliverable 4.2.

### 12. `base_rate` — novelty — PARTIAL

```prolog
implausibility(novelty, base_rate(N), t, W) :- eventName(N,t), rarity(N,W).
```
(with `rarity(N,W)` derived empirically in the domain from `rootRate` + `severity`.)

**Claim.** Each event is charged in proportion to the empirical rarity of its class
in the record.

**Verdict — PARTIAL.** The construct — an event's **base rate** (empirical class
frequency) — is a well-defined statistical notion, and the engine computes it
correctly from data. But the audited construct is *charging rarity as
implausibility*, and that is precisely the move a substantial literature
**disputes**: Ramírez & Selin 2014 [verified, seed] argue scenario quality is
**plausibility, not probability**; Aristotle *Poetics* XXIV [verified] inverts it —
*"the poet should prefer probable impossibilities to improbable possibilities."*

**Divergence.** The construct is published; its **application** as an implausibility
charge is not supported and is actively contested. Tellingly, the engine's own
architecture already discounts it — all `implausibility` sits at the lowest
priority `@-1`, and `base_rate` competes only within its own pool. **Standard
term:** "base rate." See Deliverable 4.1.

### 13. `unlisted` — novelty — UNGROUNDED

```prolog
implausibility(novelty, unlisted(N), t, w_unlisted) :- eventName(N,t), not rarityListed(N).
```
**Claim.** An event class absent from the rarity table is charged a flat default.

**Verdict — UNGROUNDED.** This is a **data-coverage default** — assign a penalty to
classes the record never listed. The nearest analogue is additive/smoothing
treatment of unseen events in probabilistic models, but that is a statistical
technique for missing data, not a narrative or scenario-quality construct, and
citing it would misattribute. It is a sensible engineering default with no
literature construct behind it. **Standard term:** none.

---

## Deliverable 2 — terminology alignment (the one code change)

**One rename, in `encodings-v6/chain.lp` only:**

> `loose_thread(TT)` → `episodic(TT)`

**Why exactly this one.** Aristotle's `Poetics` IX gives the template's construct
its **exact, canonical name** — *episodic* — for a plot whose parts "succeed one
another without probable or necessary sequence." This is the single template with
a `GROUNDED` verdict and a tight, verified, established term. The rename makes the
grounding visible in the code and uses an **existing** term (no new terminology
coined). A one-line citation comment accompanies it.

**What was checked before renaming.** `loose_thread` was grepped across every
module, the domain file, and the Python renderer/driver. It appears as an emitted
reason term at exactly **one** site (`chain.lp`); every other occurrence is a prose
comment or the independent weight constant `w_loose_thread`. The renderer
(`scenario.py`) reads `implausibility/4` **generically** and does not branch on
reason terms, so the rename changes no behaviour. Confirmed empirically: v6 solves
the example task to the **identical** optimization vector as v5
(`-21 -9 -27 -13 0 20`), emitting `episodic(2)` where v5 emitted `loose_thread(2)`.

**What was deliberately *not* touched.**
- The **weight constant** `w_loose_thread` keeps its name (renaming it is a weights
  change, out of scope — Deliverable 3). The `episodic` charge therefore carries
  the `w_loose_thread` weight; this is intentional.
- The **family** name `continuity` is unchanged (family names are load-bearing for
  `inPool`; renaming one silently detaches its charges from their budget pool).
- **Prose mentions** of "loose_thread" in other files' comments and in the docs
  (`interface.lp`, `geopolitics.lp`, `MIGRATION.md`, `TOPIC.md`,
  `REFACTOR-CHANGELOG.md`, `encoding-guide.tex`) were left as the informal name, to
  keep the diff surgical. `chain.lp`'s own header comment was updated to match.

**Why nothing else was renamed.** Every other template is either the author's
descriptive coinage with **no established single-term name** in the literature
(`bolt`, `bad_faith`, `see_saw`, `drift_glut`, `kick_when_down`, `own_goal`,
`unlisted`), or maps to a **framework/category** rather than a defect name
(`ladder_jump` → Kahn's "escalation ladder"; `stutter`/`retold` → Genette's
"repetition"; `thaw_from_nowhere` → IPOCL "intentionality"), or is **already**
named after its literature construct (`base_rate`). Renaming any of these would
either coin terminology or repurpose a term the source uses for something else —
both of which the audit forbids. Per the brief: keeping an honestly-labelled
intuition is a success, not a failure.

---

## Deliverable 3 — the weights problem

**The literature grounds the existence and shape of these templates; it almost
never grounds their magnitude.** No source states that a bolt-from-the-blue costs
8 and a stutter costs 2. Accordingly **no `#const` weight was changed** (in v5 or
v6) and **no citation is attached to any weight value.**

**Where the literature *does* constrain ordering.** One robust ordinal signal
exists. Riedl & Young 2010 [verified, seed] name **two** "necessary and universal"
attributes of narrative — **causal plot coherence** and **character
believability** — and Trabasso & van den Broek 1985 [verified, seed] give causal
connectedness independent empirical primacy in comprehension. This implies that
defects against those two axes — **continuity** (`episodic`) and **motivation /
selfinterest** (`thaw_from_nowhere`, `own_goal`) — are the most *fundamental*, and
should plausibly dominate pacing, repetition, and novelty defects.

**Do the current weights satisfy it?** Not clearly. The static weights are
`w_bolt=8`, `w_ladder_jump=5`, `w_bad_faith=5`, `w_kick=5`, `w_see_saw=4`,
`w_retold=4`, `w_loose_thread=4`, `w_unlisted=3`, `w_stutter=2` (with
`thaw_from_nowhere`, `own_goal`, `base_rate` weighted dynamically). The **largest**
weight belongs to `bolt` (contact, a `PARTIAL` template), while `episodic` — the
one `GROUNDED`, most literature-fundamental template — sits at 4, outweighed 2:1.
So the literature's fundamentality ordering (coherence & believability first) is
**not** encoded in the magnitudes. *This is reported, not acted on;* no replacement
numbers are proposed, because the literature does not supply them.

**A second, weaker signal, already satisfied by architecture.** Aristotle XXIV and
Ramírez & Selin 2014 imply rarity should rank **low** as a plausibility signal. The
engine already honours this structurally: all `implausibility` is a lowest-priority
`@-1` tiebreak, and `base_rate` competes only within its own pool. So the
architecture already de-emphasizes rarity — consistent with the literature — even
though the `base_rate` *weights* themselves are data-derived and uncapped in
ordering terms.

**Where no ordering exists.** Ware et al. 2011 [verified] validated that their
*conflict* metrics rank stories like human readers — but those are **reward**
dimensions, not these **charge** weights, so they impose no ordering on the
implausibility magnitudes. I note this to avoid over-claiming: the reader-validated
result does not license any statement about the weights here.

---

## Deliverable 4 — four known tensions (recommendations only; no code)

### 4.1 `rarity` / `base_rate` imports probability into a plausibility framework

`base_rate` charges empirical rarity as implausibility. Ramírez & Selin 2014
[verified, seed] document an explicit dispute in scenario planning over assessing
scenarios by **plausibility vs probability**, arguing they are distinct and that
plausibility (not probability) is the appropriate scenario criterion. Aristotle
*Poetics* XXIV [verified] cuts the same way: prefer **probable impossibilities to
improbable possibilities** — a rare-but-coherent event should be favoured over a
common-but-incoherent one. The engine's own architecture already **half-disagrees**
with its `rarity` weights by placing the ordinariness minimize at `@-1`.

**Recommendation (documented position, no code change):** treat `base_rate`
explicitly as a **probability** signal that is deliberately **subordinate** — it
belongs at the `@-1` tiebreak it already occupies and should never gate a story
that is otherwise coherent. State in the engine's documentation that this takes a
side in a live dispute (Ramírez & Selin), and that the design intent is
plausibility-first, rarity-last. If a future version wanted to honour the dispute
more fully, the cleaner move would be to demote `base_rate` from a charge to a pure
tiebreak input and let coherence/believability charges carry the hard budget — but
that is a redesign, out of audit scope.

### 4.2 `motive/3` is weaker than IPOCL intentionality

`motive(Actor, Var, W)` is a **static utility** over world variables. Riedl & Young
2010 [verified, seed] require (IPOCL) each character action to belong to a
**subplan for a goal the character has adopted** — a structural, plan-based notion
of intentionality. **The gap:** a beat can be `motive/3`-neutral (touches no
motive-bearing variable) and still be **unmotivated** in IPOCL's sense (serves no
adopted goal). `own_goal` and `thaw_from_nowhere` catch only the cases that happen
to cross a static-utility or domain-driver tripwire.

**What closing it would require.** Per-character **goal representations**, a link
from each beat to the goal(s) it serves, and a consistency/reachability check that
the beat actually advances an adopted goal's subplan — i.e. something like IPOCL's
**intention frames** or the belief-goal model of later planners (Ware & Siler 2021,
Sabre [verified, seed]). In ASP this means new predicates (goal adoption per actor,
per-beat goal links) and an intention-coherence check over the causal layer, with a
likely combinatorial cost in grounding (goals × actors × beats). **Estimate:
substantial** — a new modelling layer, not a template tweak. Not recommended as an
audit change; characterized here as the gap it is.

### 4.3 Rarity is penalized; surprise is never rewarded

Brewer & Lichtenstein 1982 [verified, fetched] identify **surprise, suspense, and
curiosity** as the discourse structures that make stories enjoyable — surprise
being a *desirable* property produced by an unexpected (but, in a good story,
retrospectively prepared) event. The engine has `base_rate`/`unlisted` to **penalize
unusual events** but **no term that rewards a well-prepared reversal**. It is
asymmetric: novelty is a cost, prepared surprise is not a benefit.

The design already half-anticipates this: `see_saw` explicitly permits **one**
reversal as "a story arc," which is Aristotle XI's **peripeteia** [verified] — "a
change by which the action veers round to its opposite, subject to probability or
necessity." The valued thing (a prepared reversal) is exactly what a surprise
*reward* would pay for.

**Recommendation (no code):** document the asymmetry as a deliberate conservatism
(the engine avoids implausibility but does not chase delight). A genuine
surprise-reward would need to detect **preparation** — a stance-inverting beat that
is causally *grounded* (not a loose thread / `episodic`) yet defies the expected
direction — and sit on the **reward** side of the objective stack, not among the
`implausibility` charges. That is an objective-stack change (Deliverable 4.4
neighbourhood), out of audit scope. Anchors: Brewer & Lichtenstein 1982; Aristotle
*Poetics* XI.

### 4.4 The opposition ticket is binary where the conflict literature is graded

`hasClash/1` (in `roles.lp`) is a yes/no test: an antagonist must land at least one
serious, non-dismissed clash, enforced by a hard `:- ... not hasClash(A)`. Ware &
Young 2010 [verified, fetched] model narrative conflict along **seven continuous
properties** — participants, subject, duration, directness, intensity, balance,
resolution — and Ware et al. 2011/2012 [verified] **validated four** of them
(intensity, balance, directness, resolution) against human readers, showing the
metrics rank stories as readers do. A graded model is thus both available and
reader-validated, against which a boolean clash is coarse.

**Assessment.** A graded replacement is **warranted in principle**. Note the engine
already represents some dimensions: **intensity** (`actionIntensity`), and partially
**participants/duration** (spine-beat counts, `engagedAntagonist`) and **balance**
(`answeredSpine` — is the conflict two-sided?). **Directness** and **resolution**
are not represented. **Cost:** moderate-to-high — it would add per-antagonist
derivations for the missing dimensions and, more disruptively, replace a **hard
constraint** and reshape the `@3` exchange objective (currently
`answeredSpine`/`engagedAntagonist`). That touches the objective stack and a hard
`:-`, so it is a **redesign, not an audit edit**. Recommended as future work, not
implemented. Anchors: Ware & Young 2010; Ware et al. 2011 (AIIDE) and 2012 (FDG).

---

## Deliverable 5 — coverage check

**Does the literature describe a well-attested defect that no current template
catches?** For the most part, **no** — the seven families cover the well-attested
**charge-side** defects: incoherence/episodic (continuity, `GROUNDED`), unmotivated
action (motivation/selfinterest, partially), implausible pacing/oscillation
(pacing), redundancy (repetition), and rarity (novelty, contested). Internal
logical inconsistency (the CIB concern) is prevented **by construction** — the
underlying planner's preconditions/effects keep `holds/3` consistent — so it needs
no charge. Deus-ex-machina resolution (Aristotle XV) is **largely covered** already
by `thaw_from_nowhere` + `episodic` acting together (an unmotivated resolving beat
is either undriven or disconnected).

**One honest candidate gap: resolution / closure.** Ware & Young 2010 [verified]
include **resolution** among the conflict properties; Brewer & Lichtenstein 1982
[verified] make **suspense** depend on the outcome being resolved; Aristotle
*Poetics* VII [verified, seed] requires a whole with a proper **end**. The engine
**rewards** depth (`@4`) and exchange (`@3`) and **charges** disconnection
(`episodic`), but has **no term** for a story that raises a conflict and leaves it
**unresolved** at the horizon. A fixed-horizon planner can therefore emit
escalation-only tellings that simply stop — a genuine, literature-attested quality
defect the ledger does not see.

**Proposed only as a finding (no code).** Two caveats keep this a proposal, not a
recommendation to implement: (a) "resolution" is hard to define domain-
independently — plausibly a return of the protagonist–antagonist stance toward
baseline, or the opposition clash being answered/settled — and (b) it arguably
belongs on the **reward** side (with 4.3/4.4) rather than as a new `implausibility`
family, since an unresolved story is *unsatisfying* rather than *implausible*.
Flagged with citations; not added. Anchors: Ware & Young 2010; Brewer &
Lichtenstein 1982; Aristotle *Poetics* VII.

Otherwise the charge-side coverage of well-attested defects is substantially
complete, and I report that as a legitimate finding.

---

## The `encodings-v5` → `encodings-v6` diff

`diff -r encodings-v5 encodings-v6` (excluding the new `GROUNDING.md`) is exactly:

```diff
diff -r encodings-v5/chain.lp encodings-v6/chain.lp
5c5
< %% depth). Owns one charge of its own: loose_thread, the continuity
---
> %% depth). Owns one charge of its own: episodic (was loose_thread), the continuity
80c80,83
< implausibility(continuity, loose_thread(TT), TT, w_loose_thread) :-
---
> % GROUNDING (v6): reason term "episodic" (was loose_thread) after Aristotle, Poetics part IX --
> % a plot whose episodes "succeed one another without probable or necessary sequence"; see GROUNDING.md.
> % Only the reason term is renamed; the weight const w_loose_thread and the family (continuity) are unchanged.
> implausibility(continuity, episodic(TT), TT, w_loose_thread) :-
```

Plus the new file `encodings-v6/GROUNDING.md`. Nothing else differs.

> **Post-audit note (functional changes, not part of the audit).** After this
> audit, at the user's request, two behaviour-*changing* edits were made to reduce
> mediation-farming in the generated stories, and they are **not** covered by the
> behaviour-preserving guarantee above: (1) a new `prop_mediation` charge in
> `geopolitics.lp` (coher pool) that prices brokering a dispute where one side
> never acts on its own; and (2) a precondition in the shared `cameo/domain.pddl`
> (`mediate`/`mediate-conflict`) requiring the broker to be a trade partner of at
> least one disputant. From this point on, `diff -r encodings-v5 encodings-v6`
> shows the `geopolitics.lp` change in addition to the `episodic` rename.

---

## Bibliography

Every entry carries author, year, title, venue, and a DOI or stable URL. Marked
**[verified]** (seed bibliography, or checked against a source this session — the
basis is noted) or **[UNVERIFIED]**.

**Computational narrative planning**

- **[verified — seed]** Riedl, M. O., & Young, R. M. (2010). Narrative Planning:
  Balancing Plot and Character. *Journal of Artificial Intelligence Research*, 39,
  217–268. DOI: 10.1613/jair.2989 (also arXiv:1401.3841). — IPOCL; causal plot
  coherence and character believability as the two universal attributes. Used for
  `thaw_from_nowhere`, `own_goal`, Deliverables 3, 4.2, 4.3.
- **[verified — this session, fetched ojs.aaai.org/index.php/AIIDE/article/view/12411]**
  Ware, S. G., & Young, R. M. (2010). Modeling Narrative Conflict to Generate
  Interesting Stories. *Proceedings of the AAAI Conference on Artificial
  Intelligence and Interactive Digital Entertainment (AIIDE)*, 6(1). URL:
  https://ojs.aaai.org/index.php/AIIDE/article/view/12411 — seven conflict
  properties (participants, subject, duration, directness, intensity, balance,
  resolution). Used for Deliverables 4.4, 5.
- **[verified — this session, web search; ojs.aaai.org/index.php/AIIDE/article/view/12463]**
  Ware, S. G., Young, R. M., Harrison, B., & Roberts, D. L. (2011). Initial Results
  for Measuring Four Dimensions of Narrative Conflict. *Proceedings of AIIDE*. URL:
  https://ojs.aaai.org/index.php/AIIDE/article/view/12463 — reader-validation of
  intensity, balance, directness, resolution. Used for Deliverables 3, 4.4.
- **[verified — this session, web search]** Ware, S. G., Young, R. M., Harrison, B.,
  & Roberts, D. L. (2012). Validating a Plan-Based Model of Narrative Conflict.
  *Proceedings of the International Conference on the Foundations of Digital Games
  (FDG)*. DOI: 10.1145/2282338.2282380 — the fuller validation. Deliverable 4.4.
- **[verified — seed]** Ware, S. G., & Siler, C. (2021). Sabre: a narrative planner
  supporting intention and deep theory of mind. *Proceedings of AIIDE*. (Seed
  bibliography; cited in prose for Deliverable 4.2 as the belief-aware successor to
  IPOCL; no page-level claim is attributed.)

**Narrative comprehension (empirical)**

- **[verified — seed]** Trabasso, T., & van den Broek, P. (1985). Causal thinking
  and the representation of narrative events. *Journal of Memory and Language*,
  24(5), 612–630. DOI: 10.1016/0749-596X(85)90049-X — causal-chain membership
  predicts recall/importance/centrality. Used for `bolt`, `episodic`, Deliverable 3.

**Scenario planning / futures studies**

- **[verified — this session, web search; DOI confirmed]** Weimer-Jehle, W. (2006).
  Cross-Impact Balances: A System-Theoretical Approach to Cross-Impact Analysis.
  *Technological Forecasting and Social Change*, 73(4), 334–361. DOI:
  10.1016/j.techfore.2005.06.005 — scenario internal consistency. Used for
  `drift_glut`.
- **[verified — seed; DOI confirmed this session via ScienceDirect + SciRP]**
  Gordon, T. J., & Hayward, H. (1968). Initial Experiments with the Cross Impact
  Matrix Method of Forecasting. *Futures*, 1(2), 100–116. DOI:
  10.1016/S0016-3287(68)80003-5 — cross-impact origins. Used (lightly) for
  `drift_glut`.
- **[verified — seed]** Ramírez, R., & Selin, C. (2014). Plausibility and
  probability in scenario planning. *Foresight*, 16(1), 54–74. DOI:
  10.1108/FS-08-2012-0061 — the plausibility-vs-probability dispute. Used for
  `base_rate`, Deliverables 4.1, 3.

**Dramaturgy / narratology**

- **[verified — this session, fetched classics.mit.edu/Aristotle/poetics.mb.txt]**
  Aristotle. *Poetics* (S. H. Butcher, trans.). URL:
  http://classics.mit.edu/Aristotle/poetics.mb.txt — Part VII–VIII (unity of
  action), IX (episodic plots — quoted), XI (peripeteia — quoted), XV (consistency;
  deus ex machina — quoted), XXIV (probable impossibilities — quoted). Used for
  `episodic`, `see_saw`, `bad_faith`, `base_rate`, Deliverables 4.1, 4.3, 5.
  (Original ~335 BCE; the MIT/Butcher text is the stable public version cited.)
- **[verified — this session, web search across multiple sources incl. full text at
  archive.org; primary not personally read cover-to-cover]** Genette, G. (1980).
  *Narrative Discourse: An Essay in Method* (J. E. Lewin, trans.). Cornell
  University Press. (Orig. *Discours du récit*, 1972.) Chapter on **Frequency**.
  URL: https://archive.org/details/NarrativeDiscourseAnEssayInMethod — the
  singulative/repeating/iterative typology. Used for `stutter`, `retold`.
- **[verified — seed]** McKee, R. (1997). *Story: Substance, Structure, Style and
  the Principles of Screenwriting*. ReganBooks. ISBN 9780060391683. URL:
  https://openlibrary.org/books/OL677814M/Story — progressive complications;
  principle of antagonism. Used for `ladder_jump`, Deliverable 4.4.

**Affect / structure of stories**

- **[verified — this session, fetched eric.ed.gov/?id=ED222854]** Brewer, W. F., &
  Lichtenstein, E. H. (1982). Stories Are to Entertain: A Structural-Affect Theory
  of Stories. Technical Report No. 265, Center for the Study of Reading, University
  of Illinois at Urbana-Champaign / Bolt, Beranek and Newman. ERIC: ED222854. URL:
  https://eric.ed.gov/?id=ED222854 — surprise, suspense, curiosity as the affective
  structures of stories. (A journal version appeared in *Journal of Pragmatics*
  6(5–6), 473–486, 1982 — **[UNVERIFIED]** exact pages.) Used for Deliverable 4.3, 5.

**Strategic studies**

- **[verified — this session, web search + publisher/archive listings; the specific
  "44 rungs" figure was NOT confirmed and is NOT cited]** Kahn, H. (1965). *On
  Escalation: Metaphors and Scenarios*. Praeger (repr. Transaction/Routledge, ISBN
  9781412811620). URL: https://archive.org/details/onescalationmeta0000kahn — the
  escalation-ladder metaphor. Used for `ladder_jump`.

---

## Final confirmations

1. **`encodings-v5/` is unchanged.** The only writes this task made were the
   creation of `encodings-v6/` and edits inside it. `diff -r encodings-v5
   encodings-v6` yields only the `chain.lp` rename/comment hunks above and the new
   `GROUNDING.md`; `git status` shows no modification to any `encodings-v5/` file.
   (Verification command output is in the final check below.)
2. **`encodings-v6/` is a complete, runnable set** — a full copy of all 24
   `encodings-v5/` files (every `.lp`, the `toy/` and `example/` fixtures, the
   `.md` docs, and `encoding-guide.{tex,pdf}`), plus `GROUNDING.md`, with the single
   `episodic` rename applied. It solves the example task standalone to the same
   optimum as v5 (`-21 -9 -27 -13 0 20`).
3. **`sequential-horizon.lp` is byte-identical.** In this repository the vendored
   planner is **not** stored inside the `encodings-v*` directories — it is supplied
   by the `aspplanners` pip package (`venv/.../aspplanners/plasp/encodings/
   sequential-horizon.lp`) and loaded by the driver from there. It is therefore a
   single shared, read-only file, unchanged by this task (md5
   `f6f2400806a6deef18024857f575edd4`). It was **not** copied into `encodings-v6/`
   precisely because `encodings-v5/` does not contain it — copying it in would have
   introduced a v6-only file and broken the "diff shows only the renames" acceptance
   criterion.
