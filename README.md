# FBI approach — diverse geopolitical scenario generation

Anticipating future geopolitical situations by generating *diverse* futures
with the FBI (Forbid-Behaviour-Iterative) planner from
[pyBehaviourPlanningSMT](https://github.com/MFaisalZaki/pyBehaviourPlanningSMT).

See [THEORY.md](THEORY.md) for the underlying theory — the world model, the
SMT encoding, behaviour-space diversity, the FBI loop, and how scenarios are
shaped — with a worked example.

## Pipeline

```
cameo-toy v5 domain + problem ──(FBI, horizon planning)──> k diverse futures
                                     │
    behaviour space: final dyad-status vector (bspace_dims.py)
    scenario shape: full horizon, no vacuous steps, severity strata
                                     │
              prose briefs (narrate.py, template rendering)
                                     │
                  src/scenarios.json + src/briefs.md
```

- **Diversity** is over the behaviour space: two futures are different when
  they end in different dyad-status vectors (final-state diversity, by
  design). Dyads are tracked symmetrically — one direction per country pair —
  which the v4 domain backs with an invariant: every action updates both
  directions of a dyad, so relations are mutual by construction.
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
  state — `war` (some dyad in-conflict), `crisis` (hostile, no conflict),
  `calm` (nothing above tense) — so a small k spans peace to war instead of
  clustering on whatever the solver finds cheapest. Strata are disjoint by
  construction, so the union stays behaviour-diverse.

## The domain (cameo-v5)

`src/cameo-v5/domain.pddl` is a simplified geopolitical event domain based on
the CAMEO event ontology, with an escalation ladder per dyad
(cooperative ← neutral ↔ tense ↔ hostile ↔ in-conflict), mediation and
ceasefire de-escalation paths, and a domestic protest strand. Four things
make countries behave less like interchangeable automata:

1. **Reciprocity** — war, threats and detentes are mutual (symmetric-by-
   invariant relations); the action's parameter order records who initiated.
2. **Heterogeneous countries** via static traits: `major-power` grants
   long-range `strike` reach, `adjacent` gates ground `attack`, `allied`
   enables `back-ally` (joining a war on an ally's side), `revisionist`
   gates who initiates disputes from neutral. Status-quo countries escalate
   only in response: `condemn` (repression abroad), `back-ally`, `divert`,
   or counter-escalation once a dyad is already tense.
3. **Interacting strands** — sanctions, invasion and sustained offensives sow
   `discontent` in the target's population; a leader facing protests can
   `divert` (diversionary escalation: pick a foreign dispute to rally the
   public).
4. **Costs and deterrence** via one numeric fluent, `(economy ?c)`:
   mobilizing needs economy ≥ 2 and costs 1 (guns vs butter); attacking a
   *mobilized* defender requires economic superiority, while unmobilized
   targets can be surprise-attacked; `attack`/`strike` drain both sides and
   the `offensive` action grinds an ongoing war until the floor is
   unaffordable — wars burn out, and "who blinks first" becomes a matter of
   reachability; sanctions cost the target 2 and the imposer 1, so draining
   a rival below the mobilize/attack floors disarms them; `provide-aid`
   transfers a point, so a patron can prop up an ally's war chest.
   De-escalation stays free: the exhausted party can always blink.

Problem conventions (see `src/cameo-v5/problem.pddl`): initialise every
dyad's relation in both directions, write `adjacent`/`allied` both ways,
declare one population group per country, and initialise `(economy ?c)` for
every country. The toy problem is a classic buffer-state setup: alden
(status-quo major power, economy 8) and cedra (small state allied to alden,
economy 3 — too poor to war alone unless a patron funds it) surround borvia
(revisionist, domestically unstable, economy 5).

## Run

```sh
./setup.sh                      # venv + pyBehaviourPlanningSMT
./venv/bin/python src/main.py   # toy problem: 3 countries, all-neutral start
```

Per future, `main.py` prints the stratum, a headline, the event sequence,
and the outcome — the final-state facts that differ from the initial state,
computed by simulating the plan (one direction per symmetric relation). The
set is written to `src/scenarios.json`, and `src/briefs.md` gets the
analyst-readable version: per future a headline, a prose timeline (one
state-aware sentence per event, with economy movements annotated in-line)
and a "where it lands" paragraph, plus a shared setting paragraph derived
from the problem's initial state (`narrate.py` — deterministic template
rendering, no LLM; the wording layer is separable if one is added later).
Knobs at the top of the script: `horizon` (events per future),
`per_stratum` (futures per severity stratum), `justified`, `strata`.

## Paused strands

- **Rationality labelling** (FBI→ABM bridge): labelling each future as
  RATIONAL/IRRATIONAL by solving its final-state delta goal under R2 in the
  sibling `../abm-approach` checkout, plus the `DominatedMoves` behaviour
  dimension (plausibility as a diversity axis). Removed for now — the last
  working version is at commit `b8bc266` (`src/plausibility.py`);
  `DominatedMoves` still lives in `src/bspace_dims.py` but needs a payoff
  callable to be re-enabled.
- **GDELT grounding** (`src/gdelt_grounding.py`): grounds `:init` in real
  event data (mean Goldstein score, quad-class shares, protest volume).
  Paused until the domain model matures; `src/cameo-v3/problem-real.pddl`
  is from the v3-era domain and predates the v4/v5 additions — when resumed,
  the grounding needs to emit `major-power`/`adjacent`/`allied`/`revisionist`
  facts (static lookups by country code), a population group per country,
  and an `(economy ?c)` level (e.g. scaled GDP or CINC-style capability).

## Layout

| File | Contents |
|---|---|
| `src/cameo-v5/domain.pddl` | cameo-toy v5: symmetric escalation ladder per dyad, country traits, cross-strand causality, economy (costs + deterrence) |
| `src/cameo-v5/problem.pddl` | toy problem: alden/borvia/cedra buffer-state setup with economies |
| `src/cameo-v4/` | previous revision: v5 without the numeric strand |
| `src/cameo-v3/` | older revision + the GDELT-grounded problem (stale) |
| `src/bspace_dims.py` | behaviour dimensions: `StatesStatus` (final dyad-status vector), `ScenarioShape` (constraint-only: full horizon, no vacuous steps, severity strata), `DominatedMoves` (paused) |
| `src/narrate.py` | scenario → prose brief (deterministic templates, state-aware; works on any problem for this domain) |
| `src/gdelt_grounding.py` | GDELT → `:init` grounding (paused) |
| `src/main.py` | end-to-end: generate k diverse futures, write `scenarios.json` + `briefs.md` |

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
