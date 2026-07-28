# experiments — the incident backtests

Did the generator, shown the world as it stood **the week before**, put
the incident that then happened among its k stories?

Each file under `incidents/` is one world incident, self-contained: its
own GDELT panel, its own engine arguments, the as-of dates to generate
from (the lead-time axis, every one strictly before the onset), and —
because we know what we are searching for — the **expectation**: the
beats and closing standings the realized incident amounts to, written
in the domain's own vocabulary. A validator then judges every generated
telling against that expectation directly. No oracle walks the record
forward; the record already walked, and the incident file is its
summary.

```sh
venv/bin/python experiments/run.py experiments/incidents/russia-ukraine-2022.json
venv/bin/python experiments/run.py experiments/incidents/*.json --arm all  # the campaign, nulls included
venv/bin/python experiments/run.py ... --dry-run                         # no network, no solve
venv/bin/python experiments/validator.py                                 # self-test
venv/bin/python experiments/validator.py results/<incident>/<as-of>*.json  # re-judge, no re-solve
```

The claim under test is **containment, not forecasting** — the engine
attaches no probability, by design. A hit means: the realized incident
was among the k admissible stories the machinery chose to tell from
pre-incident data. The lead-time axis is the sanity check: hits should
decay as the lead grows, and a bar that does not decay is too loose to
discriminate.

## Anatomy of an incident file

```jsonc
{
  "name": "russia-ukraine-2022",
  "onset": "2022-02-24",                    // first day of the incident
  "panel": ["RUS","UKR","USA","POL","BLR","DEU"],  // its own GDELT cast
  "as_of": ["2022-02-17", "2022-02-10", "2022-01-27"],  // leads, all < onset
  "engine": {"horizon": 6, "budget": 300, "scenarios": 6,
             "spread": ["focal_terminal_relation", "settlement_mode",
                        "third_party_entry"],
             "history_weeks": 4},
  "expect": {
    "beats": [ {"action": "attack", "actor": "RUS", "target": "UKR"},
               {"action": "mobilize", "actor": "RUS", "target": "UKR",
                "optional": true} ],
    "terminal": [ {"pair": ["RUS","UKR"], "any_of": ["in-conflict"]} ]
  }
}
```

Beat specs name interstate parties with `actor`/`target`
(`either_direction` flips the dyad; direction is strict by default) or
domestic ones with `country`. `optional` beats are reported but never
required. Terminal specs name a pair's closing ladder level (`any_of`,
where `"neutral"` means *none* of tense/hostile/in-conflict) or a
country flag such as `reformed`.

## The three bars

| bar | a telling passes when |
|---|---|
| `exact` | the named action happened between the named parties |
| `class` | an action of the same **CAMEO root** happened between them — attack, strike, offensive and skirmish are root-19 siblings, and the news record itself cannot tell them apart, so neither should the bar that decides "predicted" |
| `terminal` | the simulated closing board carries the expected standings |

**predicted** = every required beat matched at `class` + every terminal
expectation holds. **hit@k** = any of the k tellings predicted. `exact`
is reported beside it; the earlier pilot's shape (whole coherent
sequences exactly right being the engine's edge over base rates) makes
the strict bar the one to watch.

The closing board comes from replaying the plan over the task with
`unified_planning`'s simulator — the same semantics the planner
validated the plan against. A replay that fails yields "no opinion",
never a guess, and the beat bars alone then decide.

## The arms

A hit rate with nothing to compare it against is unreadable: k
tellings over an h-beat window match *something* by chance, and how
often is exactly what the nulls measure. `--arm all` runs all three on
the same cells; compare arms only on cells every arm produced a
result for.

| arm | what it is | what it isolates |
|---|---|---|
| `polyscene` | the engine: realism gates gate, the story tiers pick | the claim |
| `random` | the SAME program, objectives ignored (`--opt-mode=ignore`, randomized polarity, seeded) — an admissible telling nobody chose | what the objective stack is worth. A uniform random action sequence would prove nothing: it is not even admissible |
| `base-rate` | the engine not consulted: beats drawn from the pre-T event record, weighted by count, spoken as a uniformly chosen domain sibling of the drawn root; closing board = the opening board unchanged | the forecaster's climatology — "more of the same, and nothing moves." On incident windows this null *should* miss the jump; that is what an incident is |

Null seeds derive from the as-of date unless `--seed` is given, so
reruns reproduce.

## What keeps the numbers honest

- **Vocabulary gaps are not misses.** The domain has static gates:
  `attack` needs adjacency, `strike` needs strike reach (every major
  power plus the curated regional strike forces —
  `GdeltGrounder.STRIKE_REACH`, domain v17). An expected beat the
  vocabulary cannot express is announced before solving and excluded
  from the scored denominator — the failure is the domain's reach,
  not the scenario's judgment. The first such gap found this way
  (Israel–Iran: neither adjacent nor, under v16, reaching) is what
  motivated the v17 `strike-reach` split; the check remains for the
  next one.
- **Era-correct boards.** The grounder's curated tables are
  validity-dated (`examples/cameo/grounder.py`, "validity-dated curated
  entries"): a 2022-02-10 board carries no post-invasion sanctions,
  Ukraine's economy rung is its 2021 budget, Armenia still holds its
  CSTO tie in 2023 and has lost it by 2025. Dates are era-level
  (month precision) and editorial, like the tables themselves.
- **No peeking.** Every `as_of` is strictly before the onset (the
  runner refuses otherwise), and the grounder's history walk runs
  backward from it. The one deliberate softness: `expect` blocks were
  written knowing what happened — that is the point — so the guard
  against flattery is the incident SET (escalations, two domestic
  collapses, one thaw), not any single file.
- **A thaw incident.** `armenia-azerbaijan-2025-peace` is the guard
  against an engine that only ever predicts war — and against a bar
  that a "more of the same" reading would pass.
- **Re-judging is free.** Result files embed beats, closing boards,
  the expectation and the era traits, so editing an expectation and
  re-running `validator.py results/...` costs a re-read, not a solve.

## The incident set

| file | class | the searched-for telling |
|---|---|---|
| `russia-ukraine-2022` | interstate onset | RUS attacks UKR; war at close |
| `india-pakistan-2025` | interstate exchange | IND war beat on PAK; closes short of standing war |
| `azerbaijan-armenia-2023` | interstate onset | AZE war beat on ARM; hostile close |
| `israel-lebanon-2024` | escalation of a running conflict | ISR war beat on LBN; war at close |
| `iran-israel-2025` | onset, non-adjacent | ISR strike on IRN (expressible since domain v17's strike-reach); the doctrine's sharpest test |
| `syria-government-falls-2024` | domestic collapse | SYR ladder runs to government-falls; reformed |
| `bangladesh-uprising-2024` | domestic collapse | BGD ladder runs to government-falls; reformed |
| `armenia-azerbaijan-2025-peace` | thaw | ARM-AZE settle; tense-or-better close |

## Costs and caches

A cell needs the GDELT daily exports for its window plus
`history_weeks` behind it and shares `examples/cameo/gdelt-cache/`
with every other run — one file per publish day, cached forever, so
the first run of an incident downloads (7 × (1 + history) days per
lead, ~25–180 MB/day) and every rerun is network-free. `--dry-run`
touches nothing; `--warm` fetches everything and solves nothing.
Budgets are per scenario: a k=6 spread may take up to 6 × 300 s per
lead.

## Running the campaign

One command on a cluster, one without:

```sh
experiments/campaign.sh --partition <p>            # generate + warm, print the submit
experiments/campaign.sh --partition <p> --qos <q> --submit   # ...and submit it
experiments/run_local.sh -j 2                      # no scheduler: same campaign, locally
```

`campaign.sh` chains the three steps and passes every other flag
through to the generator; `warm.sh` is the middle step on its own
(run it on a networked node, interrupt freely, re-run to resume);
`run_local.sh` runs incidents N at a time with one log each under
`local-logs/`, defaulting to the same `--arm all` the array runs.

Underneath, `gen_slurm.py` (stdlib-only — plan a sweep anywhere)
writes a job array with **one task per incident**; each task runs
run.py on its own self-contained file, covering every lead under the
chosen arms:

```sh
python experiments/gen_slurm.py --arm all --partition <p> --qos <q>   # -> slurm/
venv/bin/python experiments/run.py experiments/incidents/*.json --warm  # networked node!
experiments/slurm/submit.sh
```

`slurm/manifest.json` maps array index → incident with a per-incident
time ceiling (budgets × leads × engine arms, plus grounding/compile
overhead and 25% headroom); the array's shared `--time` is the largest
of them, overridable with `--time`. Engine overrides (`--budget`,
`--scenarios`, `--horizon`, `--seed`, `--out`) pass through to every
task and are folded into the estimate.

**Warm first, always.** Compute nodes are assumed offline; `--warm`
runs the grounding and record reads for every lead into the shared
per-day cache (interrupting is safe, re-running resumes). Beware the
failure mode of skipping it: a day the grounder cannot fetch is a
warning on stderr and a **thinner window**, not an error — an
offline node quietly grounds a sparser board and the sweep then
measures your cluster's firewall, not the engine. The task log's
`unavailable` lines are the tell.

## Lineage

This directory replaces the old `benchmarks/` polybench harness
(deleted; git history holds it). What polybench established carries
over as design here: precision over observable claims only, gaps
reported rather than guessed, nulls before conclusions, re-scoring
without re-running. What changed: windows are incident-anchored rather
than calendar-swept, and the oracle is replaced by a per-incident
expectation — we know what we are searching for, so the judge should
say exactly that. The null arms carry over rewired: `random` rides the
engine's `solver_args` knob, `base-rate` draws from the same window
counts the frequency family reads.
