# scenario search

An independent implementation of

> Steinmann, P., Verstegen, J., van Voorn, G., Roman, S., & Ligtenberg, A.
> (2025). **Scenario search: finding diverse, plausible and comprehensive
> scenario sets for complex systems.** *Socio-Environmental Systems
> Modelling*, 7, 18823. <https://sesmo.org/article/view/18823>

built so that polyscene can be tested **against** it: same question, same
three criteria, same admissible space, one table.

## The method

Two steps, and the whole argument is the order they come in.

**Step one — the boundary.** Run a many-objective search over the
uncertainties twice: once maximising every outcome indicator, once
minimising every one. Each returns a Pareto front; together the two
fronts bound the region of outcome space the model can actually reach.
The paper calls it the **Pareto hull**. Everything on it is attainable by
construction, and it is the outer edge of what is attainable.

**Step two — the spread.** Choose k points on that hull as far from each
other as possible — maximising the **minimum** pairwise distance, so no
two chosen scenarios can be close even if the rest are far.

Constraining the choice to the boundary *before* spreading over it is
what gets diversity, plausibility and comprehensiveness at once. Spread
first and check plausibility after, and you get sets that are diverse
because they contain futures the model cannot produce. Choose from the
interior, and you get sets that say nothing about the range.

## Layout

| file | job |
|---|---|
| `method.py` | the two steps: `pareto_hull` / `hull_from_points`, then `maximin`. The argument above, at length |
| `moea.py` | epsilon-NSGA-II — the epsilon-box archive, epsilon-progress, and the restarts that get a search off a plateau |
| `criteria.py` | diversity, plausibility, comprehensiveness, and the comparison that reads them together |
| `alternatives.py` | the three methods the paper compares against: scenario matrices, generic archetypes, clustering (plus the k-means behind the third) |
| `space.py` | what the method is posed over: parameters, indicators, the model between, and replication |
| `geometry.py` | shoelace area, and the ring ordering that makes a polygon out of a point set |
| `schelling.py` | the paper's case study, reimplemented against plain Python |
| `bridge.py` | **the door polyscene comes in through** — a run's tellings as points in outcome space |
| `main.py` | replicates the paper's comparison from the model up |
| `against_polyscene.py` | puts the engine and the method on the same three criteria |
| `reference/` | the authors' own Pareto fronts, sweep, and published criterion values |

Nothing here imports polyscene, and `bridge.py` reads ledger JSON and
plain feature dictionaries rather than engine objects — so the baseline
stays a baseline and can be pointed at anything that emits points.

The only dependency is numpy. The paper runs its search through Platypus
and the EMA Workbench and its model on Mesa; none of the three is
required here, and `moea.py` and `schelling.py` are why.

## Is it the same method?

The authors published their data and their notebook under MIT, so this
is checkable rather than arguable. `reference/` carries their two Pareto
fronts, their 3000-run parameter sweep, and the criterion values their
notebook printed; `tests/test_scenario_search.py` asserts this package
reproduces them.

**Eleven of the twelve published criterion values reproduce exactly**
(to nine decimal places for diversity and plausibility), along with the
maximin selection, its separation, and the hull area:

| | published | here |
|---|---|---|
| maximin selection (k=4) | rows 0, 3, 4, 16 | same |
| maximin separation | 0.6845747251 | 0.6845747251 |
| Pareto hull area | 74.8604010 | 74.8604010 |
| diversity, all four methods | — | exact to 1e-9 |
| plausibility, all four methods | — | exact to 1e-9 |
| comprehensiveness, three of four | — | exact |

**The twelfth does not, and the disagreement is in the paper's favour.**
The notebook fixes each method's polygon vertex order by hand. For
`scenario matrices` the order it chose — C, A, B, D — traces a
*self-intersecting* quadrilateral: edges C–A and B–D cross, so the
shoelace formula returns the difference of two triangles rather than
their sum. It reports 13.90 where those four points enclose 17.42, and
all four are on their own convex hull, so there is no reading under
which the smaller figure is the area they span. Comprehensiveness for
scenario matrices is therefore **23.3%**, not 18.6%.

This package orders every scenario set by angle about its own centroid
(`geometry.ring`), which reproduces the notebook's hand-chosen ordering
for the other three methods and fixes the fourth. The correction changes
a number and not the conclusion: scenario matrices remain last on
coverage, and scenario search still leads on diversity and coverage at
no cost in plausibility. Both numbers are pinned in the suite, so a
future drift is loud.

Two smaller notes, both documented where they live:

* **Normalisation.** The notebook max-normalises both indicators inside
  step two, and in the criteria section divides the patch count by its
  maximum while leaving the happiness share alone. `Outcome.scale` makes
  the choice explicit — declare it for an indicator that already has one,
  leave it unset to take it from the data — and both readings are
  asserted. They select the same four scenarios and differ in the fourth
  decimal of the separation.
* **Patch counting.** The reference labels components on a flat grid and
  merges labels across the edges pairwise, which does not merge
  transitively. `schelling.count_patches` finds components on the torus
  directly, which is what both are measuring.

## Replicating the case study

```sh
venv/bin/python baselines/scenario_search/main.py            # the paper's budget
venv/bin/python baselines/scenario_search/main.py --quick    # minutes, for the pipeline
```

The paper's budget is 3000 swept points and 10,000 function evaluations
per direction, every evaluation the mean of ten replications — 230,000
model runs. Results land in `experiments/scenario-search-2025/`.

## Testing polyscene against it

This is the point of having the baseline in the tree.

Scenario search is posed over a simulation model: a box of uncertain
parameters, a mapping to numeric indicators, a sweep establishing what is
attainable. polyscene has none of those — it has a world, a solver, and
tellings carrying a `feature(Axis, Value)` vector. What the two share is
the only thing the criteria need: **points in an outcome space, and
evidence about which points are attainable.**

| the paper | polyscene |
|---|---|
| uncertainty space | the world the topic declares |
| a parameter setting | a telling |
| outcome indicators | chosen feature axes |
| the 3000-run parameter sweep | the tellings the world admits |
| the Pareto hull | the boundary of that cloud |
| a scenario | a telling, read on those axes |

`bridge.contest` does the whole comparison in one call: it reads the
engine's run as points, takes the cloud of admitted tellings as the
attainability evidence, has scenario search choose k scenarios from the
*same* cloud's boundary, and scores both.

```sh
venv/bin/python baselines/scenario_search/against_polyscene.py --list-axes
venv/bin/python baselines/scenario_search/against_polyscene.py \
    --axes dyads_touched,net_stance_drift --k 4
```

The comparison is meaningful because both methods choose from the same
admissible set. Any difference is a difference in what they choose
**for**: polyscene picks by its objective stack and bans repeats on the
spread axes; scenario search picks the corners of the reachable region
and spreads over them.

Two of the paper's four methods do not transfer, and are not reported
rather than being reported as zero. **Scenario matrices** need a box of
uncertain inputs to take the corners of, and polyscene has a world, not a
parameter box. **Generic archetypes** need an analyst to name outcome
levels a priori — available via `archetypes=`, but that is the analyst's
input, not the engine's. **Clustering** does transfer and is included by
default.

## What the comparison can and cannot say

* **Comprehensiveness is a plane area**, so it is defined for exactly two
  indicators, as in the paper. `contest` takes two axes for that reason.
* **Plausibility is only as good as the cloud.** For the paper the cloud
  is a 3000-run sweep; for polyscene it is however many tellings you put
  in. A thin cloud flatters everybody. Every telling polyscene produced
  is by construction admissible, so the engine scores 1.0 on plausibility
  whenever it is scored against a cloud containing its own output — that
  is a true statement about the engine and a weak test, and both should
  be said out loud.
* **The choice of axes is the analyst's**, and it is not neutral. The
  engine's own README makes the same point about spread axes: which axes
  are worth spreading on is unmeasured. Two methods compared on axes
  neither was optimising for are being compared on the analyst's guess.
* **Symbolic axes need a coding.** `bridge.code` refuses to invent an
  order over `{mediated, mutual, imposed}`, because an invented order
  puts an invented distance into all three criteria and nothing
  downstream can see it. Pass `coding={axis: ordinal([...])}` or choose a
  numeric axis.

## Provenance

`reference/` is derived from <https://github.com/steipatr/scenario-search>
(MIT), the authors' own repository for the paper: `pareto_max.csv` and
`pareto_min.csv` are their step-one output, `sweep.csv` their parameter
sweep, and `published.json` the scenario sets and criterion values their
notebook printed. The code in this directory is a reimplementation from
the method as described and as evidenced by that repository, not a port
of it.
