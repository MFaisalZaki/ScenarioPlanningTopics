# FBI approach — diverse geopolitical scenario generation

Anticipating future geopolitical situations by generating *diverse* futures
with the FBI (Forbid-Behaviour-Iterative) planner from
[pyBehaviourPlanningSMT](https://github.com/MFaisalZaki/pyBehaviourPlanningSMT).

See [THEORY.md](THEORY.md) for the underlying theory — the world model, the
SMT encoding, behaviour-space diversity, the FBI loop, and how scenarios are
shaped — with a worked example.

## Pipeline

```
GDELT event data ──(gdelt_grounding.py)──> problem-real.pddl    [optional]
                                               │
cameo-toy v5 domain + problem ──(FBI + MaxSMT, horizon planning)──> k diverse futures
                                     │
    behaviour space: final dyad-status vector + decisive-event arcs
                     (bspace_dims.py)
    scenario shape: full horizon, no vacuous steps, severity strata
                    (absolute, or delta against a grounded initial state)
    plausibility:   soft penalties pick each class's most plausible
                    representative (fbi_ext.py)
                                     │
              prose briefs (narrate.py, template rendering)
                                     │
                  src/scenarios.json + src/briefs.md
```

- **Diversity** is over the behaviour space: two futures are different when
  they end in different dyad-status vectors (final-state diversity, by
  design). Dyads are tracked symmetrically — one direction per country pair —
  which the domain backs with an invariant: every action updates both
  directions of a dyad, so relations are mutual by construction. The
  signature additionally records the decisive-event arcs (`EventArcs`,
  always on) — who ever invaded/struck whom, who backed an ally or joined
  a war, and how each domestic crisis resolved (concede/crackdown/divert)
  — so futures must differ as *stories*, not only as end-states.
- **Plausible representatives** (`fbi_ext.py`): within a behaviour
  class the SMT solver would return an arbitrary model — which is how a
  broke country ends up gifting aid to a superpower. Generation therefore
  runs on `z3.Optimize` with weighted soft penalties on situationally
  absurd moves (aid against the economic gradient, gifting mid-war to
  non-allies, diversionary disputes with one's own ally, sanctions from an
  empty treasury) and on narrative padding (relation flip-flops pay per
  re-entry, so cycles lose to acyclic stories); every hard guarantee
  (diversity, shape, strata) is
  untouched, but each class is represented by its most plausible
  trajectory. Always on: `init_fbi()` wires the penalty layer into every
  planner at startup.
- **Scenario shape** (`ScenarioShape` in `bspace_dims.py`, constraint-only —
  it never enters the behaviour signature): the SMT solver would otherwise
  return the *easiest* model per behaviour class, i.e. 1–3-event futures
  padded with idempotent moves. Three constraints fix that — every step must
  fire an action (the encoder denies gaps, so pinning the last actionable
  step fills the horizon), every fired action must change the state, and
  every fired action must be **justified**: an effect it flipped is either
  read by a later action while still holding or persists to the final state,
  so effects overwritten unread cannot occur (see THEORY.md §6).
- **Severity strata**: generation runs once per stratum over the final
  state, so a small k spans peace to war instead of clustering on whatever
  the solver finds cheapest. From an all-neutral start the strata are
  absolute — `war` (some dyad in-conflict), `crisis` (hostile, no
  conflict), `calm` (nothing above tense). For a grounded, non-neutral
  world absolute strata are vacuous (an inherited war satisfies "some dyad
  in-conflict" with zero war events), so `--strata auto` switches to
  **delta strata** relative to the initial state: `new-war` (a dyad newly
  at war), `escalation` (some dyad above its initial level, no new war),
  `resolution` (nothing escalated, a standing war ends), `frozen` (nothing
  escalated, standing wars endure). Either scheme partitions the
  final-state space, so the union of runs stays behaviour-diverse.

## The domain (cameo-v7)

`src/cameo-v7/domain.pddl` is a simplified geopolitical event domain based on
the CAMEO event ontology, with a security ladder per dyad
(neutral ↔ tense ↔ hostile ↔ in-conflict), an orthogonal economic track
(`partners` — standing trade ties), mediation and ceasefire de-escalation
paths, and a domestic protest strand. Five things make countries behave
less like interchangeable automata:

1. **Reciprocity** — war, threats and detentes are mutual (symmetric-by-
   invariant relations); the action's parameter order records who initiated.
2. **Heterogeneous countries** via static traits: `major-power` grants
   long-range `strike` reach, `adjacent` gates ground `attack`, `allied`
   enables `back-ally` (siding with a warring ally: the political jump to
   hostility) and `join-war` (entering the war itself — the third
   war-entry gate besides a border and strike range), `revisionist`
   gates who initiates disputes from neutral. Status-quo countries escalate
   only in response: `condemn` (repression abroad), `back-ally`, `divert`,
   or counter-escalation once a dyad is already tense.
3. **Interacting strands** — sanctions, invasion and sustained offensives sow
   `discontent` in the target's population; a leader facing protests can
   `divert` (diversionary escalation: pick a foreign dispute to rally the
   public).
4. **Costs and deterrence** via one numeric fluent, `(economy ?c)`:
   mobilizing needs economy ≥ 2 and costs 1 (guns vs butter; the adversary
   parameter licenses the mobilization — the war footing itself is
   national and fungible across fronts); attacking a
   *mobilized* defender requires a clear margin (economy > target's + 1 —
   a mobilized defender fights at a premium, so arming never makes a peer
   more attackable), while unmobilized targets can be surprise-attacked;
   the margin also gates `join-war`, so an ally without it is deterred
   from direct entry and can only fund the war — patrons fund, peers
   fight; `attack`/`strike`/`join-war` drain both sides and the `offensive` action grinds an
   ongoing war until the floor is unaffordable — wars burn out, and "who
   blinks first" becomes a matter of reachability; a fresh sanctions
   package costs both sides 1 (standing regimes are priced into the
   grounded economies), so strangling a rival below the war floors takes a
   coalition or a minnow target — and *initiating* a package needs the
   weight to squeeze (economy within 2 below the target's, or better),
   so a hostile minnow cannot shave a superpower unprovoked, while
   answering a standing package stays open at any weight
   (counter-sanctions are retaliation, not initiation); `provide-aid`
   transfers a point, so a patron can prop up an ally's war chest — the
   first transfer establishes the trade tie without moving the security
   ladder, and the tap stays open only while the receiver is mobilized
   (sustained wartime patronage, no peacetime aid-spam). De-escalation
   stays free: the exhausted party can always blink.
5. **Two-track relations** — the security ladder and the trade tie are
   orthogonal, so "cooperating on trade while militarily tense" (US–China)
   is expressible. Aid and `forge-ties` establish partnerships; sanctions
   and war sever them, so *decoupling* is an explicit event with a lasting
   mark in the end state; trade partners of both sides can broker talks;
   and the behaviour signature tracks `partners`, so coupled and decoupled
   end-states are different futures by construction. The tie also carries
   *dependence asymmetry* (v7): a directed static trait,
   `(dependent ?a ?b)` — "?a's economy leans on ?b", curated where the
   asymmetry is stark — routes the severing through asymmetric variants:
   `sanction-dependent` (cutting off a partner that depends on you —
   the dependent loses 2 to the imposer's 1: leverage, enough for a
   dominant partner to strangle a dependent minnow alone) and
   `sanction-supplier` (sanctioning the partner *you* depend on — the
   imposer loses 2: self-harm at a premium). Where a dependence direction
   is on record the symmetric package is inapplicable, so the cost
   profile is forced; entangled peers (US–China, stark both ways) get no
   entry and keep symmetric pain.

Problem conventions (see `src/cameo-v7/problem.pddl`): initialise every
dyad's security level in both directions, write
`adjacent`/`allied`/`partners` both ways (`dependent` one way only — at
most one direction per pair), declare one population group per
country, and initialise `(economy ?c)` for every country. The toy problem is a classic buffer-state setup: alden
(status-quo major power, economy 8) and cedra (small state allied to alden,
economy 3 — too poor to war alone unless a patron funds it) surround borvia
(revisionist, domestically unstable, economy 5).

## Run

```sh
./setup.sh                      # venv + pyBehaviourPlanningSMT + pytest
./venv/bin/python src/main.py   # toy problem: 3 countries, all-neutral start
./venv/bin/python src/main.py --gdelt USA CHN RUS UKR POL BLR
                                # ground from real GDELT data, then generate
./venv/bin/python -m pytest tests/   # calibration harness + backtest metrics
./venv/bin/python src/backtest.py --countries USA CHN RUS UKR POL BLR \
    --as-of 2026-06-01 --delta 30    # score a portfolio against what happened
```

Per future, `main.py` prints the stratum, a headline, the event sequence,
and the outcome — the final-state facts that differ from the initial state,
computed by simulating the plan (one direction per symmetric relation). The
set is written to `src/scenarios.json`, and `src/briefs.md` gets the
analyst-readable version: per future a headline, a prose timeline (one
state-aware sentence per event, with economy movements annotated in-line),
a "where it lands" paragraph, and a "watch for" line — the future's
*leading indicator*: the earliest news-observable event (CAMEO root +
actors) that separates this future from every sibling in the set, so an
analyst can tell which future is unfolding as the news comes in — plus a
shared setting paragraph derived
from the problem's initial state (`narrate.py` — deterministic template
rendering, no LLM; the wording layer is separable if one is added later).
CLI flags: `--horizon` (events per future), `--per-stratum` (futures per
severity stratum), `--strata {auto,absolute,delta}`, `--gdelt CC...` with
`--days` and `--as-of` (see below), or a positional problem file. The
justification mode (`outcome`), the tracked event arcs and the MaxSMT
plausibility layer are not CLI-switchable: the first two are set in the
dimension block in `generate()` (`main.py`), the layer in `init_fbi()`;
the stratum definitions live in `pick_strata` in the same script.

### Grounding in real data

```sh
./venv/bin/python src/main.py --gdelt USA CHN RUS UKR POL BLR --days 7
```

`--gdelt` writes `src/cameo-v7/problem-real.pddl` (plus `.json` sidecar),
prints the non-neutral dyads it found, and generates from the world as
reported — one command from event stream to briefs. Country objects in the
emitted problem are named by full name (`united-states`, `russia`, … — see
`COUNTRY_NAMES` in the module), so timelines and briefs read naturally;
the `.json` sidecar and the diagnostics keep the ISO-3 codes, and
`--gdelt`/`--countries` accept either form. The grounding is also
usable standalone (`gdelt_grounding.py --countries ... --out ...`) if you
only want the problem file. It downloads the GDELT daily event exports for the
lookback window (cached in `src/gdelt-cache/`; `--as-of YYYY-MM-DD` anchors
the window for reproducible regeneration), aggregates dyadic events between
the chosen countries (mean Goldstein score, verbal/material-conflict
shares), maps each pair onto the domain's escalation ladder with thresholds
calibrated against known dyads (see the module docstring), reads open
channels off the consult-event share (`(talks a b)` on tense-or-worse dyads
— live-channel dyads like RUS–USA sit near .32, channel-less ones like
RUS–UKR near .13), and detects domestic discontent from within-country
protest volume as a *share* of the country's total event volume (absolute
counts only ever flagged the USA, on media volume alone). On top of the
data-derived relations it emits the v7 conventions from curated tables in
the module (edit them to taste): `major-power`/`adjacent`/`allied`/
`revisionist` traits, standing `(sanctions s t)` regimes, `(partners a b)`
trade ties (the curated `TRADE_PARTNERS` table plus every dyad whose event
signal reaches the 'cooperative' verdict — which folds to neutral on the
security ladder), directed `(dependent a b)` dependence asymmetries from
the curated `DEPENDENT` table, `(economy c)` on a war-capability ladder
(a 2:1 military-expenditure:GDP log blend, tuned against
`tests/test_calibration.py`), one population group per country, and
`(mobilized c)` for countries currently party to a war. The `.json` sidecar records the statistics behind every status plus
the emitted traits. The six-country instance above starts from the RUS–UKR
war as reported, with alliance pairs on both sides (USA–POL, RUS–BLR) —
its futures span war-spreads-west, armed truce, and peace-process arcs,
takes ~80 s.

### Backtesting

```sh
./venv/bin/python src/backtest.py --countries USA CHN RUS UKR POL BLR \
    --as-of 2026-06-01 --delta 30 [--windows 6 --stride 30]
```

Grounds the world at a historical date T, generates the portfolio from
that snapshot, regrounds at T+Δ, and scores the portfolio against the
realized world — ensemble verification, not point accuracy: which delta
stratum reality landed in, the ladder distance from the realized dyad
vector to the *nearest* future, **skill** against the persistence baseline
("nothing changes"), how many realized dyad moves some future
anticipated in the right direction, and **indicator firing** — the
realized interval is scanned for each future's leading-indicator event
class (CAMEO root + actors): did the nearest future's tripwire actually
trip, and do the portfolio's indicators discriminate at all (all firing
every window = too generic). One report (`backtests/<T>+<Δ>d.md`
plus a `.json` sidecar and the grounded problem) per window;
`--windows/--stride` sweeps consecutive windows and prints an aggregate.
The horizon has no timescale, so `--delta` doubles as a probe: sweeping
14/30/60 shows which real-world horizon the generated dynamics correspond
to.

## Layout

| File | Contents |
|---|---|
| `src/cameo-v7/domain.pddl` | cameo-toy v7: two-track relations (security ladder + partners tie) with dependence asymmetry, country traits, cross-strand causality, economy (costs + deterrence) |
| `src/cameo-v7/problem.pddl` | toy problem: alden/borvia/cedra buffer-state setup with economies |
| `src/cameo-v6/` | previous revision: two-track relations without dependence asymmetry |
| `src/cameo-v5/` | previous revision: single-track ladder (cooperative as a ladder level) |
| `src/cameo-v4/` | previous revision: v5 without the numeric strand |
| `src/cameo-v3/` | older revision + the GDELT-grounded problem (stale) |
| `src/bspace_dims.py` | behaviour dimensions: `StatesStatus` (final dyad-status vector), `EventArcs` (decisive-event arcs), `ScenarioShape` (constraint-only: full horizon, no vacuous steps, causal-chain justification, absolute + delta severity strata) |
| `src/fbi_ext.py` | MaxSMT plausible representatives: Optimize-backed behaviour space + situational penalty rules for the cameo domain |
| `src/narrate.py` | scenario → prose brief (deterministic templates, state-aware; works on any problem for this domain) |
| `src/gdelt_grounding.py` | GDELT → `:init` grounding: data-derived relations + curated trait/economy tables (v7 conventions) |
| `src/cameo-v7/problem-real.pddl` | GDELT-grounded instance: USA CHN RUS UKR POL BLR, the world as reported |
| `src/scenario.py` | `Scenario` (one future: plan, simulated trajectory, outcome delta, prose) and `Portfolio` (the collection plus the output documents); leading indicators — the observable-class table and the portfolio-relative "watch for" selection |
| `src/utils.py` | CLI argument parsing |
| `tests/test_calibration.py` | economy-strand calibration ledger: stylized reachability facts probed via the simulator against a frozen grounded snapshot (strict xfails = documented miscalibrations) |
| `src/main.py` | end-to-end: generate k diverse futures, write `scenarios.json` + `briefs.md` |
| `src/backtest.py` | backtesting: ground at historical T, generate, reground at T+Δ, score the portfolio (nearest-future distance, skill vs persistence, move coverage) |

## Notes

- `horizon_planning_mode=True` means goal-free exploration: trajectories run
  to the horizon; the (empty) PDDL goal is trivially satisfied.
- The behaviour dimension requires at least one tracked dyad to leave its
  initial neutral state — the all-neutral do-nothing future is witnessed by
  the empty plan, which the FBI library cannot distinguish from an exhausted
  behaviour space. (Moot while `ScenarioShape`'s `full_horizon` is on, but
  the constraint stays for shape-less runs.)
- Numeric fluents switch the FBI library's compilation path: the task is
  ground with UP's grounder (plus the disjunctive-conditions remover, which
  the deterrence `or` relies on) instead of the Fast Downward reachability
  grounder used for boolean tasks. `StatesStatus` and `ScenarioShape`
  tolerate both: fluents pruned by the reachability grounder are skipped
  (constant false, no diversity), and numeric effects count as state changes
  and lasting marks.
- Without shaping, the FBI loop enumerates cheap behaviour classes first, so
  low-`k` runs skew towards shallow futures — that is what `ScenarioShape`
  and the severity strata counteract.
- The calibration harness doubles as a ledger: facts the current constants
  get wrong are strict xfails naming the miscalibration, so a retune that
  fixes one turns it into a hard failure and the marker comes off. The
  2026-07 retune (milex-blended ladder, the +1 deterrence margin, −1
  sanction packages) cleared the ledger — currently no xfails. Run it
  after touching the domain's numbers or the grounding tables.
