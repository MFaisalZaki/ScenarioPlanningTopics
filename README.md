# FBI approach — diverse geopolitical scenario generation

Anticipating future geopolitical situations by generating *diverse* futures
with the FBI (Forbid-Behaviour-Iterative) planner from
[pyBehaviourPlanningSMT](https://github.com/MFaisalZaki/pyBehaviourPlanningSMT).

See [THEORY.md](THEORY.md) for the underlying theory — the world model, the
SMT encoding, behaviour-space diversity, the FBI loop, and how scenarios are
shaped — with a worked example.

## Pipeline

```
cameo-toy v4 domain + problem ──(FBI, horizon planning)──> k diverse futures
                                     │
    behaviour space: final dyad-status vector (bspace_dims.py)
    scenario shape: full horizon, no vacuous steps, severity strata
                                     │
                          src/scenarios.json
```

- **Diversity** is over the behaviour space: two futures are different when
  they end in different dyad-status vectors (final-state diversity, by
  design). Dyads are tracked symmetrically — one direction per country pair —
  which the v4 domain backs with an invariant: every action updates both
  directions of a dyad, so relations are mutual by construction.
- **Scenario shape** (`ScenarioShape` in `bspace_dims.py`, constraint-only —
  it never enters the behaviour signature): the SMT solver would otherwise
  return the *easiest* model per behaviour class, i.e. 1–3-event futures
  padded with idempotent moves. Two constraints fix that — every step must
  fire an action (the encoder denies gaps, so pinning the last actionable
  step fills the horizon) and every fired action must change the state.
- **Severity strata**: generation runs once per stratum over the final
  state — `war` (some dyad in-conflict), `crisis` (hostile, no conflict),
  `calm` (nothing above tense) — so a small k spans peace to war instead of
  clustering on whatever the solver finds cheapest. Strata are disjoint by
  construction, so the union stays behaviour-diverse.

## The domain (cameo-v4)

`src/cameo-v4/domain.pddl` is a simplified geopolitical event domain based on
the CAMEO event ontology, with an escalation ladder per dyad
(cooperative ← neutral ↔ tense ↔ hostile ↔ in-conflict), mediation and
ceasefire de-escalation paths, and a domestic protest strand. Three things
make countries behave less like interchangeable automata:

1. **Reciprocity** — war, threats and detentes are mutual (symmetric-by-
   invariant relations); the action's parameter order records who initiated.
2. **Heterogeneous countries** via static traits: `major-power` grants
   long-range `strike` reach, `adjacent` gates ground `attack`, `allied`
   enables `back-ally` (joining a war on an ally's side), `revisionist`
   gates who initiates disputes from neutral. Status-quo countries escalate
   only in response: `condemn` (repression abroad), `back-ally`, `divert`,
   or counter-escalation once a dyad is already tense.
3. **Interacting strands** — sanctions and invasion sow `discontent` in the
   target's population; a leader facing protests can `divert` (diversionary
   escalation: pick a foreign dispute to rally the public).

Problem conventions (see `src/cameo-v4/problem.pddl`): initialise every
dyad's relation in both directions, write `adjacent`/`allied` both ways, and
declare one population group per country. The toy problem is a classic
buffer-state setup: alden (status-quo major power) and cedra (small state
allied to alden) surround borvia (revisionist, domestically unstable).

## Run

```sh
./setup.sh                      # venv + pyBehaviourPlanningSMT
./venv/bin/python src/main.py   # toy problem: 3 countries, all-neutral start
```

Per future, `main.py` prints the stratum, the event sequence, and the
outcome — the final-state facts that differ from the initial state, computed
by simulating the plan (one direction per symmetric relation). The set is
written to `src/scenarios.json`. Knobs at the top of the script: `horizon`
(events per future), `per_stratum` (futures per severity stratum), `strata`.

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
  is from the v3-era domain and predates the v4 traits — when resumed, the
  grounding needs to emit `major-power`/`adjacent`/`allied`/`revisionist`
  facts (static lookups by country code) and a population group per country.

## Layout

| File | Contents |
|---|---|
| `src/cameo-v4/domain.pddl` | cameo-toy v4: symmetric escalation ladder per dyad, country traits, cross-strand causality |
| `src/cameo-v4/problem.pddl` | toy problem: alden/borvia/cedra buffer-state setup |
| `src/cameo-v3/` | previous domain revision + the GDELT-grounded problem (stale) |
| `src/bspace_dims.py` | behaviour dimensions: `StatesStatus` (final dyad-status vector), `ScenarioShape` (constraint-only: full horizon, no vacuous steps, severity strata), `DominatedMoves` (paused) |
| `src/gdelt_grounding.py` | GDELT → `:init` grounding (paused) |
| `src/main.py` | end-to-end: generate k diverse futures, write `scenarios.json` |

## Notes

- `horizon_planning_mode=True` means goal-free exploration: trajectories run
  to the horizon; the (empty) PDDL goal is trivially satisfied.
- The behaviour dimension requires at least one tracked dyad to leave its
  initial neutral state — the all-neutral do-nothing future is witnessed by
  the empty plan, which the FBI library cannot distinguish from an exhausted
  behaviour space. (Moot while `ScenarioShape`'s `full_horizon` is on, but
  the constraint stays for shape-less runs.)
- Trait-gated actions can make a status statically unreachable for some dyad;
  the reachability grounder prunes those fluents and `StatesStatus` skips
  them (they are constant false and contribute no diversity).
- Without shaping, the FBI loop enumerates cheap behaviour classes first, so
  low-`k` runs skew towards shallow futures — that is what `ScenarioShape`
  and the severity strata counteract.
