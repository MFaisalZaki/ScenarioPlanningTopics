# FBI approach — diverse geopolitical scenario generation

Anticipating future geopolitical situations by generating *diverse* futures
with the FBI (Forbid-Behaviour-Iterative) planner from
[pyBehaviourPlanningSMT](https://github.com/MFaisalZaki/pyBehaviourPlanningSMT),
then labelling each future by whether it is *reachable by rational play*
(the ABM encoding from `../abm-approach`).

## Pipeline

```
GDELT event data ──(gdelt_grounding.py)──> problem.pddl      [optional]
                                               │
cameo-toy domain + problem ──(FBI, horizon planning)──> k diverse futures
                                               │
              behaviour space: final dyad-status vector (bspace_dims.py)
                                               │
each future ──(plausibility.py: delta goal + ABM R2 solve)──> RATIONAL /
                                                              IRRATIONAL
```

- **Diversity** is over the behaviour space: two futures are different when
  they end in different dyad-status vectors (final-state diversity, by
  design). Dyads are tracked symmetrically — one direction per country pair.
  A second dimension, `DominatedMoves`, makes plausibility itself an axis:
  it counts the plan steps whose action is myopically dominated (a strictly
  better-paying same-owner action was applicable), so FBI deliberately
  generates both greedy futures and miscalculation futures, labelled by
  construction. This is the sequential approximation of rationality; the ABM
  R2 check below stays the exact verdict, and the two can disagree
  meaningfully — a plan may use dominated moves while its final state is
  still reachable by a different, fully rational joint path.
- **Plausibility** is game-theoretic: a future is RATIONAL when its final
  state is reachable within the horizon under R2 with compatible
  alternatives — every agent's move a myopic best response among the
  alternatives compatible with what the others fired. UNSAT is a meaningful
  verdict: no sequence of mutually-greedy moves produces that future.
- **Payoffs** (`plausibility.py`) are per-actor utility weights over state
  fluents plus per-action political bonuses, tuned so that escalation is
  individually rational and war pays for a mobilized aggressor, while e.g.
  repressing protesters is strictly dominated by conceding — so repression
  futures come out IRRATIONAL. Tune `STATE_WEIGHTS` / `ACTION_BONUS` to move
  the rational/irrational frontier.

## Run

```sh
./setup.sh                      # venv + pyBehaviourPlanningSMT
./venv/bin/python src/main.py   # toy problem: 3 countries, all-neutral start
```

Per scenario, `main.py` prints the event sequence, the facts it changes, the
verdict, and (when rational) a witness run — who fires what at which tick.
The full set is written to `src/scenarios.json`.

### Grounding in real data

```sh
cd src
../venv/bin/python gdelt_grounding.py --countries USA CHN RUS UKR --days 7 \
    --out cameo-v3/problem-real.pddl
../venv/bin/python main.py cameo-v3/problem-real.pddl
```

`gdelt_grounding.py` downloads the GDELT daily event exports for the
lookback window (cached in `src/gdelt-cache/`), aggregates dyadic events
between the chosen countries (mean Goldstein score, verbal/material-conflict
shares), maps each pair onto the domain's escalation ladder with thresholds
calibrated against known dyads (see the module docstring), and detects
domestic discontent from within-country protest volume. The emitted
`problem-real.pddl` comes with a `.json` sidecar recording the statistics
behind every status.

## Layout

| File | Contents |
|---|---|
| `src/cameo-v3/domain.pddl` | cameo-toy domain: directed escalation ladder per dyad (CAMEO root categories), domestic protest strand, mediation and ceasefire paths |
| `src/bspace_dims.py` | behaviour dimensions: `StatesStatus` (final dyad-status vector), `DominatedMoves` (plausibility as a diversity axis) |
| `src/plausibility.py` | FBI→ABM bridge: simulate a scenario, extract its delta goal, solve under R2, label |
| `src/gdelt_grounding.py` | GDELT → `:init` grounding (real countries, current relations) |
| `src/main.py` | end-to-end: generate k diverse futures, label each, write `scenarios.json` |

## Notes

- The ABM machinery is imported from the sibling checkout `../abm-approach`
  (see its README for the encoding and the R1/R2/R3 rationality levels).
- `horizon_planning_mode=True` means goal-free exploration: trajectories run
  to the horizon; the (empty) PDDL goal is trivially satisfied.
- The behaviour dimension requires at least one tracked dyad to leave its
  initial neutral state — the all-neutral do-nothing future is witnessed by
  the empty plan, which the FBI library cannot distinguish from an exhausted
  behaviour space.
