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
forecast — realism is a gate, and structure (a protagonist, breadth,
narrative shape) picks the story among the admissible. Beats are
weeks: the default five-beat window reads as a month of headlines,
`--horizon 13` tells a quarter, with quiet weeks as pauses.

Everything of substance lives in two places:

- **the world model** — a PDDL domain (`src/cameo-v15/`, the live
  version) whose actions abstract the CAMEO event taxonomy: demand,
  threaten, impose-sanctions, attack, occupy, liberate, ceasefire,
  form-alliance, summit, protest, government-falls, … 52 actions in
  all;
- **the encodings** — one ASP file per rule group in
  `src/encodings/` (mapped in detail by
  [`src/encodings/readme.md`](src/encodings/readme.md), the deep
  dive this document fronts for).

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
| `src/gdelt_grounding.py` | news → task: the grounder (download, aggregate, transcribe) — plus `HistoryEstimator`, the archive walk behind the realism base rates |
| *(in the grounder)* `_verdict` / `_relations_for` | the opening-state verdicts: every classification threshold, as pure integer rules with the calibration table beside them |
| `src/cameo_scenario_generator.py` | task → program → story: compiles facts, loads encodings, drives clingo |
| `src/scenario.py` | model → prose: templates for beats, opening state and the end-of-window report |
| `src/backtest.py` | the measuring instrument: generate at a past anchor, score the story's shifts and beats against what the next windows actually reported |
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
`sanctions`, `aid`, `mobilized`, `occupies`. And each country has a
population group with a **domestic ladder** of its own: `discontent →
protesting (→ repressed) → uprising → reformed`.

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
everything — grounded tasks, the history walk and the backtest all
judge a window with the same rules. Curated tables add what the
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
  was reported this window. This becomes the realism envelope.
- `task.prior_record` — the realism base rates: `HistoryEstimator`
  walks 26 past windows (`--history-weeks`), classifies each with
  the same verdict rules that set the opening state, and
  counts each window forward against the next — how often each
  CAMEO root gets reported on a dyad standing at each ladder level,
  plus each directed pair's own class record. The level rows
  condition the admissibility floor (war is admissible where the
  story has earned it); the pair records feed the pair-history
  gate (classes a well-reported pair's own record refutes are out —
  the level rows are pair-blind and cannot see that). (The walk also counts the quiet share
  and the week-over-week transitions — `task.transition_record` —
  which ride the task unread since the engine stopped pricing
  probability; kept for analysis.) The first walk fetches the
  archive; a per-day aggregates cache in `src/gdelt-cache/` makes
  every later walk instant.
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
outcome = CAMEOScenarioGenerator.from_task(task, horizon=5).outcome(budget=60)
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
derives the **realism envelope**: each event class on each acting
pair gets a *surprise* weight — `-100·log₁₀` of its smoothed
observed share. From the record above, alden→borvia saw 50 events
(40 war, 10 threats), so with smoothing 20:

```prolog
eventCost("attack",   constant("alden"), constant("borvia"),  23).  % (40+1)/(50+20)
eventCost("threaten", constant("alden"), constant("borvia"),  80).  % (10+1)/(50+20)
eventCost("attack",   constant("cedra"), constant("alden"),  130).  % (0+1)/(0+20): unseen
```

The weights exist for exactly one verdict — the **`surpriseMax`
floor** (`defaults.lp`): a beat weighing past the floor is
inadmissible, everything under it is *equally* admissible. Nothing
is summed, minimized or decoded into a probability. Against the
bare weekly record the floor is 300, pruning only event classes the
record actively argues against (unreported classes on very heavily
reported pairs — share < 1/1000). With `task.prior_record` present
(the product default) the envelope goes **conditional**: each
`rootPrior(root, level, K, M)` row says how often the archive saw
that event class on dyads standing at that ladder level, the week's
pair evidence is shrunk toward it (`@blend`, equivalent sample size
10), and every beat is judged against the level its pair held *at
the previous beat* — so what a dyad may plausibly do widens as the
story escalates it: war is admissible exactly where the story has
earned it. The floor loosens to 500 under priors, matching
`@blend`'s 1e-5 tail cap, so a rare-but-forced move always stays
admissible and only pair evidence actively against a move can prune
it. A second, independent verdict rides alongside: the
**pair-history gate** — each directed pair's own class record from
the same walk (`pairPrior`/`pairVolume`), pruning at `pairFloor(200)`
any class essentially absent from a well-reported pair's history
(the level rows are pair-blind; this is what stops a globally
common event class landing on a pair that just doesn't do that).

Finally the encodings are loaded — one file per rule group, each
inert without its enabling fact, so features cost nothing unused:

| File | Job | Enabled by |
|---|---|---|
| `defaults.lp` | the standing question, as facts: elected focal, lexicographic breadth, all four shapes, the realism floor | always (tests strip it) |
| `pacing.lp` | the horizon is a window, not a quota: at most one event per beat; a quiet beat ends the story — or, on long horizons, is a legal pause (`allowLulls`); the tightest-telling beat minimum | always (`tightestTelling` switches on the beat minimum) |
| `soundness.lp` | one connected plot: connectivity, forward motion, horizon-scaled repetition cap, landmark endings (lull-aware) | always |
| `realism.lp` | the record admits every beat — weights blended toward the archive's per-level base rates, conditioned on the pair's ladder level at the previous beat, pruned at the floor. A gate, not an objective | the record (`rootPrior` facts switch on the conditional envelope) |
| `report.lp` | net changes at the window's close, `#show`n | any asker |
| `focal.lp` | the "what about X?" question; the justification machinery; the breadth objective | `focalCountry`/`electFocal` |
| `shapes.lp` | narrative constraints: escalation, crisis_diplomacy, multi_theater, plot | `shape/1` facts |
| `utility.lp` | rational actors: initiator self-harm penalized, winners-and-losers ledger | `utilityWeight/3` facts |

`defaults.lp` is why the product needs no flags: seven facts —
`electFocal`, `maximizeLadderShifts`, `tightestTelling`, and the
four shapes — make every solve ask the full question. Change the
standing question by editing that file; the per-feature machinery
stays opt-in underneath (that is how the tests exercise each rule
group in isolation).

## Step 3 — the solve

The stack is deliberately short — realism is a gate, and only
structure is optimized:

| Priority | Objective |
|---|---|
| 2 | **breadth** (the top of the stack): the focal ladder ends shifted with as many distinct countries as the world model, the shapes and the envelope together admit |
| 1 | **the tightest telling**: among the widest admissible stories, the fewest acted beats — every beat must buy breadth, satisfy a shape, or scaffold a beat that does; self-justifying padding drops out |
| 0 | irrationality (with `--utilities` only): at the widest and tightest, the most rational telling |

With no objective active (a bare test) the solve is pure
satisfaction and the first sound admissible story stands — one
admissible story is as good as another. The solve is *anytime*: the
best story found within `--budget` seconds stands in if the optimum
is not proven.

Here is the toy solve, verbatim:

```
The world today:
  - Alden and Cedra are trading partners
  - Alden and Cedra are allies
  - popular discontent simmers in Borvia
  - economies: Alden 8, Borvia 5, Cedra 3
The story:
   1. Alden turns to rebuilding at home.
   2. Alden extends aid to Borvia, drawing the two closer.
   3. Borvia presses demands on Alden, souring relations.
   4. Borvia presses demands on Cedra, souring relations.
   5. Borvia and Cedra open direct talks.
The month belongs to Borvia.
What changed:
  - Alden / Borvia: neutral -> tense
  - Borvia / Cedra: neutral -> tense
  - Alden -> Borvia: aid begins to flow
  - Alden / Borvia: trade ties forged
  - Borvia / Cedra: channels opened
```

Reading it against the machinery, every clause of the standing
question is visible:

- **Election** (`focal.lp`): no one named a protagonist; the solver
  *chose* borvia — exactly one `focalCountry` is elected, and since
  the breadth objective ranges over that choice too, the elected
  country is the one whose standing the window can move the most.
  "The month belongs to Borvia."
- **Breadth** (`maximizeLadderShifts`): borvia's ladder ends shifted
  with alden *and* cedra — the maximum a three-country world allows.
  Nothing prices the widening; what checks it is the envelope (every
  beat must sit inside the floor) and the shapes below.
- **The tightest telling** (`tightestTelling`): five beats is the
  *minimum* this question admits — two shifts need two demand beats,
  the answered escalation a third, the second theater a fourth, and
  the fourth's justification a fifth. A sixth admissible beat would
  simply be padding, and the beat minimum refuses it.
- **escalation** (`shapes.lp`): tension only rises — two dyads step
  neutral→tense, none steps down.
- **crisis_diplomacy**: the borvia–cedra escalation of beat 4 is
  answered on its own dyad — beat 5 opens talks exactly there
  (beat 3's stays open: a legitimate cliffhanger).
- **multi_theater**: beat 1 (alden, at home) and beat 4
  (borvia–cedra) share no participant.
- **plot** (justification, shared with `focal.lp`): every beat earns
  its place — alden's rebuilding (beat 1) is not filler, it funds
  the aid of beat 2 through the economy it restored (a causal link
  the encoding tracks via `writer`/`supports`); the aid is part of
  what the window ends up changing; the demands write the ladder
  shifts, the talks the channel.
- **Soundness**: each beat after the first involves an actor already
  in the cast or reads a fact an earlier beat wrote; every beat
  changes the world; the story ends at the horizon.

And no number claims to say how likely all that is — by design: the
story is *admissible* against the record and the archive, sound as a
telling, maximal in breadth and minimal in length; its probability the
engine deliberately does not compute.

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
that is literally `clingo sandbox/2026-07-18.lp`. The pip wheel ships
no binary and its `python -m clingo` mimic does not dispatch script
mains — the header carries a working one-liner fallback for that
case. Dumps are verified to reproduce the driver's stories exactly.

## Extending the engine

The layering — domain / grounder / encodings / narration — means
most extensions touch one layer and a test.

**A new action** (the most common change):
1. add it to the domain PDDL with its CAMEO tag, preconditions and
   effects — and freeze first if you are starting a new version (see
   below);
2. give it an envelope key: `CAMEOScenarioGenerator.OBSERVABLE` maps
   the action to the CAMEO root it reads as in the news, the
   parameter positions that carry its acting pair, and whether it is
   mutual;
3. give it a voice: a sentence template in `Scenario.TEMPLATES`
   (and an opening-state / report phrase if it moves a new relation);
4. decide its story role: may a story *end* on it? Add it to
   `soundness.lp`'s landmark list. Should its deltas count toward
   rational-actor penalties? `utility.lp` reads them off the
   compiled effects automatically;
5. pin it with an anchor test (see `tests/test_incidents.py` for the
   pattern: a tiny handwritten state on the toy countries plus a
   `force_beat` pin that makes the new action the story).

**A new narrative shape**: one section in `shapes.lp` — derive a
marker from the per-beat `levelAt`/`talksAt` track (or the
justification machinery) and add one integrity constraint gated on
`shape("your_name")`, plus the name in `knownShape` (an unknown
shape deliberately admits no story rather than silently
unconstraining). Add it to `defaults.lp` if it should be part of the
standing question.

**A different standing question**: edit `defaults.lp`. Naming a
focal country instead of electing one is one fact —
`focalCountry(constant("poland"))` satisfies the election's
exactly-one choice.

**New countries or a variant world**: extend the grounder's tables
(`COUNTRY_NAMES`, `ADJACENT`, `ALLIED`, GDP/milex, …) — or subclass
`GdeltGrounder` and override a table.

**Rational actors**: the utility layer is wired but off by default —
`--utilities` (API: `ground(include_utilities=True)`) learns each
country's weights from the window by revealed preference; the report
then gains a winners-and-losers ledger, and among the widest
admissible stories the most rational telling wins.

**Measuring realism**: `src/backtest.py` is the instrument — it
replays past anchors, scores the story's predicted ladder shifts and
beats against the following windows' verdicts (the same
verdict rules), and reports hit rates against the persistence
baseline. Since the engine claims no probability, the scoring is
purely structural: did the realistic story's shifts and beats match
what the news went on to report. Tune the floor or a threshold
there, not by eye.

**A new domain version**: the lineage convention — copy the live
domain to `cameo-vN+1/`, change *that*, flip `DOMAINFILE` in
`cameo_scenario_generator.py`. Old versions stay frozen; tests pin
them (the toy suites run against the frozen v8 forever, the anchor
tests against the live v15), which is what makes fearless domain
surgery possible.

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
| `--history-weeks N` | weeks of archive behind the realism base rates (default 26; 0 = the bare record envelope; the first walk downloads, the aggregates cache makes reruns instant) |
| `--utilities` | rational-actor penalties on: self-harm counts against the telling, the report gains the winners-and-losers ledger |
| `--budget S` | seconds of solving (default 300) |

The standing question needs no flags — it is `defaults.lp`. If no
sound story appears, either the window admits none (small worlds
cannot always satisfy every shape) or the budget ran out before the
first one. Longer horizons pace differently: quiet weeks become
legal pauses instead of endings, and the repetition cap loosens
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
`test_realism.py` pins the envelope and its floor to hand numbers,
`test_pacing.py` the long-horizon mechanics, `test_breadth.py` the
breadth objective and the floor's veto over it,
`test_incidents.py` the cameo-v15 actions (anchor tests) — and
`tests/test_standing.py` covers the standing configuration itself,
end to end on the toy window.

For the encoding-by-encoding deep dive — every rule group, the
options→facts table, the objective stack, and the academic
references behind the model — see
[`src/encodings/readme.md`](src/encodings/readme.md). And for a
solved example taken apart rule batch by rule batch — what each
encoding carved, derived, gated or chose in one toy solve, including
the staircase of stories as batches are added one at a time — see
[`src/encodings/walkthrough.md`](src/encodings/walkthrough.md).
