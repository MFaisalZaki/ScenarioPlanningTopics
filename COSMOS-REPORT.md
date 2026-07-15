# Generating Diverse, Plausible, Data-Grounded Geopolitical Futures via Behaviour-Space Planning

**COSMOS Grant — Final Project Report**

| | |
|---|---|
| Principal investigator | Mustafa Faisal |
| Grant number | *[to be filled from award letter]* |
| Reporting period | *[to be filled — project activity through July 2026]* |
| Repository | `scenario-generation/fbi-approach` |
| Report date | 11 July 2026 |

> Administrative sections required by the grant agreement (financial summary,
> effort reporting, IP disclosures) are not included here and should be
> appended from the award paperwork.

---

## 1. Executive summary

Strategic foresight needs *portfolios* of futures, not point forecasts: an
analyst preparing for the next month of a geopolitical crisis is better
served by eight genuinely different, internally consistent ways the world
could go than by one most-likely story. This project built an end-to-end
system that generates such portfolios **by construction rather than by
prompt**: a formal world model of international events, a
satisfiability-based planner that returns exactly one future per distinct
*behaviour class* (so no two futures tell the same story), grounding of the
initial state in the live GDELT news-event stream (so futures start from
the world as reported, not a toy), a plausibility layer that picks the most
credible representative of each class, deterministic prose rendering into
analyst briefs with per-future *leading indicators* ("watch for X — no
other future opens this way"), and an empirical backtesting harness that
scores portfolios against what the world actually did.

The system is operational: a six-country grounding of the Russia–Ukraine
war and its surrounding alliance structure generates a stratified portfolio
(war spreads / armed truce / peace process / frozen) in roughly 80 seconds,
renders it as readable briefs, and has been backtested against realized
GDELT data with positive skill over a persistence baseline. The codebase
comprises the world model (seven design iterations), the generation
pipeline, a calibration ledger of 33 executable stylized facts, a
50-test suite, a backtesting harness, and a small web application for
non-technical use.

## 2. The problem

**Point forecasts fail silently in strategic settings.** When outcomes
hinge on discrete choices (invade or not, sanction or not, back an ally or
blink), a single "most likely" trajectory conveys false confidence, and an
ensemble of near-identical trajectories is a single forecast wearing eight
hats. The scenario-planning tradition answers with hand-built scenario
sets — expensive, slow, and unauditable. Large language models answer with
fluent scenario prose — fast, but with no guarantee of internal
consistency, no guarantee that two scenarios actually differ, no causal
account of *why* an event is possible, and no way to validate against
data.

The problem this project set out to solve is therefore a *guarantees*
problem. A useful future-portfolio generator must deliver, simultaneously:

1. **Consistency** — every event in every future obeys an explicit world
   model; nothing happens without its preconditions.
2. **Diversity by construction** — futures are *provably* pairwise
   distinct under a declared definition of "different", not merely varied
   in wording.
3. **Grounding** — futures start from the actual reported state of the
   world on the day of generation.
4. **Plausibility** — within each class of futures, the representative
   shown to the analyst is the most credible one, not an arbitrary
   solver artifact.
5. **Readability** — output is an analyst brief, not a plan dump.
6. **Falsifiability** — both the world model's calibration and the
   portfolio's forecasting value are tested against data, and the tests
   are executable.

No existing system met all six. Meeting them together is the project.

## 3. Approach

The architecture is a pipeline of six layers, each independently testable.

### 3.1 A formal world model of geopolitical events (`cameo-v7`)

The world model is a PDDL planning domain whose actions abstract the CAMEO
event ontology — the coding scheme behind news-derived event datasets such
as GDELT — so a generated timeline reads like a coded event stream:
`demand` (CAMEO 10), `threaten` (13), `impose-sanctions` (17), `attack` /
`strike` / `join-war` (19), `consult` / `mediate` (04), and a domestic
strand (`protest`, `crackdown`, `concede`). Its key structural
commitments, arrived at over seven design iterations (v3→v7):

- **A security ladder per country dyad** — neutral ↔ tense ↔ hostile ↔
  in-conflict — with escalation free to walk right and de-escalation
  requiring an open `talks` channel (consultation under tension,
  third-party mediation under hostility or war).
- **Relations symmetric by invariant**: every action updates both
  directions of a dyad, so there is no future in which A is at war with B
  while B is neutral toward A; the action's parameter order still records
  who initiated.
- **Two-track relations**: orthogonal to the security ladder, a dyad may
  hold a standing trade tie (`partners`), so "militarily tense yet
  economically coupled" (the US–China shape) is expressible; sanctions and
  war *sever* the tie, making decoupling an explicit event with a lasting
  mark.
- **Dependence asymmetry**: a curated, directed static trait
  `(dependent a b)` — "a needs b more" — prices *who gets hurt worse* when
  a tie is severed. Cutting off a dependent is leverage (the dependent
  loses double); sanctioning your own supplier is self-harm at a premium.
- **Heterogeneous countries via static traits**: `major-power` (strike
  reach), `adjacent` (ground war), `allied` (war entry by alliance),
  `revisionist` (initiates disputes from neutral). Status-quo countries
  escalate only in response.
- **Costs and deterrence via one numeric fluent**, `(economy c)`:
  mobilizing costs a point (guns vs butter); attacking a *mobilized*
  defender requires a clear economic margin, while unmobilized targets can
  be surprise-attacked; wars drain both sides and burn out when the war
  chest empties; patrons can fund an ally's war (`provide-aid`); and
  sanction *capacity* is gated — initiating a package needs the economic
  weight to squeeze, while answering one in kind (counter-sanctions) is
  open at any weight.
- **Cross-strand causality**: sanctions and invasions sow domestic
  discontent; leaders facing protests can manufacture foreign disputes
  (diversionary escalation); crackdowns invite foreign condemnation. The
  emergent narratives — a sanctions package that ends, three causal steps
  later, in a war against a third country — come from these couplings.

### 3.2 Diversity by construction: behaviour-space planning

Generation runs on a bounded SMT encoding of the world model (z3, via the
`pypmt`/behaviour-planning toolkit) in goal-free *horizon mode*: rather
than reaching a goal, the planner explores what can happen in the next
*k* events. Diversity is enforced by the **Forbidden Behaviour Iteration
(FBI)** loop: the behaviour space declares what counts as "different", the
solver returns one future, its behaviour class is forbidden, and the loop
repeats — yielding **exactly one future per distinct behaviour class**.
Two futures cannot tell the same story because sameness is a formula.

Three behaviour dimensions define the space:

- **`StatesStatus`** — the core signature: the final relation vector
  (security level and trade tie for every dyad). Futures that land the
  world in the same place are the same behaviour.
- **`EventArcs`** — path-aware diversity: ever-fired flags for the
  reader-salient decisive events (who invaded whom, who joined which war,
  how each domestic crisis resolved), so two futures reaching similar
  end-states through different wars are still distinct. Step ordering and
  incidental diplomacy are deliberately *outside* the signature.
- **`ScenarioShape`** — constraint-only shaping that never affects what
  counts as different: every step must change the state (no vacuous
  filler), every event must leave a causal mark that persists or is used
  (justification), the full horizon must be used, and generation is
  *stratified* — separate runs per severity stratum (war / crisis / calm
  for a neutral start; new-war / escalation / resolution / frozen relative
  to a grounded, already-warring world), so the portfolio provably spans
  the outcome space.

### 3.3 Plausibility: MaxSMT representatives

Within a behaviour class the solver would otherwise return an arbitrary
model — historically, a broke country gifting aid to a superpower. The
plausibility layer keeps every hard constraint and adds weighted *soft*
penalties (z3.Optimize): backwards aid, wartime gifts to non-allies,
diversionary disputes against one's own ally, sanctions from a collapsing
economy, and a damping penalty on relation flip-flops (a dyad re-entering
a level it already held), which kills demand→negotiate→demand padding
cycles while leaving genuine escalate–ceasefire–re-escalate arcs
admissible. Each class is then represented by its most plausible
trajectory. Crucially, soft rules never change what counts as different —
diversity semantics are untouched.

### 3.4 Grounding in the reported world (GDELT)

The initial state is derived from the GDELT 1.0 daily event stream over a
lookback window: dyad security levels from mean Goldstein scores and
conflict-class shares (thresholds calibrated on known dyads: Russia–Ukraine
must ground as war, India–Pakistan as hostile, Canada–USA as cooperative),
open channels from the consultation share on tense-or-worse dyads, and
domestic discontent from protest volume as a *share* of a country's total
event volume. Curated tables supply what the event stream cannot see:
adjacency, alliances, standing sanctions regimes, revisionism, trade
partnerships, dependence asymmetries, and war-capability economies from a
2:1 military-expenditure:GDP logarithmic blend. Generation is reproducible:
an `--as-of` date anchors the window against a local cache.

Grounding in real data *corrected the model twice*: mediation originally
required a security-neutral broker, but no real country is neutral toward
Russia — so trade partners now qualify as brokers (making China the natural
Russia–Ukraine mediator); and backing an ally originally required
neutrality toward the aggressor, which would have kept the USA out of a
war on its own ally. Toy problems hide such gates; real initial states
exercise them.

### 3.5 Analyst-facing output: briefs and leading indicators

A deterministic narration layer (no LLM) renders each future as a brief:
a headline, one state-aware sentence per event with economy movements
annotated in-line, a "where it lands" closing paragraph, and — following
the signpost idea in IBM's Scenario Planning Advisor line of work — a
**leading indicator**: the earliest news-observable event that separates
this future from every sibling in the portfolio. Indicators are computed
on *observable classes* (CAMEO root code + visible actors), not internal
action names — a ground assault and a long-range strike on the same pair
are one war signal in the news — and because both the domain and GDELT are
CAMEO-coded, an indicator is a runnable query against the data feed, not
just prose.

### 3.6 Validation: a calibration ledger and a backtesting harness

Two harnesses make the system falsifiable:

- **Calibration ledger** (`tests/test_calibration.py`, 33 facts): stylized
  facts about the world asserted as *reachability* tests against the
  domain — deterrence orderings, war endurance, patronage mechanics,
  sanction pain and capacity, two-track and dependence behaviour — probed
  with a plan simulator against frozen grounded snapshots. Facts the
  current constants get wrong are recorded as strict expected-failures
  documenting the miscalibration; a retune that fixes one turns it into a
  hard failure, forcing the ledger to stay honest. All 33 are currently
  green.
- **Backtesting harness** (`src/backtest.py`): ground at a historical date
  T, generate, reground at T+Δ, and score the portfolio against the
  realized world — ensemble verification, not point accuracy: which
  stratum reality landed in, ladder distance to the *nearest* future,
  **skill** versus the "nothing changes" persistence baseline, per-dyad
  move coverage, and indicator firing (was each future's tripwire event
  class actually observed in the realized interval?).

### 3.7 Delivery

A command-line pipeline (`src/main.py`) and a small web application
(`app/`, Docker-deployable) with curated preset baskets (Russia–Ukraine &
the NATO flank; Taiwan strait; Korean peninsula), input caps that keep any
job to a few minutes of CPU, and a job queue.

## 4. Results and examples

### 4.1 A worked toy example

On the three-country toy problem (alden, a status-quo major power, economy
8; borvia, a revisionist middle power with a discontented population,
economy 5; cedra, a small state allied to alden, economy 3), one generated
`war`-stratum future (horizon 10):

```
 1. demand(borvia, alden)              borvia opens the dispute
 2. threaten(borvia, alden)            hostile; channels close
 3. mobilize(alden, borvia)            alden arms: 8->7
 4. strike(alden, borvia, borvia-pop)  legal as a SURPRISE attack — borvia
                                       never mobilized; war sows discontent
 5. back-ally(cedra, borvia, alden)    cedra sides with its warring ally
 6. protest(borvia-pop, borvia)        borvia's streets fill
 7. impose-sanctions(cedra, borvia)    legal ONLY because war attrition
                                       dragged borvia (3) into little
                                       cedra's weight class: 3+2>3 passes
                                       where 3+2>5 had failed
 8. mobilize(cedra, borvia)            cedra arms: 2->1
 9. provide-aid(alden, cedra)          the patron tops up its mobilized ally
10. crackdown(borvia, borvia-pop)      borvia represses the unrest
```

Every layer is visible: the strands chain (strike → discontent → protest →
repression: a war abroad becoming a police state at home in three causal
steps), and the gates do work you can point at — the strike fires through
the surprise branch of the deterrence gate, and cedra's sanctions package,
inadmissible against pre-war borvia, becomes legal exactly because two
rungs of war attrition dragged borvia into cedra's weight class.

### 4.2 A grounded portfolio

Grounded on the reported world of July 2026 (USA CHN RUS UKR POL BLR —
the standing Russia–Ukraine war, the NATO flank, standing sanctions
regimes), the system generates eight futures across the four delta strata
in ~80 seconds. One new-war future escalates the Russia–China relationship
from trade partnership to open war, and the narration renders the v7
economics precisely:

> "Russia sanctions China, its own economic lifeline, paying a premium to
> cut a tie it depends on (economy: China now 8, Russia now 4). Russia
> launches long-range strikes against China: open war…"

and closes with its computed tripwire:

> **Watch for.** A fresh Ukraine sanctions package against Belarus
> (CAMEO 17, Ukraine→Belarus; event 2 of this future) — seen in no other
> future in this set.

In the July 2026 portfolio, all eight futures received fully-unique
indicators — the portfolio discriminates cleanly in observable terms.

### 4.3 A backtest window

A real backtest (grounded 2026-07-01, realized 2026-07-10, eight futures):
reality landed in the *escalation* stratum, which the portfolio had
populated; two of the three realized dyad moves were anticipated in the
correct direction by some future (the missed move: Poland–USA
neutral→tense); and the nearest future beat the persistence baseline with
skill +1. A single window proves little — the harness exists precisely to
sweep many windows — but the machinery runs end-to-end on real data and
produces auditable reports.

## 5. Challenges we overcame

1. **Diversity that collapses into near-duplicates.** Early portfolios
   padded timelines with vacuous steps and re-orderings of the same story.
   Resolved *in-solver*: no-vacuous-steps and causal-justification
   constraints, full-horizon enforcement, and behaviour signatures that
   deliberately exclude step ordering.
2. **Padding cycles vs genuine flare-ups.** Calm futures used to fill with
   demand→negotiate→demand oscillations. A hard "no dyad revisits a level"
   constraint would also kill real ceasefire-then-flare-up arcs — the
   resolution is a *soft* re-entry penalty, so the acyclic representative
   wins unless the behaviour class itself demands a flare-up.
3. **A single relation ladder could not say "tense but trading".** The
   US–China shape was inexpressible until v6 split relations into the
   security ladder plus an orthogonal trade tie — which also made
   decoupling futures their own behaviour classes.
4. **Economic miscalibration, caught by the ledger.** The original
   GDP-only capability ladder ordered Poland above Russia (nonsense for
   deterrence); mobilizing could make a peer *more* attackable
   (self-defeating armament); and −2 sanction packages disarmed a major
   power in three events. All three were documented as expected-failure
   tests, then fixed in one retune — a milex-weighted blend, a +1
   deterrence margin, −1 packages — whose correctness is exactly the
   ledger turning green. The method ("retune against the harness, not by
   eye") outlived the fix.
5. **Boolean economics had no direction.** "Who needs whom more" was
   inexpressible. Resolved at zero behaviour-space cost: dependence as a
   curated *static* trait read only by the sanction gates, with the cost
   profiles action-split (the encoding has no conditional effects) — a
   dominant partner can now strangle a dependent minnow alone, and
   sanctioning your own supplier costs you more than them.
6. **Sanctions were the one power tool every country wielded equally.** A
   hostile minnow could shave a superpower point-for-point. Resolved with
   a capacity gate — initiating a package needs the economic weight to
   squeeze — plus a retaliation exemption, because counter-sanctions from
   below are real answered behaviour and a bare gate would silently kill
   every mutual sanction exchange between unequal countries.
7. **Real-data grounding falsified toy-world gates.** Mediation demanded
   neutral brokers (none exist toward Russia); alliance support demanded
   neutrality toward the aggressor (locking the USA out of its own ally's
   war). Both gates were redesigned; both corrections came *from*
   grounding, vindicating the decision to generate from the reported world.
8. **Numeric effects punched a hole in the padding defenses.** Actions
   with numeric effects are exempt from the no-vacuous-steps check, so
   re-mobilizing and peacetime aid-spam were admissible filler. Closed
   with explicit guards: re-mobilization is inadmissible, and the aid tap
   stays open only for a mobilized (wartime) receiver.
9. **Stratification went vacuous on a grounded world.** "Some dyad at
   war" is trivially satisfied when a war is inherited from the initial
   state. Resolved with *delta* strata defined relative to the initial
   world (new-war / escalation / resolution / frozen), which partition the
   final-state space and preserve cross-run diversity.
10. **Media-volume bias in unrest detection.** Absolute protest counts
    only ever flagged the country with the loudest media (invariably the
    USA). Resolved by normalizing protest volume as a share of each
    country's total event volume.
11. **Indicator identifiability.** Computing "what separates this future"
    on internal action names would produce tripwires the news cannot
    distinguish (a strike vs an invasion between the same pair). Resolved
    by computing on observable classes — CAMEO root plus visible actors,
    direction dropped for mutual events — making every indicator a
    runnable query against GDELT.
12. **Silent plan-key corruption.** The SMT compilation splits
    disjunctive-precondition actions into indexed variants; a parsing
    mismatch silently corrupted the event-arc signature once. Resolved
    with a single shared parser for grounded keys, and the incident is
    recorded so the trap is not re-dug.

## 6. Challenges we did not overcome

Reported honestly, with the current best understanding of each.

1. **The trade tie has no intensity.** Severing a deep tie (US–China
   scale) is one move, like severing a thin one, so *partial* versus
   *full* decoupling are not distinct behaviour classes. A second tie
   level is designed but deliberately deferred: it costs a tracked fluent
   per dyad in the diversity signature, and we gated adoption on backtest
   evidence that realized partial-decoupling moves are unrepresentable.
2. **The horizon has no timescale.** Ten events is not ten days or ten
   weeks; the mapping from horizon to calendar time is unknown. The
   backtest's Δ-sweep (14/30/60 days) is the designed probe, but the
   question is empirically open.
3. **Snapshot grounding has no momentum.** The initial state knows where
   every dyad *is*, not which way it is moving: a hot escalation and a
   cooling détente that land on the same status are indistinguishable, so
   futures can reverse an active trend at zero cost. The identified fix —
   explaining the recent event *sequence* as a plan prefix
   (plan-recognition-as-planning, after Sohrabi et al.) with unreliable
   observations discarded at cost — is designed but not built; it is the
   largest single piece of future work.
4. **Economies are points, not dollars.** The capability ladder is
   logarithmic and its action costs are hand-set to make the stylized
   facts hold; a point reads as "one more costly move affordable", and
   economies can go negative under sustained offensives (read: collapse).
   The harness pins *orderings*, not units.
5. **Solver scaling.** SMT solve time grows with the dyad count
   (n(n−1)/2 relation fluents) and horizon; the web application caps
   inputs at six countries and horizon 12, with a 30-minute job timeout.
   Regional baskets work; a 20-country grounding does not.
6. **No likelihoods, by design — but the question keeps being asked.** The
   FBI loop returns one representative per class; class prevalence is
   meaningless as probability, and we refused to fake it. The honest
   substitutes are stratum labels and backtested skill, but users of
   scenario products routinely want "how likely is this one?", and the
   system deliberately will not answer.
7. **Curated tables are editorial.** Adjacency, alliances, revisionism,
   trade partnerships, dependence directions, and standing sanctions are
   hand-maintained judgment calls — reproducible and versioned, but a
   different analyst would defend different entries. Data-deriving them
   (e.g. dependence from IMF trade shares) remains open.
8. **Validation breadth.** One backtest window ran end-to-end with
   positive skill; systematic multi-window, multi-region sweeps — the
   evidence that would let us claim forecasting value rather than
   demonstrate machinery — have not yet been run.
9. **An agent-rationality strand was explored and abandoned.** A parallel
   effort to label futures by the game-theoretic rationality of each
   actor's moves (an agent-based-modelling bridge) was dropped: it fought
   the coverage-first philosophy and duplicated the plausibility layer's
   role. The MaxSMT soft rules are the plausibility model, full stop. We
   record this as a scope decision reached the hard way rather than a
   defeat, but the grant proposal's original ambition on this point was
   not met.
10. **Model scope.** Sub-state and non-state actors, international
    organizations, and issue-area economics (energy, technology, finance)
    are outside the model. Issue areas were declared an explicit
    *non-goal* — the strata never read which sector decoupled, so the
    added state would multiply behaviour classes with reader-invisible
    distinctions.

## 7. Outputs and deliverables

- **World model**: `src/cameo-v7/` — the CAMEO-abstracted domain (seven
  archived design iterations, v3–v7, with change rationale in headers).
- **Generation pipeline**: `src/main.py`, behaviour dimensions
  (`src/bspace_dims.py`), MaxSMT plausibility layer (`src/fbi_ext.py`).
- **Grounding**: `src/gdelt_grounding.py` — GDELT→PDDL with calibrated
  thresholds, curated trait tables, and a reproducibility cache.
- **Narration**: `src/narrate.py` — deterministic analyst briefs with
  leading indicators.
- **Validation**: `tests/` — 50 tests including the 33-fact calibration
  ledger; `src/backtest.py` — the ensemble-verification harness with
  indicator-firing metrics; `backtests/` — reproducible window reports.
- **Application**: `app/` — web front-end with preset crisis baskets,
  Docker deployment.
- **Documentation**: `THEORY.md` (the full design rationale, ~500 lines),
  `README.md` (operations).

## 8. Future directions

In priority order: (i) **plan-recognition grounding** for momentum-aware
initial states — the observation-mapping plumbing built for indicator
scoring is its first half; (ii) an **explanation-cost adequacy metric** —
can the domain explain the realized T→T+Δ delta as a plan at all, and
which observations must be discarded to do so (the residue localizes
missing dynamics); (iii) **multi-window backtest campaigns** across
regions and Δ values, now that the harness and metrics exist; (iv)
**per-country interest profiles** as additional MaxSMT soft rules
(self-preservation, dependence prudence, ally solidarity) so class
representatives act in character; (v) trade-tie **intensity**, if and only
if backtests demonstrate unrepresentable partial-decoupling moves.

## 9. References

- Gerner, D., Schrodt, P., et al. — *CAMEO: Conflict and Mediation Event
  Observations* event ontology.
- Leetaru, K. & Schrodt, P. (2013) — *GDELT: Global Data on Events,
  Location and Tone*.
- Sohrabi, S., Riabov, A., Udrea, O. (2017) — *State Projection via AI
  Planning*, AAAI-17.
- Sohrabi, S., et al. (2018) — *An AI Planning Solution to Scenario
  Generation for Enterprise Risk Management*, AAAI-18 (the Scenario
  Planning Advisor; source of the leading-indicator signpost idea).
- de Moura, L. & Bjørner, N. (2008) — *Z3: An Efficient SMT Solver*.
- The behaviour-planning / Forbidden Behaviour Iteration toolkit
  (`pyBehaviourPlanningSMT`) underlying the diverse-planning loop.
