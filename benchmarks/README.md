# polybench — the evaluation harness for polyscene

Two questions, one harness.

**Accuracy.** Ground a board as it stood at a past date `T`, generate
scenarios, and ask whether any of them is what actually happened between
`T` and now. One slurm task per `(topic, as-of, arm, feature set,
horizon, budget)` cell; a cell counts as predicted when **any** of its
`k` tellings clears the bar.

**Cost.** What a cell costs to produce, where the seconds go, and which
of them a flag would give back.

The whole thing is one script away:

```bash
cd benchmarks
./setup_benchmark.sh          # asks for the limits, then does everything
```

That creates the virtualenv, installs polyscene and this harness, writes
an experiment with the limits you gave, **warms the data caches so the
compute nodes never touch the network**, and generates the slurm job
arrays. It ends by printing the `sbatch` command that starts the sweep.
Everything it asks for also has a flag:

```bash
./setup_benchmark.sh --time-limit 1h --memory-limit 16GB \
                     --topics "outbreak macrofin cameo" --horizons "4 8 12" \
                     --budgets "30 120 600" --partition compute --yes
```

The warm step runs **after** the experiment is written, so it reads the
grid that will actually be swept rather than a hardcoded guess. It is
also the step to re-run after widening a grid:

```bash
polybench warm --exp-dir experiment                 # everything the grid needs
polybench warm --exp-dir experiment --topics cameo  # just the expensive one
```

**Warming the grounder is not enough**, which is why this is a command
and not four lines of shell. A cell reads the board at `T` *and* the
record over `(T, T+h]` — two different reads, and for a per-day source
they are different files. So `warm` does exactly what a cell does, minus
the solve: `Topic(...).ground()` then `oracle.realized(T, h, panel)`.

The three topics cost wildly different amounts to cache:

| topic | sources | cost |
|---|---|---|
| `outbreak` | OxCGRT (~44 MB), JHU, World Bank, WHO DON | whole-history files; one pass covers every as-of |
| `macrofin` | four BIS bulk zips, World Bank | likewise, ~4 s per window once warm |
| `cameo` | GDELT | **one file per day** — the default window set needs 175 daily exports at horizon 12 |

All three are swept by default. Because `cameo` is two orders of
magnitude more expensive to cache than the other two, `warm` counts the
days it needs and how many are already cached **before** it starts
downloading — an estimate that arrives afterwards is not an estimate:

```
cameo: 5 window(s), panel USA CHN RUS UKR IRN ISR, deepest horizon 12
  GDELT is one file per day: 175 day(s) needed across 5 window(s) of 91 days,
  120 still to download.
  that is roughly 12-36 GB and can take a while; ^C is safe, the cache is
  per-day and resumes.
```

Interrupting is safe and re-running resumes: the cache is per publish-day
and shared between overlapping windows, and a day counts as cached if
either the raw export or this panel's parsed aggregate is present.

## The five stages

```
polybench init      → an experiment directory (limits + the grid + the arms)
polybench plan      → what cells that grid would produce, without writing
polybench generate  → one run command per cell, plus slurm arrays
polybench run       → run ONE cell: generate, score, dump JSON  (slurm calls this)
polybench warm      → fetch every source the grid needs, once, up front
polybench analyze   → results.csv + the accuracy and cost tables
polybench rescore   → re-judge a finished sweep after an oracle change
polybench report    → paper-ready tables (text + LaTeX) and figures
polybench oracle    → print what the record says happened, for one window
polybench check     → does every oracle still cover the domain it answers for?
polybench profile   → where the seconds go, and what would give them back
```

`rescore` matters more here than it would in a solver benchmark. An
oracle is a piece of *judgement* about lossy sources, it will be
revised, and a sweep that took a cluster-day must not have to be
repeated because one action moved from observable to not. Every result
file carries the tellings it generated **and** the record it was scored
against, so changing your mind costs a re-read:

```bash
polybench rescore --sandbox-dir sandbox --dry-run   # what would change
polybench rescore --sandbox-dir sandbox             # apply, keeping .bak
```

`check` exists for the same reason `Topic.check()` does, one level up.
An oracle's tables name domain actions as **strings**: add an action to
the PDDL and nothing fails — the new action is quietly treated as
unobservable, every telling using it drops out of the scored
denominator, and the hit rate is computed over less than it claims.
Nothing downstream can tell, because the numbers still add up. So the
tables are cross-referenced against the compiled domain by name, and it
exits non-zero on the first uncovered action. Run it in CI.

Everything except `run` and `profile` is stdlib-only — none of it imports
`polyscene` or `unified_planning` — so a sweep is planned on a laptop and
only the compute nodes carry the engine. That is the same split
[`aspbench`](../../ASPPlanners/benchmarks/) makes, and this harness is
deliberately its sibling: same experiment-directory shape, same job-array
strategy, same double-enforced limits, same refusal to compute a rate
over a quietly smaller denominator.

## What a backtest actually asks

A scenario is a telling about the window `(T, T+h]`. To ask whether it
occurred you need the same window *as the record tells it*, in the same
vocabulary — typed beats over the topic's own PDDL actions, the ladders
as they really moved, and the feature axes the run spread on.

That is an **oracle**, and it is the load-bearing part of this harness.
`OutbreakGrounder` reads OxCGRT, a JHU-style case series and WHO's
Disease Outbreak News *backward* from an as-of date to build a board;
`polybench.oracles.outbreak` subclasses it and walks the same three
sources **forward** from the same date. Subclassing rather than
re-parsing is the point: the thresholds that classify the realized ladder
are *by construction* the thresholds that classified the opening board.
If they are wrong they are wrong on both sides, which is the only way a
comparison between them means anything.

```bash
polybench oracle --topic outbreak --as-of 2020-03-15 --horizon 6 \
                 --panel KR IT VN TH SG US
```

prints the realized stream, and it reads like the spring of 2020 because
it is: Vietnam sealing its borders in week 1, Italy's care overwhelmed in
week 2, Korea suppressing transmission in week 3, Singapore's
circuit-breaker closures in week 4, Korea easing in weeks 5 and 6. An
oracle nobody can inspect is an oracle nobody should trust, so it is a
first-class command.

## Five ways to be right, and why not one

Exact beat-for-beat agreement is the wrong bar, and a single loose one is
unreadable. A telling that called the lockdown, the closure and the
border seal in the right order but named the wrong week is not wrong in
the way a telling that called a thaw is wrong.

| mode | a telling's beat counts when |
|---|---|
| `beat-exact` | the action **and its arguments** occurred |
| `beat-class` | the action occurred, arguments ignored |
| `beat-root` | something of that **root class** occurred, between those parties — for records whose vocabulary is coarser than the domain's |
| `beat-family` | something of that kind occurred (tighten / ease / spread / recede / aid / signal) |
| `terminal` | the closing ladders match the record's |
| `feature` | the telling's feature vector matches the record's, on the axes the record can settle |

**An oracle declares which beat modes its record can express** (`beat_modes`),
and the rest return "no opinion" rather than a number. GDELT publishes a
CAMEO root, so asking it whether a telling named the right *action* is a
question it cannot answer — and answering `0.0` would read as "it named
the wrong one".

Every mode is computed for every scenario and written to the result, so
the threshold sweep happens at **analysis** time: re-scoring a finished
sweep under a different bar costs a re-read, not a re-run.

The primary score is **precision, not recall** — what fraction of the
telling's claims the record contains. A horizon-6 telling is not wrong
for failing to mention everything a busy six weeks held; it is wrong for
asserting things that did not happen. Recall is recorded beside it, so a
telling that gets three beats right out of forty realized ones cannot
pass as a full account.

## Three things this harness refuses to do

Each would flatter the result, and the third is the one that nearly
inverted it.

**Count an unscoreable cell as a miss.** A window the record says nothing
about (`NO-RECORD`) leaves the denominator entirely. A gap in the data is
a claim about the data. A cell that produced *no telling* stays in as a
miss, though — silence from the generator is a failure to predict,
silence from the record is not evidence about the generator.

**Compare arms on different cells.** The head-to-head is restricted to
the cells every arm produced a scoreable result for, so a null model that
crashed on the hard boards cannot win by absence.

**Score a beat the record cannot see.** The sources observe some of the
domain and not the rest: OxCGRT records policy, a case series records the
epidemic, and *nothing fetched records assistance* — `deploy-mission`,
`donate-countermeasures`, `request-assistance` are exactly the beats a
good outbreak story is made of, and they are invisible.

That last one is not a small unfairness. The climatology null draws its
beats from OxCGRT's own transition counts, so it is **100% observable by
construction**, while the engine spends its best beats on the aid and
coordination arc. Scored naively, the first end-to-end run of this
harness reported `beat-exact` of 0.17 for the engine against 0.50 for
chance — a result that was entirely an artefact of the instrument. The
precision denominator is therefore the *observable* beats only, and what
share of each telling that was is printed in the head-to-head table next
to the score. `OutbreakOracle.OBSERVABLE` lists what the sources can see;
`UNOBSERVABLE_WHY` says why each of the rest cannot be seen, so the
exclusion is auditable rather than asserted.

## The arms, and why the nulls are not optional

A hit rate with nothing to compare it against is unreadable: `k` tellings
over an `h`-beat window will match *something* by chance, and how often
is exactly what the nulls measure. They are arms rather than a post-hoc
afterthought precisely so they run the same cells, under the same limits,
scored by the same oracle.

| arm | what it is |
|---|---|
| `polyscene` | the engine: realism gates gate, the story tiers pick |
| `polyscene-trendy` | the same engine under a different clingo configuration |
| `random` | the same board and the same gates with the **objectives ignored** (`--opt-mode=ignore`, randomized polarity) — an admissible telling nobody chose. Isolates what the objective stack is worth |
| `base-rate` | the engine not consulted at all: beats drawn from the empirical class frequencies the record showed **before** `T`, spread over the panel by how much of the epidemic each country was carrying. The forecaster's climatology baseline |

`random` is the sharper null of the two, and it has to be the *same
program* with the objectives switched off rather than a uniform random
action sequence — such a sequence is not even admissible, so beating it
would prove nothing about the story tiers.

**Every `.json` in `arms/` is run.** Nothing filters the set; to leave an
arm out, delete its file.

## Experiment configuration

```
experiment/
├── exp-details.json        limits + the grid + the scoring defaults
└── arms/
    ├── polyscene.json
    ├── random.json
    └── base-rate.json
```

```jsonc
// exp-details.json
{
    "cfgs": {
        "timelimit": "01:00:00",        // also "60m" or 3600
        "memorylimit": "16GB",
        "slurm-time-headroom": "00:10:00",
        "slurm-memory-headroom": "2GB",
        "slurm": { "cpus-per-task": 1, "partition": null,
                   "max-parallel-jobs": 50, "max-array-size": 1000 }
    },
    "grid": {
        "topics":    ["outbreak"],
        "horizons":  [4, 6, 8, 10, 12],
        "budgets":   [30, 120, 600],     // seconds of solving PER SCENARIO
        "scenarios": 8,                  // k
        "feature-sets": [                // which axes a cell spreads on
            {"name": "terminal",
             "axes": ["terminal_transmission", "terminal_stringency"]}
        ],
        "windows": {
            "outbreak": {"panel": ["KR","IT","VN","TH","SG","US"],
                         "as-of": ["2020-03-15", "2020-05-01"]}
        }
    },
    "scoring": {"primary": "beat-class", "primary-threshold": 0.5,
                "thresholds": [0.25, 0.5, 0.75, 1.0]}
}
```

The **budget axis is the point** of asking the question this way. A cell
that misses at 30 s and hits at 600 s says the telling was reachable and
the solver had not got there yet — a different finding from a board that
never admits it. The **horizon axis** is the sanity check: accuracy
should decay with horizon, and a row that does not decay is a warning
that the bar is too loose to discriminate.

A window whose realized end has not arrived yet is **dropped and
reported**, never silently kept: a scenario cannot be scored against time
that has not happened.

```bash
polybench plan --exp-dir experiment --today 2026-07-27
# 1440 cells
#   per-arm     base-rate:360, polyscene:360, polyscene-trendy:360, random:360
#   per-horizon 4:288, 6:288, 8:288, 10:288, 12:288
```

## Sandbox layout

```
sandbox/
├── cells.json                  the resolved cell list (what "attempted" means)
├── cmds/<arm>.txt              one polybench-run command per line
├── slurm/polybench-<arm>.sbatch    job array, one index per line of that file
├── slurm/submit_all.sh
├── run_local.sh                the same commands, N at a time, no scheduler
├── results/<arm>/<cell>.json
├── errors/                     tracebacks of crashed cells
├── analysis/                   results.csv, summary.txt, summary.json
└── report/                     results.txt, *.tex, plots/
```

## What a cell records

The cell and arm identity, the limits it ran under, `build`/`solve`/
`score` seconds, peak memory, the grounded program's atom and rule
counts, clingo's conflict and choice counts, **every generated telling
with its beats, features, implied closing board and full verdict**, the
record it was scored against, and a status:

| status | meaning |
|---|---|
| `SCORED` | tellings generated and scored |
| `NO-STORY` | the board admits none, or the budget ran out before the first model |
| `NO-RECORD` | the record says nothing about this window — out of the denominator |
| `TIMEOUT` / `MEMOUT` | the cell's own limit fired |
| `ERROR` | it crashed; the traceback is in `errors/` |
| `KILLED` | the scheduler killed the job before it could report |
| `MISSING` | the cell never produced a result at all |

Limits are enforced twice, as in `aspbench`: the runner arms its own
alarm and address-space limit, and slurm gets those *plus* headroom, so a
cell that runs out of time comes back as a `TIMEOUT` row with whatever it
had rather than as a missing file and a line in the accounting log.

## Profiling

```bash
polybench profile --topic outbreak --horizon 10
polybench profile --topic outbreak --horizon 12 --what stages solvers
```

Four instruments, each answering a different question:

| instrument | question |
|---|---|
| `stages` | which phase costs what: `topic.ground()`, the ASPPlanner compile, clingo's grounding, and the solve |
| `python` | cProfile over the whole run — worth reading only if `stages` says the Python side matters |
| `layers` | **ablation** over the engine's 13 encoding files: drop one, re-ground, diff the atom and rule counts |
| `solvers` | the same cell under each clingo configuration, with its cost vector beside its time |

The layer ablation is safe by construction *here and nowhere else*: every
engine read-back is declared `#defined`, so a dropped layer makes
dependent rules go quiet rather than fail to ground. That property is
what turns a layer-by-layer cost attribution into a five-line experiment
instead of a fork.

`solvers` reports the **cost vector beside the time**, because that is
the number that matters: a configuration that is faster to a *worse*
optimum has not sped anything up, it has changed the question.

### What the first profiling run found

On the offline outbreak board, measured on this machine.

**The solve dominates; grounding is nearly free.** At h8 the engine
builds in 0.29 s (2.8% of the run) and solves for 10.3 s; at h12 it
builds in 0.64 s and solves for 232 s. The grounded program goes 34 k
atoms / 65 k rules at h4 to 95 k / 220 k at h8 to 197 k / 538 k at h12 —
roughly quadratic in horizon. **Optimising the Python side would buy
nothing**, which is why `--what python` is off by default.

**The solver configuration is worth more than any code change, and which
one wins is instance-dependent.**

| config | h8 | h12 |
|---|---|---|
| `bb,lin` (engine default) | 10.4 s, proven | 232 s, proven |
| `bb,dec` | **2.4 s, proven** | 300 s, **not proven** |
| `usc,k` / `usc,oll` | ~2.7–4 s, proven | not proven, worse cost |
| `bb,lin --configuration=trendy` | 16.6 s (slower) | **107 s, proven** |
| `bb,lin -t 4` | 6.4 s | **83 s, proven** |

`bb,dec` is 4.3× faster at h8 and reaches the same cost vector — then
fails to *prove* it at h12 where `bb,lin` does. `trendy` is the mirror
image. All configurations agree on the optimum whenever they prove it.
Four threads is the largest single win and is **not free**: the engine
pins `-t 1` deliberately, because a portfolio's anytime incumbent
depends on thread timing and two runs of one instance stop telling the
same story. Reported, not adopted.

None of this is baked into the engine. `polyscene-trendy` is an **arm**,
so a sweep produces the evidence rather than assuming it.

**The layer ablation separates size from difficulty**, and they are not
the same layer (h8, `k=1`):

| layer dropped | atoms saved | solve vs baseline |
|---|---|---|
| `scenario-core.lp` | 93.6% | — *(0 scenarios: load-bearing)* |
| `reification.lp` | 28.9% | 0.27× |
| `chain.lp` | 12.6% | **4.36× SLOWER** |
| `realism.lp` | 5.4% | 0.18× |
| `roles.lp` | 0.4% | **4.36× SLOWER** |
| `consequence.lp` | 0.3% | 0.57× |
| `features.lp` | 0.7% | 1.53× |

Three readings, none of which a stopwatch alone would give:

* **`realism.lp` is where the solve time goes** — dropping it takes the
  solve to 18% of baseline for 5% of the program. The implausibility
  families are the expensive part of the run, and they are pure gate.
* **`roles.lp` and `chain.lp` PAY FOR THEMSELVES several times over.**
  Removing either makes the solve **4.4× slower**, and `roles.lp` costs
  0.4% of the grounding to do it. The @4 depth and @3 spine objectives
  are not overhead — they prune hard enough to be the reason the search
  terminates. Anyone tempted to drop an objective tier "for speed"
  should read this row first.
* **`features.lp` is not free after all.** The module is documented as
  pure read-out that "cannot change which stories are generated", and
  that is true of the *models* — but dropping it makes the solve 1.5×
  faster, so it does cost something at h8. Worth knowing before enrolling
  more axes.

`solve s` measures how hard the problem is *without* a layer, not time
spent *inside* it. Read the direction, not just the magnitude.

## What the first validation sweep said

36 cells (3 as-of dates × 2 horizons × 2 budgets × 3 arms, `k=4`, panel
`KR IT VN TH SG US`), run to check that the pipeline produces meaningful
numbers. **It is far too small to conclude anything about the engine**,
and it is recorded here because two of its findings are about the
*harness* and are worth knowing before a real campaign:

| arm | hit@k (beat-class ≥ 0.5) | ≥ 1.0 | mean beat-class | observable |
|---|---|---|---|---|
| `base-rate` | 100% (12/12) | 16.7% | 0.688 | 1.00 |
| `polyscene` | 66.7% (8/12) | **33.3%** | 0.585 | 0.83 |
| `random` | 66.7% (8/12) | 0.0% | 0.492 | 0.89 |

* **The climatology null is strong, and that is the point of having it.**
  `base-rate` wins at the loose bar. It draws policy moves from OxCGRT's
  own pre-`T` counts, and in spring 2020 "expect more closures, in the
  worst-hit country" was an excellent forecast. Any claim the engine
  makes has to clear this, not clear zero.
* **The ordering flips at the strict bar.** Only `polyscene` gets whole
  tellings exactly right (33.3% at ≥ 1.0, against 16.7% and 0%). If that
  survives a real campaign it is the shape of the actual result: the
  engine is not better at guessing *what sort of thing* happens, it is
  better at getting a *whole coherent sequence* right.
* **The harness's own diagnostics fired.** Neither the budget row nor
  the horizon row moved at all — and the tables say in place what that
  means: at `n=12` with a 0.5 bar, this design has no discriminating
  power. Run the full grid before reading anything into the numbers.

## The three oracles, and what each can actually judge

An oracle is not a lookup — it is a reading of lossy sources, and what it
can settle differs sharply by topic. That is why `analyze` reports each
topic **in the mode its own record supports**, chosen by whether the
record is beat-rich or beat-poor, rather than averaging them together.

| topic | realized stream | observable | judges |
|---|---|---|---|
| `outbreak` | OxCGRT + JHU case series, **fetched** | 35/50 actions | `beat-class` — dozens of typed beats per window |
| `macrofin` | BIS levels, quarterly, **fetched** | 9/41 actions | `terminal` — a handful of beats, but a full closing board |
| `cameo` | GDELT, **fetched** | 54/54, **at root level only** | `beat-root` — the vocabulary is not invertible |

`analyze` picks each topic's mode by whether its record is beat-rich or
beat-poor, so a cameo row is never read as though it meant what an
outbreak row means.

### `outbreak` — the richest, and the one the roadmap put first

For the reason the roadmap gives: **OxCGRT is the realized action stream
and it is fetched, not vendored.** Indicator floor-crossings map
essentially one-to-one to policy actions, and the case series gives the
epidemic ladder. This is the only topic where beat-level scoring
genuinely discriminates.

### `macrofin` — state-only, deliberately

`MacrofinGrounder._at()` already takes the quarter as a parameter, so
reading the panel at T+1 … T+h is the same code with a later `as_of`.
One grounder is walked forward by moving its `as_of`, because `_bis`
memoizes each parsed bulk CSV on the instance and a fresh grounder per
quarter would re-parse tens of megabytes h+1 times over.

What it **cannot** do is beats, and that is a property of the sources:
BIS publishes *levels*, and the two sources carrying the action stream
(IMF iMaPP, Laeven–Valencia) are vendored spreadsheets that
`examples/macrofin/data/` does not hold. So 32 of 41 actions are
unobservable with a stated reason, and the beat modes correctly come
back as "no opinion" rather than as zeros.

Nine actions survive, because some ladder transitions have exactly one
action in the domain that produces them — `calm`→`boom` is
`loosen-borrower` and nothing else. The rest are reported as gaps rather
than guessed:

```
funding-open -> wary      reprice / reprice-calm / reprice-peer   (3 ways)
space-ample  -> tight     guarantee-deposits / recapitalize       (2 ways)
space-tight  -> exhausted guarantee-deposits-tight /
                          recapitalize-tight / nationalize        (3 ways)
```

**Without `laeven-valencia.csv` the record can never report `in-crisis`,
`resolved`, `shut-out` or `in-default`** — they are set only from the
crisis catalogue. Drop the file in and the ladder deepens on *both*
sides at once, because both sides go through the same classifier. The
record says so as a gap on every window.

A macrofin beat is a **quarter**, so a horizon-8 window spans two years
and the as-of list is spaced accordingly. Statistical power is
structurally lower than outbreak's.

### `cameo` — root-level, because the vocabulary is not invertible

`window_frequencies(anchor, days)` and `window_relations()` already take
an arbitrary anchor, so the forward walk is the same call with a later
date, over a cache that is warm per publish-day. The data is not the
problem. **The mapping is.**

`tables.OBSERVABLE` sends 54 domain actions to 15 CAMEO roots, and
inverting it is not a function:

| root | actions sharing it |
|---|---|
| `08` | 12 — ceasefire, surrender, concede, deescalate, lift-sanctions, withdraw, demobilize, … |
| `17` | 8 — impose-sanctions, counter-sanctions, crackdown, crush-uprising, … |
| `19` | 7 — attack, strike, offensive, occupy, liberate, join-war, skirmish |

**51 of 54 (94%) share a root**; only `summit`, `threaten` and
`reject-mediation` are uniquely recoverable. Scoring at action level
would not merely be noisy, it would be wrong in a specific direction: a
telling that named the right kind of move between the right parties
would be marked a miss for picking the wrong sibling. So cameo scores
`beat-root` and `beat-family`, and returns "no opinion" for the rest.

**The salience threshold is the other load-bearing choice, and the one
to check first if a sweep looks too easy.** GDELT is a census of news
*mentions*: measured on six major countries, every dyad-week carries
about fifteen active roots and the median root holds 3.5% of the pair's
traffic. A first pass at "floor 8 events, 6% share" kept **638 of 3394**
observations — four fifths of everything sayable — and against that
record any telling, including a random one, scores near 1.0.

What the distribution actually shows is a clear dominant mode per
dyad-week, and it is the true reading: Russia–Ukraine runs 29% root-19
(material conflict); China–Israel ran 60% root-04 (consultation) in a
week it was talking. So the record keeps the **top 2 roots per pair-week**,
each holding ≥ 20% of that pair's traffic and ≥ 10 coded events —
145 of 3394, which discriminates. All three numbers are first guesses,
and every run reports how many observations survived.

`history_weeks` is set per arm (default 4, not the topic's own 26): it
is a real modelling input *and* the one knob that decides whether a cell
touches the network, since 26 walks half a year of daily GDELT back
from T.

## Adding a topic

Write an `Oracle`: `realized()`, `family_of()`, `observable()`,
`terminal_of()`, `feature_record()`, `base_rates()`, and register it. The
registry is lazy, so a harness with no data dependencies installed can
still generate a sweep — and `polybench check` will tell you the moment
a table stops covering its domain.

Feature sets are **per topic** (`windows.<topic>.feature-sets`), because
a spread axis is a name in that topic's own program: asking macrofin to
spread on `terminal_transmission` is not a thin sweep, it is an
assertion failure inside the engine.

## Known limits of the outbreak oracle

Stated rather than buried, because they bound every number above:

* **C8 is one national level and the domain models a bilateral posture**,
  so one realized travel-control move fans out to every corridor the
  country has — the same overstatement the opening board already makes,
  kept identical on purpose. It inflates the record, which makes
  precision *easier*; recall is reported separately for that reason.
* **A rung move of more than one step has no jump action**, so it chains
  (`clear` → `clusters` is `seed` then `establish`) and lands two beats
  inside one week. Those beats are recorded at confidence 0.6.
* **The epidemic ladder counts over a 14-day window**, so consecutive
  weekly beats overlap by seven days and a transition at beat `k` is
  half-driven by data already inside beat `k−1`.
* **Nine feature axes cannot be settled at all** and are excluded from
  the feature score — `support_source` (no source records aid),
  `containment_mode` (two of its seven readings are invisible), and the
  engine's structural axes, which are properties of a telling rather than
  of the world.

Every one of these is emitted as a `gap` on the record, counted in
`analyze`'s gap table, and never allowed to read as a miss.
