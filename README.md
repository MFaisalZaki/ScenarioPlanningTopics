# The bare-minimal scenario engine

This project turns last week's news into **a realistic story of the
window** — one news-style event per beat, causally connected, every
beat inside the envelope of what the news actually reported (and,
with the archive's base rates, of what history says such weeks
admit) — by compiling a small geopolitical world model into an
answer-set program and letting the [clingo](https://potassco.org)
solver find the widest sound story the world admits. The engine
deliberately attaches **no probability** to what it tells: a
scenario is a realistic, internally consistent future, not a
forecast — realism is a gate, and structure (a protagonist, stakes,
cast, breadth) picks the story among the admissible. Beats are
weeks: the default five-beat window reads as a month of headlines,
`--horizon 13` tells a quarter (the horizon is a maximum, not a
quota — the story may stop early).

Everything of substance lives in two places:

- **the world model** — a PDDL domain (`src/cameo/`) whose actions
  abstract the CAMEO event taxonomy: demand, threaten,
  impose-sanctions, attack, occupy, liberate, ceasefire,
  form-alliance, summit, protest, government-falls, … 54 actions in
  all;
- **the encodings** — one ASP file per rule group in
  `src/encodings/`, each file's header its own map
  ([`src/encodings/explaination.pdf`](src/encodings/explaination.pdf)
  is the deep dive this document fronts for).

The Python around them is deliberately thin: it feeds facts in and
reads shown atoms out. All logic — what makes a story sound, what
makes it realistic, what question it answers — is ASP.

## The pipeline

```
GDELT news ──ground──▶ PDDL task ──compile──▶ logic program ──solve──▶ story
            gdelt_grounding.py    ASPPlanner + encodings/    clingo    scenario.py
```

| File | Job |
|---|---|
| `src/main.py` | the product: ground → dump → solve → narrate |
| `src/gdelt_grounding.py` | news → task: the grounder (download, aggregate, transcribe) — plus `HistoryEstimator`, the archive walk behind the rarity and drift rates |
| *(in the grounder)* `_verdict` / `_relations_for` | the opening-state verdicts: every classification threshold, as pure integer rules with the calibration table beside them |
| `src/cameo_scenario_generator.py` | task → program → story: compiles facts, loads encodings, drives clingo |
| `src/scenario.py` | model → prose: templates for beats, opening state and the end-of-window report |
| `src/encodings/*.lp` | the engine itself — one file per rule group |
| `src/cameo/` | the world model (retired versions live in git history) |

Every run also dumps its complete logic program to
`sandbox/<date>.lp` *before* solving — a self-contained file you can
hand straight to clingo (see [The sandbox dump](#the-sandbox-dump)).

## The state space

Every pair of countries sits at all times on one rung of the
domain's symmetric **escalation ladder** — `neutral → tense →
hostile → in-conflict`. Alongside the ladder run a handful of
**ties**: symmetric `partners` (trade), `talks` (open channels),
`allied`; directed `sanctions`, `aid`, `mobilized`, `occupies`. And
each country has a population group with a **domestic ladder** of
its own: `discontent → protesting (→ repressed) → uprising →
reformed`.

## Step 1 — grounding: news → task

`GdeltGrounder` downloads the GDELT daily event exports for the
window (cached in `src/gdelt-cache/`, so reruns are network-free),
aggregates events per country pair, and classifies every dyad onto
the ladder using mean Goldstein tone and conflict-class shares. The
classification is the class's own: every threshold is a rational
comparison cross-multiplied onto the raw integer aggregates
(`_verdict`/`_relations_for`), calibrated against known weeks
(RUS-UKR must read in-conflict, CAN-USA cooperative, and so on; the
calibration table sits beside the classifier), and one path serves
everything — grounded tasks and the history walk judge a window
with the same rules. Curated tables add what the
event stream cannot see: borders, alliances, standing sanctions
regimes, trade ties, an economy score per country (a log blend of
GDP and military spending) — and the aggressor of record for
standing wars (`WAR_AGGRESSORS`), which seeds the domain's
`initiated` mark wherever the verdict still reads in-conflict, so a
bystander can never condemn the invaded side of a war that predates
the window. `ground()` writes all of it — curated traits and
inferred relations alike — into the init state of a task parsed
from the domain PDDL: the solver starts from a finished board, and
validation and narration see the same world by construction.

A handful of records ride along on the task object, and this is the
whole Python↔ASP interface — every one of them raw integer counts;
all smoothing, blending and weighting is the encodings' business:

- `task.event_record` — how often each (actor, target, CAMEO root)
  was reported this window: the frequency and motive families' raw
  material.
- `task.motive_record` — the window's stake table, who plays for
  what at what worth: board stakes (standing wars and sanctions
  regimes), GKG news themes, and a curated table, later sources
  overriding earlier.
- `task.transition_record` — with `--history-weeks N`:
  `HistoryEstimator` walks N past windows with the same verdict
  rules that set the opening state and pools each dyad's
  week-over-week ladder moves; the driver dumps their net drift as
  `driftRate/2`, the escalation-shape family's drift gate. The same
  walk counts the archive's per-root event volume, from which
  `freq_weights` prices the per-root rarity weights (`rootRate/2`)
  behind the base-rate family. The first walk fetches the archive;
  a per-day aggregates cache in `src/gdelt-cache/` makes every
  later walk instant.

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

The driver then emits the observed records as raw facts — the
news-feed table (`observable/3`), the window's counts
(`observed/4`), the ladder-level and severity tables (`lvlf/2`,
`sev/2`), the data-derived rates (`rootRate/2`, `driftRate/2`), the
stake table (`motive/3`) and the focal/antagonist questions — and
the encodings judge everything themselves: six budgeted
**implausibility families** gate what may be told. Each family
prices its own kind of unlikeliness per beat (`implaus/4`, in the
dump's diagnostics) and a hard per-family budget caps the story's
total — realism stays a gate, not a score, and nothing is decoded
into a probability.

Finally the encodings are loaded — one file per rule group (each
file's header explains it; the question files stay dark without
their asking fact):

| File | Job |
|---|---|
| `generate.lp` | the engine: at-most-one-beat mechanics and stop rules, the shared vocabulary (`@base`/`@q`/`@pddl`, the causal `writer`/`supports` track), the standing objectives, and the standalone-dump `#script main` |
| `freq.lp` | the base-rate family: rarity priced from the record — a class pays what its root's observed volume says, plus the within-root severity offset |
| `coher.lp` | the coherence family: no bolts from the blue — serious moves need a relationship or a recent interaction, conciliation needs a source of pressure |
| `dynam.lp` | the escalation-shape family: ladders, not leaps — one rung at a time, no whiplash reversals, ceasefires that hold, the story's net drift gated against the archive (`driftRate`) |
| `doctrine.lp` | the IR-theory family: priors the record cannot see — ripeness, audience costs, abandonment, gunboat restraint |
| `motive.lp` | the motive family: conciliation needs a driver, and beats speak their reasons (`drivenBy/2`, the narration's leading clauses) |
| `rational.lp` | the actor-consistency family: no own goals — no kicking the fallen, no punishing fresh concessions, no coercing your own stakes |
| `focal.lp` | the protagonist question: `--focal` names whose window it is (`focalCountry/1`) |
| `antagonist.lp` | the opposing force: each `--antagonist` must clash with the focal, and their dyads carry the spine of the telling (`antagonistCountry/1`) |
| `assume.lp` | the analyst's stated premise — a license, not a family: ONE unrecorded premise, admitted only if it strictly buys story (`--assume`, the `assumeMode` external) |

## Step 3 — the solve

The families gate; the objectives pick among the admissible:

| Priority | Objective |
|---|---|
| @4 | the focal question (with `--focal`): the focal's standing ends moved with as many counterparts as the world admits |
| @3 | the antagonist spine (with `--antagonist`): the focal–antagonist contest carries as much of the telling as the families allow |
| @2 | **stakes and cast**: motives realized at the window's close, weighted by worth, with the breadth of the acting cast riding the same tier |
| @1 | **breadth**: as many net relation shifts as the world, the record and the families together admit |
| @0 | ordinariness: among equally wide tellings, the least implausible one — the same family weights, as a tiebreak |
| @-1 | premise parsimony (with `--assume`): a premise is spent only if it bought story |

With no objectives grounded the solve is pure satisfaction and the
first sound admissible story stands — one admissible story is as
good as another. The solve is *anytime*: the best story found
within `--budget` seconds stands in if the optimum is not proven.
Every run prints the story as news-style prose — the opening state,
one sentence per beat with its strongest driver spoken as a leading
clause (`drivenBy`), and whose window it was — and the dump carries
the diagnostic vocabulary (`implaus/4`, `spineBeat/1`,
`focalMoved/1`) for reading a solve against the machinery.

And no number claims to say how likely all that is — by design: the
story is *admissible* against the record and the archive, sound as
a telling, maximal in stakes and breadth; its probability the
engine deliberately does not compute.

## The sandbox dump

Before solving, `main.py` writes the complete program to
`sandbox/<as-of-date>.lp`. The file carries everything — compiled
task facts, the driver's record facts, the base encoding, every
encoding file with a banner — plus a `#const horizon=N.` line, and
`generate.lp`'s embedded `#script main` reproduces the driver's
multi-shot protocol (ground `base` + `step(1..horizon)` +
`check(horizon)`, raise the `query` external, solve). Its header
says exactly that:

```
%% Complete logic program of CAMEOScenarioGenerator (horizon 5).
%% Directly runnable — `clingo <this file>` (a python-enabled clingo build):
%% the #script main in the generate section grounds base, step(1..horizon),
%% check(horizon), raises the query(horizon) external and solves — the same
%% multi-shot protocol the driver runs. ...
#const horizon=5.
```

With a real clingo binary (e.g. `conda install -c potassco clingo`)
that is literally `clingo sandbox/2026-07-18.lp`. The pip wheel ships
no binary and its `python -m clingo` mimic does not dispatch script
mains — the header carries a working one-liner fallback for that
case. Dumps are verified to reproduce the driver's stories exactly.

## Extending the engine

The layering — domain / grounder / encodings / narration — means
most extensions touch one layer.

**A new action** (the most common change):
1. add it to the domain PDDL with its CAMEO tag, preconditions and
   effects — and freeze first if you are starting a new version (see
   below);
2. give it an envelope key: `CAMEOScenarioGenerator.OBSERVABLE` maps
   the action to the CAMEO root it reads as in the news and the
   parameter positions that carry its acting pair;
3. give it a voice: a sentence template in `Scenario.TEMPLATES`
   (and an opening-state / report phrase if it moves a new relation);
4. give it its story numbers: a rung in
   `CAMEOScenarioGenerator.LADDER_LEVEL` and a within-root severity
   in `SEVERITY` where the root data cannot see them — the
   escalation and frequency families read both as data;
5. verify on a real window: regenerate, read the story, and check
   the dump's `implaus/4` ledger prices the new action as intended.

**A different standing question**: the standing objectives live in
`generate.lp`'s objectives section; the focal, antagonist and
premise questions are flags (`--focal`, `--antagonist`,
`--assume`), one fact each.

**New countries or a variant world**: extend the grounder's tables
(`COUNTRY_NAMES`, `ADJACENT`, `ALLIED`, GDP/milex, …) — or subclass
`GdeltGrounder` and override a table.

**A new domain version**: edit `src/cameo/domain.pddl` — retired
versions live in git history.

## Running it

```sh
./setup.sh                       # venv + ASPPlanner (pulls unified-planning and clingo)
venv/bin/python src/main.py --gdelt USA CHN RUS UKR POL BLR
```

| Flag | Meaning |
|---|---|
| `--gdelt C1 C2 …` | the grounded world (ISO-3 codes or full names) |
| `--as-of YYYY-MM-DD` | anchor the week historically — reproducible from the cache |
| `--horizon N` | story length in beats — each beat is a week (a maximum, not a quota; default 5, ~13 = one quarter is the practical ceiling) |
| `--history-weeks N` | weeks of archive behind the data-derived rates — per-root rarity and the ladder drift gate (default 26; 0 skips the walk; the first walk downloads, the aggregates cache makes reruns instant) |
| `--focal C` | the protagonist: the story maximizes how much the window moves it, and the report names whose week it was |
| `--antagonist C …` | the opposing force(s), each must clash with the focal (needs `--focal`) |
| `--assume` | license ONE stated premise the record cannot show; kept only if it strictly beats the premise-free best |
| `--budget S` | seconds of solving (default 300) |

The standing question needs no flags — the objectives ship in
`generate.lp`. If no sound story appears, either the window admits
none or the budget ran out before the first one. The horizon is a
maximum, not a quota — the story may stop early, and the
repetition cap scales with the telling's length.

For the encoding-by-encoding deep dive — every rule group, the
family budgets, the objective stack, and the academic references
behind the model — see
[`src/encodings/explaination.pdf`](src/encodings/explaination.pdf)
(source: `explaination.tex`).
