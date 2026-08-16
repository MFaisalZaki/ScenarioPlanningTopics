# The CAMEO topic — last week's news as a story of the window

The reference `polyscene` topic, and the one the engine was built
against: a geopolitical world model whose actions abstract the **CAMEO
event taxonomy**, grounded every run in the **GDELT** news record.

It turns last week's news into *a realistic story of the window* — one
news-style event per beat, causally connected, every beat inside the
envelope of what the news actually reported (and, with the archive's
base rates, of what history says such weeks admit). Beats are weeks: the
default five-beat window reads as a month of headlines, `--horizon 13`
tells a quarter.

No probability is attached, by design. The story is *admissible* against
the record and the archive, sound as a telling, maximal in stakes and
breadth; its probability the engine deliberately does not compute.

> **New here?** [`TUTORIAL.md`](TUTORIAL.md) walks one real run end to
> end — the window of 2026-07-26, six countries, five scenarios — and
> shows where every sentence came from: what we wanted, what the generic
> engine already gave us, and what geopolitics had to build itself. This
> file is the reference; that one is the story.

## What this example demonstrates

Everything a `Topic` has to supply, at full size:

| `Topic` member | here |
|---|---|
| `domain` | `domain.pddl` — 65 actions abstracting every CAMEO top-level root: demand, threaten, impose-sanctions, attack, covert-op, appeal-for-support, occupy, liberate, atrocity, ceasefire, form-alliance, summit, protest, government-falls, … |
| `encodings` | `geopolitics.lp` — the escalation ladder, the doctrine family, the family→pool map and caps, the `drivenBy` narration ledger |
| `ground()` | `grounder.py` — downloads GDELT, aggregates per dyad, classifies every pair onto the ladder, writes it all into the task's init state |
| `facts()` | `topic.py` — the tables and counts the rules read: `observable/3`, `escalationLevel/2`, `severity/2` (from `tables.py`) and `observed/4`, `rootRate/2`, `driftRate/2`, `motive/3` (from the window) |
| `scenario_class` | `narration.py` — the voice: news-style prose, the opening-state tables, whose window it was |

`tables.py` holds the three lookup tables that say how each action reads
in the feed (`OBSERVABLE`), where it sits on the ladder
(`LADDER_LEVEL`), and how severe it is within its own CAMEO root
(`SEVERITY`) — topic knowledge the engine reads as plain data.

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
window (cached in `gdelt-cache/`, so reruns are network-free),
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
  a per-day aggregates cache in `gdelt-cache/` makes every
  later walk instant.


## Running it

```sh
./setup.sh          # from the repo root: venv + ASPPlanner + polyscene (editable)
venv/bin/python examples/cameo/main.py --gdelt USA CHN RUS UKR IRN ISR --horizon 7 --budget 500 --history-weeks 26 --scenarios 3 --spread focal_terminal_relation settlement_mode third_party_entry
```

Or drive it directly, which is all `main.py` does:

```python
from polyscene import ScenarioEngine
from cameo import CameoTopic

engine = ScenarioEngine(CameoTopic(['USA', 'CHN', 'RUS']), horizon=5)
stories = engine.outcome(budget=300)            # a ScenarioSet — one story
print(stories.narrate())                        # here; many for a topic
                                                # built with spread=[axes],
                                                # the world stated once and
                                                # a table of how they differ
```

| Flag | Meaning |
|---|---|
| `--gdelt C1 C2 …` | the grounded world (ISO-3 codes or full names) |
| `--as-of YYYY-MM-DD` | anchor the week historically — reproducible from the cache |
| `--horizon N` | story length in beats — each beat is a week (a maximum, not a quota; default 5, ~13 = one quarter is the practical ceiling) |
| `--history-weeks N` | weeks of archive behind the data-derived rates — per-root rarity and the ladder drift gate (CLI default 0: no walk, rarity priced from the instance week alone. `CameoTopic`'s own default is 26, so code-driven runs walk. The first walk downloads; the aggregates cache makes reruns instant) |
| `--ledger` | write the solve's machine-readable account next to the dump (`<stamp>.ledger.json`): cost vector, roles, premise, per-beat drivers, every implausibility charge |
| `--budget S` | seconds of solving PER SCENARIO (default 300) — with `--spread`, every round gets its own allowance, so K scenarios may take up to K budgets |
| `--spread AXIS …` | generate MANY scenarios, each distinct on these feature axes — diversity is subjective, so the axes are yours to pick from the program's `featureAxis/1` table (7 engine axes in `features.lp`, 8 here in `geopolitics.lp`: 5 tonal + 3 analyst-facing). The encoding's `behaviour/2` rule unifies the chosen axes' values into the telling's fingerprint; the engine then forbids that fingerprint and re-solves. The objectives do **not** stand down — each scenario is the best story left on unseen axis values, and admissibility (implausibility budget included) gates every one |
| `--scenarios K` | with `--spread`: stop after K distinct-behaviour scenarios (default: all of them, within `--budget`). Without `--spread` there is nothing to enumerate — one story, and K is ignored |

The assumption license needs no flag: `abduction.lp` stands while it
is loaded (rename it out of the package's `encodings/` to withdraw it), and a premise
is stated only when no premise-free story matches the story tiers —
the report then opens by confessing it.

The standing question needs no flags — the objectives ship in the
engine's concern modules, and the solver elects the roles itself,
record-gated: the protagonist from the week's heaviest-covered
countries, the opposition from its contested dyads, the supporting
cast from its momentum dyads. If no sound story appears, either the
window admits none or the budget ran out before the first one. The
horizon is a maximum, not a quota — the story may stop early, and the
repetition cap scales with the telling's length.

For the engine that judges all this — the rule groups, the objective
stack, the contract a topic fills — see the top-level `README.md`.


## The sandbox dump

Before solving, `main.py` writes the complete program to
`sandbox/<as-of-date>-h<horizon>.lp` (beside this file) — stamped with
the window and horizon, so distinct runs of one day stop overwriting
each other. The file carries everything — compiled
task facts, the driver's record facts, the base encoding, every
encoding file with a banner — plus a `#const horizon=N.` line, and
`runtime.lp`'s embedded `#script main` reproduces the driver's
multi-shot protocol (ground `base` + `step(1..horizon)` +
`check(horizon)`, raise the `query` external, solve). Its header
says exactly that:

```
%% Complete logic program of polyscene [topic: cameo] (horizon 5).
%% Directly runnable — `clingo <this file>` (a python-enabled clingo build):
%% the #script main in the runtime.lp section grounds base, step(1..horizon),
%% check(horizon), raises the query(horizon) external and solves the full
%% horizon in one shot — the same solve the driver runs. ...
#const horizon=5.
```

The dump reproduces ONE story — the driver's first round. A `--spread`
run's later scenarios come from re-solving with earlier fingerprints
banned, which lives in the driver, not in the file.

With a real clingo binary (e.g. `conda install -c potassco clingo`)
that is literally `clingo sandbox/2026-07-18.lp`. The pip wheel ships
no binary and its `python -m clingo` mimic does not dispatch script
mains — the header carries a working one-liner fallback for that
case. Dumps are verified to reproduce the driver's stories exactly.


## Extending this topic

The layering — domain / grounder / encoding / narration — means most
changes touch one file.

**A new action** (the most common change):

1. add it to `domain.pddl` with its CAMEO tag, preconditions and
   effects;
2. give it an envelope key: `tables.OBSERVABLE` maps the action to the
   CAMEO root it reads as in the news, and the parameter positions that
   carry its acting pair;
3. give it a voice: a sentence template in `narration.CameoScenario.TEMPLATES`
   (and an opening-state / report phrase if it moves a new relation);
4. give it its story numbers: a rung in `tables.LADDER_LEVEL` and a
   within-root severity in `tables.SEVERITY`, where the root data cannot
   see them — the escalation and frequency families read both as data;
5. verify on a real window: regenerate, read the story, and check the
   dump's `implausibility/4` ledger prices the new action as intended.

**New countries or a variant world**: extend the grounder's tables
(`COUNTRY_NAMES`, `ADJACENT`, `ALLIED`, GDP/milex, …) — or subclass
`GdeltGrounder` and override a table.

**A new domain version**: edit `domain.pddl` — retired versions live in
git history.
