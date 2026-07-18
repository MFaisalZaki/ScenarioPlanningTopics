# The bare-minimal scenario engine

This project turns last week's news into **the single most plausible
story of the week** — one news-style event per beat, causally
connected, priced against what the news actually reported — by
compiling a small geopolitical world model into an answer-set program
and letting the [clingo](https://potassco.org) solver find the optimal
model. The optimum *is* the story; its cost *is* the story's
probability. The goal is narrative quality: a sound, connected,
shaped account of the window, not a point forecast.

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
| `src/main.py` | the product: ground → dump → solve → narrate (~56 lines) |
| `src/gdelt_grounding.py` | news → task: the grounder, and both estimators (transitions, utilities) |
| `src/asp_scenario_generator.py` | task → program → optimal model: compiles facts, loads encodings, drives clingo |
| `src/scenario.py` | model → prose: templates for beats, opening state and the end-of-week report |
| `src/globals.py` | the domain version registry (v7 … v12) |
| `src/backtest.py` | rolling weekly scorecards against what actually happened |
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
the ladder using mean Goldstein tone and conflict-class shares —
thresholds calibrated against known weeks (RUS-UKR must read
in-conflict, CAN-USA cooperative, and so on; the calibration table is
in the module docstring). Curated tables add what the event stream
cannot see: borders, alliances, standing sanctions regimes, trade
ties, and an economy score per country (a log blend of GDP and
military spending). `ground()` writes all of it into the init state
of a task parsed from the domain PDDL — a real-world sibling of the
toy problem above.

Two things ride along on the task object, and this is the whole
Python↔ASP interface:

- `task.event_record` — how often each (actor, target, CAMEO root)
  was reported this window. This becomes the plausibility pricing.
- `task.utility_record` — optionally, per-country utility weights
  (`ground(domain, utilities=...)`: `'auto'` fits them from observed
  behavior by revealed preference, a path loads a JSON like
  [`src/utilities-example.json`](src/utilities-example.json), `'off'`
  — the current `main.py` setting — skips the layer).

The grounder is also the estimator for both learned inputs, sharing
one classifier so estimates and grounded tasks agree by construction:
`GdeltGrounder.transitions()` pools week-over-week ladder/tie
transition counts (outcome pricing, used by the backtest), and
`GdeltGrounder.utilities()` fits utility weights (cached per window
key next to the day files).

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

The driver then emits the **record weights**. Each event class on
each acting pair costs its *surprise* — `-100·log₁₀` of its smoothed
observed share. From the record above, alden→borvia saw 50 events
(40 war, 10 threats), so with smoothing 20:

```prolog
eventCost("attack",   constant("alden"), constant("borvia"),  23).  % (40+1)/(50+20)
eventCost("threaten", constant("alden"), constant("borvia"),  80).  % (10+1)/(50+20)
eventCost("attack",   constant("cedra"), constant("alden"),  130).  % (0+1)/(0+20): unseen
```

An attack alden→borvia is cheap because that is what the news
reported; the same attack from cedra costs 130 — the floor price of
the never-observed. A `surpriseMax(300)` fact prunes single beats
wildly against the record.

Finally the encodings are loaded — one file per rule group, each
inert without its enabling fact, so features cost nothing unused:

| File | Job | Enabled by |
|---|---|---|
| `defaults.lp` | the standing question, as facts: elected focal, breadth, all four shapes | always (tests strip it) |
| `pacing.lp` | the horizon is a window, not a quota: at most one event per beat, a quiet beat ends the story | always |
| `soundness.lp` | one connected plot: connectivity, forward motion, no padding repetition, landmark endings | always |
| `plausibility.lp` | the record prices every beat; the `#minimize` | the record |
| `report.lp` | net changes at the window's close, `#show`n | any asker |
| `focal.lp` | the "what about X?" question; the justification machinery | `focalCountry`/`electFocal` |
| `outcome-pricing.lp` | the weekly outcome priced by measured transition rates | `transitionCost` facts |
| `shapes.lp` | narrative constraints: escalation, crisis_diplomacy, multi_theater, plot | `shape/1` facts |
| `utility.lp` | rational actors: initiator self-harm priced, winners-and-losers ledger | `utilityWeight/3` facts |

`defaults.lp` is why the product needs no flags: six facts —
`electFocal`, `maximizeLadderShifts`, and the four shapes — make
every solve ask the full question. Change the standing question by
editing that file; the per-feature machinery stays opt-in underneath
(that is how the tests exercise each rule group in isolation).

## Step 3 — the solve

Objectives stack by priority; each level is decided before the next
is consulted:

| Priority | Objective |
|---|---|
| 2 | **breadth** — shift the focal country's ladder with as many countries as possible |
| 1 | the weekly outcome's probability (only with transition facts — the backtest's forecast mode) |
| 0 | the telling's beat-level surprise |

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
   3. Borvia presses demands on Cedra, souring relations.
   4. Borvia and Cedra open direct talks.
   5. Borvia presses demands on Alden, souring relations.
The week belongs to Borvia.
What changed:
  - Alden / Borvia: neutral -> tense
  - Borvia / Cedra: neutral -> tense
  - Cedra -> Borvia: aid begins to flow
  - Borvia / Cedra: trade ties forged
  - Borvia / Cedra: channels opened
probability ~ 2.88e-07
```

Reading it against the machinery, every clause of the standing
question is visible:

- **Election** (`focal.lp`): no one named a protagonist; the solver
  *chose* borvia — exactly one `focalCountry` is elected, and since
  the objectives minimize surprise over that choice too, the elected
  country is the one whose standing most plausibly changes. "The
  week belongs to Borvia."
- **Breadth** (priority 2): borvia's ladder ends shifted with *two*
  countries (alden and cedra) — no admissible story shifts it with
  more, and only then did plausibility pick among the widest
  stories.
- **escalation** (`shapes.lp`): tension only rises — two dyads step
  neutral→tense, none steps down (the mediations open channels,
  which is not a ladder move).
- **crisis_diplomacy**: the borvia–cedra escalation of beat 3 is
  answered on its own dyad — beat 4 opens talks there.
- **multi_theater**: beat 1 (cedra, solo) and beat 5 (borvia–alden)
  share no participant.
- **plot** (justification, shared with `focal.lp`): every beat earns
  its place — cedra's rebuilding (beat 1) is not filler, it funds
  the aid of beat 2 through the economy it restored (a causal link
  the encoding tracks via `writer`/`supports`); the aid is part of
  what the week ends up changing; the demands write the two ladder
  shifts.
- **Soundness**: each beat after the first involves an actor already
  in the cast or reads a fact an earlier beat wrote; every beat
  changes the world; the probability multiplies five beat prices —
  `10^(-654/100) ≈ 2.9e-07`.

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
   rational-actor pricing? `utility.lp` and
   `GdeltGrounder.action_profiles` read them off the PDDL effects
   automatically;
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
`GdeltGrounder` and override a table; the estimators follow the
subclass automatically.

**Rational actors and outcome pricing**: both layers are wired but
currently off in `main.py` (`utilities='off'`, and transition facts
are only attached by the backtest). Switch utilities on by passing
`utilities='auto'` (or a weights JSON) to `ground()` — the report
then gains a winners-and-losers ledger, and the probability becomes
a conviction score rather than a pure likelihood.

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
| `--horizon N` | story length in beats (a maximum, not a quota; default 5) |
| `--budget S` | seconds of optimization (default 300) |
| `--domain PATH` | which world model tells the story (default: the live version) |

The standing question needs no flags — it is `defaults.lp`. If no
sound story appears, either the window admits none (small worlds
cannot always satisfy every shape) or the budget ran out before the
first one.

```sh
venv/bin/python -m pytest tests/   # the whole suite is offline and fast
```

The tests strip `defaults.lp` (see `tests/conftest.py`) so each rule
group is exercised in isolation against handwritten toy worlds;
`tests/test_defaults.py` covers the standing configuration itself.
`src/backtest.py` rolls the real world forward week by week and
scores predicted net changes and beats against what then happened —
always against the persistence baseline ("nothing changes"), which
is what most weeks look like.

For the encoding-by-encoding deep dive — every rule group, the
options→facts table, the objective stack, and the academic
references behind the model — see
[`src/encodings/readme.md`](src/encodings/readme.md). And for a
solved example taken apart rule batch by rule batch — what each
encoding carved, derived, priced or chose in one toy solve,
including the staircase of optima as batches are added one at a
time — see
[`src/encodings/walkthrough.md`](src/encodings/walkthrough.md).
