# polyscene against scenario search

The engine and somebody else's method, asked the same question and
judged on the same three criteria.

The method is the two-step **scenario search** of Steinmann, Verstegen,
van Voorn, Roman and Ligtenberg, *Socio-Environmental Systems Modelling*
7:18823 (2025) — bound the outcome space a model can reach, then spread
k scenarios over that boundary. It is implemented in
[`baselines/scenario_search/`](../../baselines/scenario_search/), which
also carries the check that it *is* the paper's method: the authors'
own Pareto fronts, sweep and published criterion values, and a suite
asserting this implementation reproduces them.

Two runs live here.

    schelling-full.json     the paper's own case study, replicated from
    schelling-full.txt      the model up: does this implementation
                            reproduce the paper's finding?
    polyscene-*.json        the engine in the same comparison, on the
    polyscene-*.txt         shipped horizon sweep

## The paper's case study, replicated

Before the engine can be measured against the method, the method has to
be the method. `baselines/scenario_search/README.md` records the static
check — eleven of the twelve criterion values the authors published
reproduce exactly off their own data. This is the other half: the whole
thing re-run **from the model up**, with nothing of theirs in it.

    venv/bin/python baselines/scenario_search/main.py

3000 swept points and 10,000 function evaluations per direction, every
evaluation the mean of ten replications — 230,000 runs of a Schelling
model, 73 minutes on four cores. Independent implementation throughout:
this repository's epsilon-NSGA-II, its Schelling, its k-means, its own
random seeds. Nothing but the paper's experimental design is shared.

| method | diversity | (paper) | plausibility | (paper) | coverage | (paper) |
|---|---|---|---|---|---|---|
| **scenario search** | **0.904** | 0.910 | 0.983 | 0.989 | **96.5%** | 101.6% |
| scenario matrices | 0.582 | 0.591 | **0.995** | 0.995 | 20.2% | 23.3%\* |
| generic archetypes | 0.705 | 0.694 | 0.905 | 0.909 | 68.1% | 72.1% |
| clustering | 0.733 | 0.734 | 0.989 | 0.989 | 39.0% | 41.7% |

\* the corrected figure; the published 18.6% comes from a
self-intersecting polygon, see the baseline's README.

Every value lands within a few per cent of the published one, and the
paper's finding comes back whole: **scenario search leads on diversity
and on coverage at a plausibility cost of one per cent**, and generic
archetypes are the only method that names futures the model cannot
produce.

The four scenarios it chose are the same four corners of the reachable
region the authors found:

| | this run | the paper |
|---|---|---|
| dense and content | 0.950, 5 → 2.5 patches, 0.942 | 0.898, 4 → 2.2, 1.000 |
| dense and miserable | 0.950, 8 → 8.2, 0.004 | 0.949, 7 → 11.0, 0.041 |
| fragmented and miserable | 0.318, 5 → 140.9, 0.007 | 0.354, 7 → 145.4, 0.000 |
| the middle of the frontier | 0.344, 4 → 86.6, 0.580 | 0.341, 4 → 88.6, 0.562 |

Step one returned 46 maximal and 4 minimal archive points against the
paper's 21 and 4 — a finer-resolved boundary at the epsilons declared in
`schelling.py`, on the same curve.

**One difference worth keeping.** The paper counts three of the four
generic archetypes as beyond the plausibility threshold; this run counts
four. The disputed point is `(100 patches, 0.2 happiness)`, at distance
0.011 from the nearest swept outcome in their sweep and 0.061 in this
one — either side of a threshold of 0.05. Nothing is wrong in either
run: two 3000-point Latin hypercubes simply landed differently near one
corner of a stochastic model's output space. It is a useful reminder
that plausibility is a measurement against a sample, and a scenario
sitting one per cent from the threshold is not meaningfully more
attainable than one sitting one per cent past it.

## What the comparison is

Scenario search is posed over a simulation model — a box of uncertain
parameters, a mapping to numeric indicators, a sweep establishing what
is attainable. polyscene has a world, a solver, and tellings carrying a
`feature(Axis, Value)` vector. What they share is what the criteria
need: **points in an outcome space, and evidence about which points are
attainable.**

| the paper | here |
|---|---|
| uncertainty space | the 2026-01-01 six-power board |
| a parameter setting | a telling |
| outcome indicators | two numeric feature axes |
| the 3000-run parameter sweep | the 120 tellings of `../horizon-sweep-2026-v3/` |
| the Pareto hull | the boundary of that cloud |

So both methods choose from *one* admissible set — every point either
of them can name is a telling the world admits. The difference is only
in what they choose **for**.

    venv/bin/python baselines/scenario_search/against_polyscene.py \
        --axes dyads_touched,net_stance_drift --k 4

The engine's row is the h7 run's first k tellings, in the order its
objective stack ranked them: what asking it for k scenarios gives you.

## The result

Four axis pairs, k = 4, against the 120-telling cloud:

| axes | method | diversity | plausibility | coverage |
|---|---|---|---|---|
| `dyads_touched` × `net_stance_drift` | polyscene | 0.219 | 1.000 | **4.9%** |
| | scenario search | **0.945** | 1.000 | **103.3%** |
| | clustering | 0.407 | 0.932 | 16.2% |
| `coercive_beats` × `conciliatory_beats` | polyscene | 0.287 | 1.000 | 12.5% |
| | scenario search | **0.755** | 1.000 | **87.5%** |
| | clustering | 0.449 | 0.927 | 26.6% |
| `cast_size` × `relation_kinds` | polyscene | 0.245 | 1.000 | 13.3% |
| | scenario search | **0.616** | 1.000 | **70.0%** |
| | clustering | 0.364 | 0.964 | 17.5% |
| `class_variety` × `peak_intensity` | — | — | — | — |

Scenario search wins diversity and coverage on every pair it can be run
on, by a factor of three to twenty. Nobody wins plausibility over the
engine, and nobody can: every telling polyscene produced is by
construction something the world admits, so it scores 1.000 by
definition. That is a true statement about the engine and a weak test,
and both halves should be said out loud.

The fourth pair has no row because the comparison **refuses to run**
there: across all 120 tellings, `class_variety` × `peak_intensity` puts
only three distinct points on the boundary, and a set of four drawn
from three points contains the same scenario twice. That is a finding
about the cloud, not a failure — and it is the kind of finding this
harness exists to surface.

## What the engine's low diversity actually means

Not that the spread failed. The h7 run was asked to spread on four
axes — `protagonist`, `focal_terminal_relation`, `antagonist`,
`third_party_entry` — and **all twenty of its tellings are distinct on
those four**. The ban worked exactly as specified.

The table above measures something else: diversity on axes the run was
never asked about. And there, the twenty tellings collapse:

| axis pair | distinct points, 20 tellings | distinct, the first 4 |
|---|---|---|
| the four spread axes | **20** | 4 |
| `dyads_touched` × `net_stance_drift` | 12 | **3** |
| `coercive_beats` × `conciliatory_beats` | 10 | 4 |
| `cast_size` × `relation_kinds` | 14 | 4 |

Two of the top four tellings sit on the same point of the
`dyads_touched` × `net_stance_drift` plane. They are different stories —
a different protagonist, a different settlement — and on that plane they
are the same scenario.

So the finding is: **the engine's diversity is exactly as wide as the
axes it was asked for, and no wider.** The engine's own README lists
this as an open question — *"which axes are worth spreading on is
unmeasured … the engine says nothing about whether that reads as a
genuinely different future to an analyst"*. This measures it, and the
answer is that the choice of axes carries the whole claim.

The second finding is the one the paper is about, and it survives the
translation to a symbolic generator: **the spread was not anchored to
the boundary.** Banning repeats gets tellings that differ; it does not
get tellings that differ *as much as the world allows*. Scenario search
takes the corners first and spreads between them, and that is where its
three-to-twenty-fold coverage comes from — not from a better search,
but from choosing what to spread over before spreading.

Neither finding says the engine's objectives are wrong. They are
answering a different question: the ban makes each telling new, the
objective stack makes each telling good, and neither is asked to make
the *set* span its world. Whether it should be is the question this
comparison puts on the table.

## Caveats worth keeping

* **The cloud is thin.** 120 tellings across six horizons of one board
  is what this repository has on disk; the paper's cloud is 3000 runs.
  Plausibility in particular is only as sharp as the cloud, and a
  boundary read off a sample reaches only as far as the sample did.
* **Comprehensiveness is a plane area**, so exactly two axes at a time,
  as in the paper.
* **Two of the paper's four methods do not transfer** and are not
  reported rather than reported as zero: scenario matrices need a box of
  uncertain inputs to take the corners of, and generic archetypes need
  an analyst to name outcome levels a priori.
* **The engine was not re-run for this.** The comparison reads shipped
  ledgers. Asking the engine to spread on the numeric axes themselves
  and re-scoring would be the sharper experiment, and it is a solve, not
  a read.
