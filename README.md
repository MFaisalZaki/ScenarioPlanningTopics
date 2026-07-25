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
- **the encodings** — a layered ASP program in `src/encodings-v7/`:
  a **domain-independent engine** (one file per rule group, each
  file's header its own map) plus one **topic** file that supplies
  the world. Swapping the topic retargets the whole engine with zero
  edits to it
  ([`src/encodings-v7/encoding-guide.pdf`](src/encodings-v7/encoding-guide.pdf)
  is the deep dive this document fronts for;
  [`TOPIC.md`](src/encodings-v7/TOPIC.md) is the contract for
  writing a new one).

The Python around them is deliberately thin: it feeds facts in and
reads shown atoms out. All logic — what makes a story sound, what
makes it realistic, what question it answers — is ASP.

## The pipeline

```
GDELT news ──ground──▶ PDDL task ──compile──▶ logic program ──solve──▶ story
            gdelt_grounding.py  ASPPlanner + encodings-v7/  clingo    scenario.py
```

| File | Job |
|---|---|
| `src/main.py` | the product: ground → dump → solve → narrate |
| `src/gdelt_grounding.py` | news → task: the grounder (download, aggregate, transcribe) — the archive walk behind the rarity and drift rates included |
| *(in the grounder)* `_verdict` / `window_relations` | the opening-state verdicts: every classification threshold, as pure integer rules with the calibration table beside them |
| `src/cameo_scenario_generator.py` | task → program → story: compiles facts, loads encodings, drives clingo |
| `src/scenario.py` | model → prose: templates for beats, opening state and the end-of-window report |
| `src/encodings-v7/core/*.lp` | the engine — one file per rule group, domain-independent |
| `src/encodings-v7/cameo/*.lp` | the topic — the CAMEO world that fills it (retired encoding versions live in git history) |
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
(`_verdict`/`window_relations`), calibrated against known weeks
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
  the grounder walks N past windows with the same verdict
  rules that set the opening state and pools each dyad's
  week-over-week ladder moves; the driver dumps their net drift as
  `driftRate/2`, the escalation-shape family's drift gate. The same
  walk counts the archive's per-root event volume, from which
  the grounder prices the per-root rarity weights (`rootRate/2`)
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

Finally the encodings are loaded. The program is **layered**, and so
is the directory:

```
src/encodings-v7/
  core/     the engine — domain-independent, knows nothing of geopolitics
  cameo/    the topic — the CAMEO world that fills it, and its fixtures
  toy/      a second topic (product-launch firms): the genericity proof
```

The driver loads `core/*.lp` then `cameo/*.lp` — every file in both,
always together (each file's header explains it; the question files
stay dark without their asking fact). Load order is not load-bearing
under clingo, so engine-then-topic is a *reading* order, not a
requirement. The two layers are listed explicitly rather than walked:
a stray `.lp` must not silently join the program, and a renamed layer
fails loudly instead of quietly assembling an engine with a whole
concern missing. The fixtures under `cameo/example/` and `toy/` are
alternative instances and are deliberately **not** loaded.

**`core/` — the engine**, knows nothing about geopolitics:

| File | Job |
|---|---|
| `tuning.lp` | every charge weight and threshold as a `#const`, in one place — the `-c` override surface |
| `runtime.lp` | the only `#script (python)`: the `@base`/`@q`/`@pddl` spelling bridges the driver facts and shown report ride on, plus the standalone-dump `main` |
| `scenario-core.lp` | the mechanics: at-most-one-beat, `acted`/`stopped`, the non-vacuity and absorbing-silence constraints, min length and the horizon fence |
| `reification.lp` | compiled task facts → beat shapes: `event1..4`, `eventName`, `involved`, `actor`, `holds1`/`holds2` |
| `interface.lp` | the two-way contract: what a topic **supplies** the engine and what it may **read back** — all `#defined`, so dropping a layer makes dependent rules go quiet instead of failing to ground |
| `shapes.lp` | contact and motion: `interacted`, `recentlyInteracted`, `coerciveBeat`, `campaign`, `up`/`downshift` |
| `chain.lp` | the causal track: `written`/`standingWrite`/`supports`, `grounded`, `chainEdge`, `depth` — and the `loose_thread` charge. Derives depth; does not bid on it |
| `roles.lp` | all three role questions in one file: the protagonist (`--focal`, or elected record-gated via `focalCountry/1`) and its chain depth **@4**; the opposing force (`--antagonist`, or elected from contested dyads) and the opposition ticket; `answeredSpine` + `engagedAntagonist` **@3** |
| `consequence.lp` | what the story achieved: stakes + `castMember` **@2**, breadth `relationShifted` + `protagonistMoved` **@1** |
| `realism.lp` | the implausibility families, consolidated: `bolt` (no move from the blue), `ladder_jump` (rungs, not leaps), `bad_faith`, `stutter`/`retold` (repetition), `thaw_from_nowhere` (conciliation needs a driver), `kick_when_down`/`own_goal` (no own goals), `base_rate`/`unlisted` (rarity priced from the record), `drift_glut`/`see_saw` (net drift gated against the archive) |
| `abduction.lp` | the stated premise — a license, not a family: the `0 {posit} 1` choice, the coverage floor, and parsimony **@0**. ONE unrecorded premise, admitted only if no premise-free story matches the story tiers; rename the file out of `core/` to withdraw the license |
| `budget.lp` | the only reader of the `implausibility/4` bus: the per-pool caps and the ordinariness tiebreak **@-1** |
| `features.lp` | diversity read-out: one `feature(Axis,Value)` vector per finished telling. Derives atoms and nothing else — no constraint, no objective, so loading it cannot change which stories are generated ([`FEATURES.md`](src/encodings-v7/FEATURES.md)) |

**`cameo/` — the topic**, everything that knows the world is
geopolitics:

| File | Job |
|---|---|
| `cameo/geopolitics.lp` | the live topic: the escalation ladder, the ties, the domestic ladder; the doctrine family (ripeness, audience costs, abandonment, gunboat restraint — IR priors the record cannot see); `drivenBy/2`, the narration's leading clauses, whose told pressure expires once the pair settles on stage; the family→pool map and the per-pool caps; the supporting cast (`--ally`, or elected from momentum dyads) and `engagedSupporter` **@3** |
| `cameo/example/` | a self-contained instance (`cameo-schemas.lp`, `imaginary-conflict.lp`) — solvable without GDELT, the fixture the acceptance runs use |
| `toy/` | a second, deliberately tiny topic (product-launch firms) with its own instance — the proof that the families are generic and nothing in `core/` leans on geopolitics |

## Step 3 — the solve

The families gate; the objectives pick among the admissible:

| Priority | Objective |
|---|---|
| @4 | the focal question, **depth**: the longest driver-chain the focal's telling carries — each focal beat bids once per rung of the chain of beats it answers (`chainEdge`, the motive ledger's told citations plus the causal chain's standing marks), so one beat triggering the next outbids scattered gestures |
| @3 | the contest spine: exchanges on the focal–antagonist dyads, each answered antagonist's bid, and each engaged supporter's — clash and response, on every front the story can honestly answer |
| @2 | **stakes and cast**: motives realized at the window's close, weighted by worth, with the breadth of the acting cast riding the same tier |
| @1 | **breadth**, demoted to a tiebreak: as many net relation shifts as the world admits, with the focal's own moved counterparts (the old @4 question) riding the same tier |
| @0 | premise parsimony, doubling as the necessity gate: a premise survives only where no premise-free story matches the tiers above |
| @-1 | ordinariness: among equally wide tellings, the least implausible one — the same family weights, as a tiebreak |

With no objectives grounded the solve is pure satisfaction and the
first sound admissible story stands — one admissible story is as
good as another. The solve is *anytime*, and it *deepens*: the
horizon is reached in stages (5 beats, then +4 per stage — one
grounding, one `check` instantiation per stage, the `query`
externals raised stage by stage), the budget split across the
remaining stages. The horizon being a maximum, every stage's best
story is complete in itself — a long-horizon run holds a full story
after its first slice, and each deeper stage may only replace it
with a lexicographically better one. The best story found within
`--budget` seconds stands in if the optimum is not proven.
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
`sandbox/<as-of-date>-h<horizon>[-<focal>].lp` — stamped with the
question asked, so distinct runs of one day stop overwriting each
other. The file carries everything — compiled
task facts, the driver's record facts, the base encoding, every
encoding file with a banner — plus a `#const horizon=N.` line, and
`runtime.lp`'s embedded `#script main` reproduces the driver's
multi-shot protocol (ground `base` + `step(1..horizon)` +
`check(horizon)`, raise the `query` external, solve). Its header
says exactly that:

```
%% Complete logic program of CAMEOScenarioGenerator (horizon 5).
%% Directly runnable — `clingo <this file>` (a python-enabled clingo build):
%% the #script main in the runtime.lp section grounds base, step(1..horizon),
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

**A different standing question**: each objective lives in the
module that owns its concern — `roles.lp` (@4 depth, @3 the spine),
`consequence.lp` (@2 stakes and cast, @1 breadth), `abduction.lp`
(@0 parsimony), `budget.lp` (@-1 ordinariness), and the topic's own
`engagedSupporter` (@3, in `geopolitics.lp`). The role questions are
asked by default (solver-elected, record-gated) and overridden by
flags (`--focal`, `--antagonist`, `--ally`), one fact each; the
premise license is the presence of `abduction.lp` itself.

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
| `--focal C` | the protagonist: the story maximizes how much the window moves it, and the report names whose week it was (omit and the solver elects one, record-gated to the week's heaviest-covered countries) |
| `--antagonist C …` | the opposing force(s), each must clash with the focal (omit and the solver casts one or more from the record's contested dyads) |
| `--ally C …` | the supporting cast, each must help the focal (omit and the solver casts supporters from the record's momentum dyads — only ones whose help lands on the contest) |
| `--ledger` | write the solve's machine-readable account next to the dump (`<stamp>.ledger.json`): cost vector, roles, premise, per-beat drivers, every implausibility charge |
| `--budget S` | seconds of solving (default 300), split across the deepening stages |

The assumption license needs no flag: `abduction.lp` stands while it
is loaded (rename it out of `core/` to withdraw it), and a premise
is stated only when no premise-free story matches the story tiers —
the report then opens by confessing it.

The standing question needs no flags — the objectives ship in the
concern modules. If no sound story appears, either the window admits
none or the budget ran out before the first one. The horizon is a
maximum, not a quota — the story may stop early, and the
repetition cap scales with the telling's length.

For the encoding-by-encoding deep dive — every rule group, the
family budgets, the objective stack, and the academic references
behind the model — see
[`src/encodings-v7/encoding-guide.pdf`](src/encodings-v7/encoding-guide.pdf)
(source: `encoding-guide.tex`). For the layering itself — what each
module owns and how the engine/topic contract works — see
[`TOPIC.md`](src/encodings-v7/TOPIC.md) and
[`REFACTOR-CHANGELOG.md`](src/encodings-v7/REFACTOR-CHANGELOG.md).

## The road to maturity

The architecture is complete; the evidence is one week deep. What
remains, in the order it should happen:

- [ ] **Check in the regression suite.** Every story the system was
  ever wrong about, as executable probes: the banned tellings
  (the unexplained blitz, the thaw–demand–concede whipsaw, the
  mediate-then-mobilize) asserted UNSAT; the surviving tellings
  (the counter-mobilization crisis arc) asserted SAT; the
  premise-fire and forced-engagement probes asserted to produce
  their atoms. One script, run in minutes, judging every future
  encoding change against the full case law.
- [ ] **Run the cross-week campaign.** The generator has lived a
  single week (2026-07-21, six countries). Sweep `--as-of` across
  10–20 archive weeks and 2–3 casts — including one without the
  United States, so the elections meet a week with no obvious
  hegemon. Keep every story with its ledger. Triage: new farms,
  wrong-reading elections, storyless weeks, budgets that always or
  never bind.
- [ ] **Backtest as containment, not forecasting.** Generate for
  week T from data through T only; then ask (a) was the realized
  T+1..T+h admissible under the same family gates? (b) does its
  implausibility ledger sit in the same range the generator's
  stories do? Reality failing the gates indicts the families;
  generated stories systematically tamer or wilder than realized
  weeks indicts the budgets. Add one blind ablation study: full
  system vs one-family-off, pairwise human preference — every
  family earns its complexity or loses it.
- [ ] **Diversity: from the best story to the space of stories.**
  The analyst's question is a portfolio of k genuinely different
  plausible futures, not the argmax. *Half-landed:* `features.lp`
  now derives one `feature(Axis,Value)` vector per telling — 18
  axes, each classified FREE / CONTESTED / NOT-AN-AXIS against the
  objective stack by a forbid-and-resolve probe
  ([`FEATURES.md`](src/encodings-v7/FEATURES.md)), and verified not
  to change which stories are generated. **What remains is the
  consumer**: nothing in Python reads `feature/2` yet. The probe's
  own headline finding sets the shape of that work — *every* axis
  was constant across the strict optimal set (40 optima on the toy,
  9 on the example), so the optimum is a single point in feature
  space and **diversity does not live in the optimal set at all**.
  A driver that only enumerates optima will see none of it; the
  loop must forbid a seen vector and re-solve, accepting tellings
  that are `@-1`-suboptimal for the tone and timing axes.
- [ ] **Calibrate from the archive, not by hand.** The bids (4 / 2 /
  8), the family budgets, flip-flop's two-beat window, the
  half-max coverage gate — all first guesses. The principled
  version: real recorded weeks must score ordinary under the
  families while shuffled weeks score badly, and the constants
  that best separate them win. The cross-week campaign generates
  exactly this data.
- [x] **Engineering hygiene** (landed 2026-07-22): incremental
  horizon deepening (staged `check` instantiations + `query`
  externals; a horizon-15 run now holds a complete story after its
  first budget slice), the `--ledger` sidecar (machine-readable
  cost/roles/drivers/charges — the campaign's triage instrument),
  and question-stamped dump names. Remaining seam, documented:
  doctrine constant names live in the PDDL, values in
  `GdeltGrounder.DOCTRINE` (upstream aspplanner can't mix two
  fluents on one numeric side).
