# The bare-minimal scenario engine

This project turns last week's news into **the single most plausible
story of the window** — one news-style event per beat, causally
connected, priced against what the news actually reported *and*
against what history says such weeks do (per-level base rates and
persistence-heavy transition odds, estimated from the GDELT archive)
— by compiling a small geopolitical world model into an answer-set
program and letting the [clingo](https://potassco.org) solver find
the optimal model. The optimum *is* the story; its cost *is* the
story's probability. Beats are weeks: the default five-beat window
reads as the week's headlines, `--horizon 13` tells a quarter, with
quiet weeks priced as pauses.

Everything of substance lives in two places:

- **the world model** — a PDDL domain (`src/cameo-v14/`, the live
  version) whose actions abstract the CAMEO event taxonomy: demand,
  threaten, impose-sanctions, attack, occupy, ceasefire,
  form-alliance, protest, government-falls, … 47 actions in all;
- **the encodings** — one ASP file per rule group in
  `src/encodings/` (mapped in detail by
  [`src/encodings/readme.md`](src/encodings/readme.md), the deep
  dive this document fronts for).

The Python around them is deliberately thin: it feeds facts in and
reads shown atoms out. All logic — what makes a story sound, what
makes it plausible, what question it answers — is ASP.

## The pipeline

```
GDELT news ──ground──▶ PDDL task ──compile──▶ logic program ──solve──▶ story
            gdelt_grounding.py    ASPPlanner + encodings/    clingo    scenario.py
```

| File | Job |
|---|---|
| `src/main.py` | the product: ground → dump → solve → narrate |
| `src/gdelt_grounding.py` | news → task: the grounder (download, aggregate, transcribe) — plus `HistoryEstimator`, the archive walk behind the realism base rates |
| `src/grounding.lp` | the opening-state verdicts: every classification threshold, as pure ASP rules |
| `src/cameo_scenario_generator.py` | task → program → optimal model: compiles facts, loads encodings, drives clingo |
| `src/scenario.py` | model → prose: templates for beats, opening state and the end-of-window report |
| `src/backtest.py` | the measuring instrument: predict at a past anchor, score against what the next windows actually reported |
| `src/encodings/*.lp` | the engine itself — one file per rule group |
| `src/cameo-v*/` | the world models; old versions stay frozen, pinned by tests |

Every run also dumps its complete logic program to
`sandbox/<date>.lp` *before* solving — a self-contained file you can
hand straight to clingo (see [The sandbox dump](#the-sandbox-dump)).

## The toy world: alden, borvia and cedra

The repository carries a three-country toy problem
([`src/cameo-v7/problem.pddl`](src/cameo-v7/problem.pddl)) used by
the test suite and by this walkthrough. It is small enough to reason
about by hand and rigged so the domain's gates actually bite:

- **alden** — status-quo major power, borders borvia, economy 8;
- **borvia** — revisionist middle power squeezed between the other
  two, a discontented population, economy 5 — the only country whose
  posture lets it *start* disputes;
- **cedra** — small state allied (and trading) with alden, borders
  borvia, economy 3.

The economies are chosen so that arithmetic tells stories: cedra
cannot afford war alone (mobilizing drops it below the attack floor)
*unless a patron's aid tops it up first*; borvia can wage war but a
mobilized alden deters it; two rounds of sanctions strangle cedra
below the mobilization floor — disarmed without a shot.

Every dyad starts security-**neutral**. That is one rung of the
domain's symmetric **escalation ladder** — `neutral → tense →
hostile → in-conflict` — on which every pair of countries sits at
all times. Alongside the ladder run a handful of **ties**: symmetric
`partners` (trade), `talks` (open channels), `allied`; directed
`sanctions`, `aid`, `mobilized`. And each country has a population
group with a **domestic ladder** of its own: `discontent →
protesting (→ repressed) → uprising → reformed`.

## Step 1 — grounding: news → task

`GdeltGrounder` downloads the GDELT daily event exports for the
window (cached in `src/gdelt-cache/`, so reruns are network-free),
aggregates events per country pair, and classifies every dyad onto
the ladder using mean Goldstein tone and conflict-class shares. The
classification itself is ASP: `src/grounding.lp` holds every
threshold as pure rules over the raw integer aggregates (a tiny
separate solve — Python downloads, aggregates and transcribes), with
thresholds calibrated against known weeks (RUS-UKR must read
in-conflict, CAN-USA cooperative, and so on; the calibration table is
in that file's header). Curated tables add what the event stream
cannot see: borders, alliances, standing sanctions regimes, trade
ties, and an economy score per country (a log blend of GDP and
military spending). `ground()` writes all of it into the init state
of a task parsed from the domain PDDL — a real-world sibling of the
toy problem above.

A handful of records ride along on the task object, and this is the
whole Python↔ASP interface — every one of them raw integer counts;
all smoothing, blending and weighting is the encodings' business:

- `task.event_record` — how often each (actor, target, CAMEO root)
  was reported this window. This becomes the plausibility pricing.
- `task.prior_record` and `task.transition_record` — the realism
  base rates: `HistoryEstimator` walks 26 past windows
  (`--history-weeks`), classifies each with the same `grounding.lp`
  verdicts that set the opening state, and counts each window
  forward against the next — how often each CAMEO root gets
  reported on a dyad standing at each ladder level, how often a
  dyad-window stays silent, and how each ladder level and tie
  transitions week over week (persistence included). The first walk
  fetches the archive; a per-day aggregates cache in
  `src/gdelt-cache/` makes every later walk instant.
- `task.utility_record` — optionally (`--utilities`), per-country
  utility weights learned from the window by revealed preference
  (`UtilityEstimator`); off by default.

For the toy walkthrough we skip GDELT and hand the task a synthetic
record directly — say a week where alden and borvia traded war
reports while cedra talked at everyone:

```python
task = PDDLReader().parse_problem('cameo-v8/domain.pddl', 'cameo-v7/problem.pddl')
task.event_record = {('ALDEN', 'BORVIA', '19'): 40,   # war events
                     ('ALDEN', 'BORVIA', '13'): 10,   # threats
                     ('BORVIA', 'ALDEN', '19'): 30,
                     ('CEDRA', 'BORVIA', '10'): 20,   # demands
                     ('CEDRA', 'CEDRA', '06'): 15,    # domestic cooperation
                     ('ALDEN', 'CEDRA', '17'): 10}    # sanctions/coercion
outcome = CAMEOScenarioGenerator(task, horizon=5).outcome(budget=60)
```

## Step 2 — compilation: task → logic program

`CAMEOScenarioGenerator` hands the task to the
[ASPPlanner](https://github.com/MFaisalZaki/ASPPlanner) package,
which compiles PDDL into plain facts: every world fact becomes a term like
`variable(("neutral", "alden", "borvia"))`, every ground action an
`action(...)` term carrying its preconditions and effects. On top of
that vocabulary, three atoms tell the whole story:

- `occurs(A, t)` — event `A` happens at beat `t`: the one genuine
  *choice* the solver makes; everything else follows;
- `holds(V, Val, t)` — what is true after beat `t` (beat 0 is the
  opening state);
- `caused(V, Val, t)` — what beat `t` *wrote*: the rules read writes,
  not just states, because "who did what" matters to soundness.

The driver then emits the record as raw counts and the encoding
derives the **weights**: each event class on each acting pair costs
its *surprise* — `-100·log₁₀` of its smoothed observed share. From
the record above, alden→borvia saw 50 events (40 war, 10 threats),
so with smoothing 20:

```prolog
eventCost("attack",   constant("alden"), constant("borvia"),  23).  % (40+1)/(50+20)
eventCost("threaten", constant("alden"), constant("borvia"),  80).  % (10+1)/(50+20)
eventCost("attack",   constant("cedra"), constant("alden"),  130).  % (0+1)/(0+20): unseen
```

An attack alden→borvia is cheap because that is what the news
reported; the same attack from cedra costs 130 — the floor price of
the never-observed. That flat floor is also the bare pricing's
honest weakness — war between two quiet countries is *not* a 5%-a-
week event — which is what the base rates fix: with
`task.prior_record` present (the product default), the weight table
goes **conditional**. Each `rootPrior(root, level, K, M)` row says
how often the archive saw that event class on dyads standing at that
ladder level, the week's pair evidence is shrunk toward it
(`@blend`, equivalent sample size 10), and every beat is priced
against the level its pair held *at the previous beat* — an attack
from `neutral` prices near the archive's rare-event tail (~400)
while the same attack after two escalating beats prices off the
`hostile` row: the solver reasons about escalation making war
cheaper. A `surpriseMax` floor (300 bare, 500 under priors —
matching `@blend`'s 1e-5 tail cap) prunes single beats wildly
against the record.

Finally the encodings are loaded — one file per rule group, each
inert without its enabling fact, so features cost nothing unused:

| File | Job | Enabled by |
|---|---|---|
| `defaults.lp` | the standing question, as facts: elected focal, the breadth exchange rate, all four shapes, the surprise floor | always (tests strip it) |
| `pacing.lp` | the horizon is a window, not a quota: at most one event per beat; a quiet beat ends the story — or, on long horizons, is a priced pause (`allowLulls`) | always |
| `soundness.lp` | one connected plot: connectivity, forward motion, horizon-scaled repetition cap, landmark endings (lull-aware) | always |
| `plausibility.lp` | the record prices every beat — blended toward the archive's per-level base rates and conditioned on the pair's ladder level at the previous beat; the quiet price; the `#minimize` | the record (`rootPrior` facts switch on the conditional pricing) |
| `report.lp` | net changes at the window's close, `#show`n | any asker |
| `focal.lp` | the "what about X?" question; the justification machinery; the breadth bonus | `focalCountry`/`electFocal` |
| `outcome-pricing.lp` | the window outcome priced by measured transition rates — the persistence-heavy forecast layer | `ladderCount` facts (fed by the history walk) |
| `shapes.lp` | narrative constraints: escalation, crisis_diplomacy, multi_theater, plot | `shape/1` facts |
| `utility.lp` | rational actors: initiator self-harm priced, winners-and-losers ledger | `utilityWeight/3` facts |

`defaults.lp` is why the product needs no flags: six facts —
`electFocal`, `breadthBonus(50)`, and the four shapes — make every
solve ask the full question (`maximizeLadderShifts`, the legacy
lexicographic breadth, still outranks everything when set). Change
the standing question by editing that file; the per-feature
machinery stays opt-in underneath (that is how the tests exercise
each rule group in isolation).

## Step 3 — the solve

Objectives stack by priority; each level is decided before the next
is consulted:

| Priority | Objective |
|---|---|
| 2 | *(legacy, `maximizeLadderShifts` only)* breadth as a lexicographic maximum |
| 1 | the window outcome's probability — each dyad's net ladder move and tie outcome priced by the measured transition rates, persistence included (with `--history-weeks`, the default) |
| 0 | the telling's beat-level surprise + priced quiet + the breadth bonus (each country the focal ladder ends shifted with earns 50 surprise back — drama at an exchange rate plausibility can veto) + irrationality (with utilities) |

The solve is *anytime*: the best story found within `--budget`
seconds stands in if optimality is not proven (on real six-country
worlds the first feasible story alone can take ~4 minutes — hence
the default budget of 300). The optimal model's cost is the story's
log-likelihood, decoded as `probability = 10^(-cost/100)`; nothing
recomputes it in Python.

Here is the toy solve, verbatim:

```
The world today:
  - Alden and Cedra are trading partners
  - Alden and Cedra are allies
  - popular discontent simmers in Borvia
  - economies: Alden 8, Borvia 5, Cedra 3
The story:
   1. Cedra turns to rebuilding at home.
   2. Cedra extends aid to Borvia, drawing the two closer.
   3. Borvia presses demands on Alden, souring relations.
   4. Borvia and Alden open direct talks.
The week belongs to Borvia.
What changed:
  - Alden / Borvia: neutral -> tense
  - Cedra -> Borvia: aid begins to flow
  - Borvia / Cedra: trade ties forged
  - Alden / Borvia: channels opened
probability ~ 7.24e-06
```

Reading it against the machinery, every clause of the standing
question is visible:

- **Election** (`focal.lp`): no one named a protagonist; the solver
  *chose* borvia — exactly one `focalCountry` is elected, and since
  the objectives minimize surprise over that choice too, the elected
  country is the one whose standing most plausibly changes. "The
  week belongs to Borvia."
- **Breadth at an exchange rate** (`breadthBonus(50)`): borvia's
  ladder ends shifted with one country, and that is the *choice the
  price implies* — the second shift (a demand on thin-recorded
  cedra) would cost more than the 50-surprise bonus it earns, so
  plausibility vetoes it. Set the legacy `maximizeLadderShifts` fact
  and the old two-shift week comes back at any price (654 against
  514: the wide week is ×25 less probable).
- **escalation** (`shapes.lp`): tension only rises — one dyad steps
  neutral→tense, none steps down.
- **crisis_diplomacy**: the borvia–alden escalation of beat 3 is
  answered on its own dyad — beat 4 opens talks there.
- **multi_theater**: beat 1 (cedra, solo) and beat 3 (borvia–alden)
  share no participant.
- **plot** (justification, shared with `focal.lp`): every beat earns
  its place — cedra's rebuilding (beat 1) is not filler, it funds
  the aid of beat 2 through the economy it restored (a causal link
  the encoding tracks via `writer`/`supports`); the aid is part of
  what the week ends up changing; the demand writes the ladder
  shift, the talks the channel.
- **Soundness**: each beat after the first involves an actor already
  in the cast or reads a fact an earlier beat wrote; every beat
  changes the world; the cost sums four beat prices minus the
  breadth bonus — `10^(-514/100) ≈ 7.2e-06`, a conviction score
  once a bonus is inside.

## The sandbox dump

Before solving, `main.py` writes the complete program to
`sandbox/<as-of-date>.lp`. The file carries everything — compiled
task facts, record weights, the base encoding, every encoding file
with a banner — plus a `#const horizon=N.` line, and `soundness.lp`'s
embedded `#script main` reproduces the driver's multi-shot protocol
(ground `base` + `step(1..horizon)` + `check(horizon)`, raise the
`query` external, solve). Its header says exactly that:

```
%% Complete logic program of CAMEOScenarioGenerator (horizon 5).
%% Directly runnable — `clingo <this file>` (a python-enabled clingo build):
%% the #script main in the soundness section grounds base, step(1..horizon),
%% check(horizon), raises the query(horizon) external and solves — the same
%% multi-shot protocol the driver runs. ...
#const horizon=5.
```

With a real clingo binary (e.g. `conda install -c potassco clingo`)
that is literally `clingo sandbox/2026-07-17.lp`. The pip wheel ships
no binary and its `python -m clingo` mimic does not dispatch script
mains — the header carries a working one-liner fallback for that
case. Dumps are verified to reproduce the driver's optima exactly.

## Extending the engine

The layering — domain / grounder / encodings / narration — means
most extensions touch one layer and a test.

**A new action** (the most common change):
1. add it to the domain PDDL with its CAMEO tag, preconditions and
   effects — and freeze first if you are starting a new version (see
   below);
2. give it a price key: `CAMEOScenarioGenerator.OBSERVABLE` maps the
   action to the CAMEO root it reads as in the news, the parameter
   positions that carry its acting pair, and whether it is mutual;
3. give it a voice: a sentence template in `Scenario.TEMPLATES`
   (and an opening-state / report phrase if it moves a new relation);
4. decide its story role: may a story *end* on it? Add it to
   `soundness.lp`'s landmark list. Should its deltas count toward
   rational-actor pricing? `utility.lp` reads them off the compiled
   effects automatically;
5. pin it with an anchor test (see `tests/test_incidents.py` for the
   pattern: a tiny handwritten problem on the toy countries plus a
   record that makes the new action the optimum).

**A new narrative shape**: one section in `shapes.lp` — derive a
marker from the per-beat `levelAt`/`talksAt` track (or the
justification machinery) and add one integrity constraint gated on
`shape("your_name")`, plus the name in `knownShape` (an unknown
shape deliberately admits no story rather than silently
unconstraining). Add it to `defaults.lp` if it should be part of the
standing question.

**A different standing question**: edit `defaults.lp`. Naming a
focal country instead of electing one is `task.focal = 'poland'` at
the API — its fact satisfies the election's exactly-one choice.

**New countries or a variant world**: extend the grounder's tables
(`COUNTRY_NAMES`, `ADJACENT`, `ALLIED`, GDP/milex, …) — or subclass
`GdeltGrounder` and override a table.

**Rational actors**: the utility layer is wired but off by default —
`--utilities` (API: `ground(include_utilities=True)`) learns each
country's weights from the window by revealed preference; the report
then gains a winners-and-losers ledger, and the probability becomes
a conviction score rather than a pure likelihood. Outcome pricing
needs no switch anymore: the history walk feeds it whenever
`--history-weeks` is nonzero (the default), and `--history-weeks 0`
returns the engine to the bare record pricing.

**Calibrating realism**: `src/backtest.py` is the instrument — it
replays past anchors, scores predicted ladder shifts and beats
against the following windows' verdicts (the same `grounding.lp`
rules), and reports hit rates against the persistence baseline.
Tune `breadthBonus`, the blend's `priorEss`, or a threshold there,
not by eye.

**A new domain version**: the lineage convention — copy the live
domain to `cameo-vN+1/`, change *that*, flip `CAMEO_VN+1` in
`globals.py` and the defaults that name it. Old versions stay
frozen; tests pin them (`tests/test_mobilization.py` runs against
v10 forever), which is what makes fearless domain surgery possible.

## Running it

```sh
./setup.sh                       # venv + ASPPlanner (pulls unified-planning and clingo) + pytest
venv/bin/python src/main.py --gdelt USA CHN RUS UKR POL BLR
```

| Flag | Meaning |
|---|---|
| `--gdelt C1 C2 …` | the grounded world (ISO-3 codes or full names) |
| `--as-of YYYY-MM-DD` | anchor the week historically — reproducible from the cache |
| `--horizon N` | story length in beats — each beat is a week (a maximum, not a quota; default 5, ~13 = one quarter is the practical ceiling) |
| `--history-weeks N` | weeks of archive behind the realism base rates (default 26; 0 = bare record pricing; the first walk downloads, the aggregates cache makes reruns instant) |
| `--utilities` | rational-actor pricing on: self-harm costs surprise, the report gains the winners-and-losers ledger |
| `--budget S` | seconds of optimization (default 300) |

The standing question needs no flags — it is `defaults.lp`. If no
sound story appears, either the window admits none (small worlds
cannot always satisfy every shape) or the budget ran out before the
first one. Longer horizons pace differently: quiet weeks become
priced pauses instead of endings, and the repetition cap loosens
with the window.

To measure rather than eyeball, backtest a stretch of history
(anchors must sit at least `horizon` weeks in the past):

```sh
venv/bin/python src/backtest.py --gdelt USA CHN RUS UKR POL BLR \
    --start 2026-05-01 --end 2026-06-19 --out results.json
```

```sh
venv/bin/python -m pytest tests/   # the whole suite is offline and fast
```

The tests strip `defaults.lp` (see `tests/conftest.py`) so each rule
group is exercised in isolation against handwritten toy worlds —
`test_priors.py` pins the blended pricing to hand numbers,
`test_lulls.py` the long-horizon pacing, `test_breadth.py` the
exchange rate and the objective ordering — and `tests/test_standing.py`
covers the standing configuration itself, including the legacy
lexicographic mode reproducing this README's old two-shift week at
654 exactly.

For the encoding-by-encoding deep dive — every rule group, the
options→facts table, the objective stack, and the academic
references behind the model — see
[`src/encodings/readme.md`](src/encodings/readme.md). And for a
solved example taken apart rule batch by rule batch — what each
encoding carved, derived, priced or chose in one toy solve,
including the staircase of optima as batches are added one at a
time — see
[`src/encodings/walkthrough.md`](src/encodings/walkthrough.md).
