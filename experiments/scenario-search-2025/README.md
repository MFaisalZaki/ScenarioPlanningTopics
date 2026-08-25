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

## With a simulator: the method's real first step

Everything above runs a *degraded* step one. Scenario search has no
model of the cameo world to search, so `bridge.contest` reads the
boundary off the tellings the engine already produced — a sampled
boundary, which reaches only as far as the sample did.

[`baselines/scenario_search/cameo_sim.py`](../../baselines/scenario_search/cameo_sim.py)
removes that workaround. It is a stochastic generative model of the
same board — the 2026-01-01 six-power instance, its opening ladder, its
class table, its escalation levels — parameterised by five **driving
forces** and the horizon:

    escalation    how readily the board reaches for coercion
    reciprocity   how strongly a beat answers the one before it
    polarisation  whether pressure concentrates on hot dyads or spreads
    third_party   how often an outside power is drawn in
    volatility    how readily the board swings sign
    horizon       how far out the window looks

A run costs 0.12 ms, so the paper's budget — 3000 swept points and
10,000 evaluations per direction, every one a ten-run mean — takes about
a minute. And because there is now an input box, **two of the paper's
four methods that could not transfer now can**: scenario matrices have
corners to take, and every method can be compared on one world.

    venv/bin/python baselines/scenario_search/against_cameo.py

**The simulator is a surrogate, and that is the experiment.** It
respects the ladder and a coarse intensity ceiling and nothing else: it
charges no implausibility, and it needs no driver for a thaw. So every
scenario set is scored twice, under one normalisation — once against
the simulator's own cloud and hull, and once against the tellings
polyscene *admits*. Diversity is identical in both, since it depends
only on the scenarios and the scale.

### `coercive_beats` × `conciliatory_beats`, k = 4

| | diversity | plausibility | coverage | | plausibility | coverage |
|---|---|---|---|---|---|---|
| | | *on the simulator* | | | *on the world* | |
| polyscene | 0.126 | 0.972 (2 out) | 4.6% | | **1.000** (0 out) | 12.5% |
| scenario search | **0.668** | **0.997** (0 out) | **100.0%** | | 0.847 (**4 out**) | 270.8% |
| scenario matrices | 0.373 | 1.000 (0 out) | **0.0%** | | 0.913 (2 out) | 0.0% |
| generic archetypes | 0.474 | 0.938 (2 out) | 76.9% | | 0.860 (3 out) | 208.3% |
| clustering | 0.258 | 0.991 (0 out) | 15.9% | | 0.937 (2 out) | 43.1% |

**On the simulator's terms the paper's finding reproduces on a
completely different world**: scenario search leads diversity and
coverage at essentially no plausibility cost, and it beats the engine's
own set five-fold on diversity and twenty-fold on coverage.

**On the world's terms it inverts.** Every one of its four scenarios
lies beyond the plausibility threshold against what polyscene admits —
distances 0.059, 0.059, 0.377, 0.295 — and its "coverage" reads 270.8%,
which is not coverage at all. It is *escape*: the polygon is larger than
the reference because the points are outside the reachable region, not
because they span it. polyscene stays at 1.000 with nothing out, which
it cannot help doing.

So: **a scenario method built on a surrogate buys its diversity and its
coverage with scenarios the real world model would refuse to tell.**
That is the paper's own generic-archetypes finding, reproduced with a
model behind it rather than an analyst's guess — which is the harder
version, because a model looks like evidence.

### The scenario matrix collapses to a line

The 2x2 on `escalation` x `third_party`, with the other forces at their
midpoints, produces:

    coercive  conciliatory      sum
        1.70          6.30     8.00
        1.90          6.10     8.00
        6.60          1.40     8.00
        6.20          1.80     8.00

Every cell sums to exactly the horizon. With the window length held
fixed the two indicators partition the beats between them, so the four
corners of the input box map onto a *line* in outcome space, and the
matrix spans an area of zero. That is the paper's critique of
input-space matrices in its sharpest available form: the corners of the
inputs need not map anywhere near the corners of the outputs, and here
they map to a degenerate set.

### `dyads_touched` × `net_stance_drift`, k = 4

| | diversity | plaus. (sim) | cover (sim) | plaus. (world) | cover (world) |
|---|---|---|---|---|---|
| polyscene | 0.151 | 0.990 (0 out) | 2.6% | **1.000** (0 out) | 4.9% |
| scenario search | **1.381** | 0.820 (4 out) | **100.1%** | 0.761 (4 out) | 186.6% |
| scenario matrices | 0.737 | 0.982 (0 out) | 54.0% | 0.827 (3 out) | 100.7% |
| generic archetypes | 0.393 | 0.946 (2 out) | 22.0% | 0.861 (3 out) | 41.0% |
| clustering | 0.469 | 0.993 (0 out) | 5.4% | 0.878 (4 out) | 10.0% |

This pair adds a finding about the method's own metric set: scenario
search scores four implausible **on the simulator's own terms**. The
boundary is found by *search* and the cloud by *sampling*, so the hull
reaches past the 3000-point sweep — and plausibility-against-a-sweep
then penalises the very boundary step one exists to find. The paper does
not hit this because its sweep is dense near its boundary; transplanting
the method to a world whose boundary is harder to sample exposes it.

### What this says about reading comprehensiveness

Comprehensiveness above 100% is not automatically good and above 200% is
usually bad. It says the polygon through the scenarios is larger than
the reference region, and there are two ways to achieve that: sit on a
non-convex boundary and span it (the paper's 101.6%), or leave the
region altogether (270.8% here, with every scenario inadmissible). The
metric cannot tell those apart on its own. **It has to be read next to
plausibility, and the `implausible` count is the column that
disambiguates it.**

### And the reverse direction

Neither cloud contains the other. Two of polyscene's four tellings are
beyond the threshold from anything the *simulator* produced. The
surrogate is not a superset of the world it stands in for — it is a
different set that overlaps it, which is worth remembering before
reading any number in the left-hand columns as a fact about cameo.

## The diversity ladder: what the ban is actually the analogue of

The comparisons above measure polyscene on axes the shipped run was not
asked to spread on, which confounds two questions — WHICH space counts
as different, and WHAT counts as different within it.
[`respread.py`](respread.py) separates them by re-running the h7 board
from the shipped dump with the behaviour space the comparison scores,
four scenarios at 240s a round.

**Spreading on the measured axes did not help.**

| behaviour space | diversity | min pairwise | the four tellings |
|---|---|---|---|
| four symbolic axes (shipped) | 0.126 | — | `(3,3) (3,2) (1,3) (2,2)` |
| the measured axes, point-ban | **0.112** | **1.00** | `(2,4) (1,4) (2,3) (3,3)` |
| the measured axes, box-ban W=2 | 0.185 | 1.41 | `(3,2) (1,3) (3,4) (2,1)` |
| maximin over all 120 admitted | 0.365 | — | `(4,3) (1,6) (5,0) (1,2)` |
| scenario search over the simulator | 0.668 | — | `(0.5,4.5) (4.5,0.5) (9.5,0.5) (0.5,9.5)` |

Asking the engine to spread on exactly the axes being scored made it
slightly *worse*, and the ban worked perfectly while it did: all four
tellings are distinct on those axes. Three of the six pairwise distances
are exactly 1.00 — the smallest non-zero distance an integer lattice
admits. Each round is a full optimising solve and the ban excludes
exactly one point, so the solver's cheapest escape is to step one unit
away and re-optimise. **Non-repetition returns the k nearest distinct
points to the optimum.**

**Coarsening the behaviour space is the fix, and it needs no new
mechanism.** `--bins 2` adds two derived axes and nothing else:

    featureAxis(coercive_beats_bin).
    feature(coercive_beats_bin, N/2) :- feature(coercive_beats, N).

Banning a bin forbids everything in it. Diversity rises 65%, from 0.112
to 0.185, from two lines of topic vocabulary and no change to the ban,
the objective stack or the engine.

### What it does not do, and why that is the interesting part

A box-ban does **not** guarantee separation of one box width. The
minimum pairwise distance went from 1.00 to 1.41, not to 2.00: `(3,2)`
and `(2,1)` sit in adjacent bins, one either side of the boundary at
conciliatory = 2, and are still adjacent points.

That is not a defect of the translation — it is the epsilon-dominance
archive's own property, reproduced faithfully. Two archive members in
neighbouring epsilon-boxes can be arbitrarily close in objective space.
**Which is precisely why the paper has a second step.** So the
correspondence is:

| scenario search | polyscene | guarantee |
|---|---|---|
| — | point-ban (today) | k distinct points |
| the epsilon-archive | box-ban (`--bins W`) | k distinct boxes |
| **maximin over the archive** | **nothing** | k points as far apart as the space allows |

The ban is the analogue of the **archive**, not of maximin. Neither
gives separation on its own; step two is what turns "one per box" into
"as far apart as possible", and polyscene has no counterpart to it. The
0.185 -> 0.365 rung of the ladder is exactly the size of that missing
step, measured on the engine's own admitted tellings.

### On cost

The box-ban's cost vectors did not degrade — round for round they read
`[-28,-18] [-28,-15] [-28,-14] [-22,-3]` against the point-ban's
`[-28,-14] [-28,-13] [-28,-13] [-21,0]`. That is **not** evidence that a
stronger ban is free. No round in either arm proved its optimum at 240
seconds, so these are anytime incumbents, and comparing them compares
solver paths, not optima — the same caveat `../horizon-sweep-2026-v3/COMPARISON.md`
records for its own ranks. What can be said is that the expected cost
penalty did not show up at this budget, and that settling the question
needs proven rounds.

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
* **The simulator is calibrated by construction, not by fit.** Its
  board, ladder, class table and escalation levels are the topic's own,
  and its feature read-out is checked against `features.lp`'s
  definitions — but no parameter of it was fitted to reproduce the
  engine's output distribution. It overlaps the engine's cloud on seven
  of nine feature axes and reaches further out on most; that is enough
  for the comparison to be about the methods, and not enough to read the
  simulator as a model of cameo in its own right.
