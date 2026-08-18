# Horizon sweep — six-power board, 1 Jan 2026

The paper's experiment run: one board (United States, Israel, Iran,
Russia, China, Ukraine) grounded from GDELT **as of 2026-01-01** with
**13 weeks (three months) of history** behind the data-derived rates,
solved at **horizons 5 through 10** (one week per beat). Each horizon
enumerates a spread of scenarios distinct on the axes the paper
differentiates by — who the focal country is (`protagonist`), where
the focal quarrel ends and with whom (`focal_terminal_relation`), who
the opposition is (`antagonist`), and who enters on which side
(`third_party_entry`) — so "ends at war with X" / "ends allied with
X" / "Y joins for the focal country" / "the story centers on Z
instead" are different scenarios by construction. With `SCENARIOS`
unset the run enumerates ALL distinct combinations the board admits,
until the axes are exhausted.

**The budget is per scenario, not per horizon.** Every enumerated
scenario gets its own `BUDGET` seconds of solving, and the closing
round that proves exhaustion spends up to one more — so a horizon
yielding N scenarios costs up to `(N+1) × BUDGET` of solve time. At
the default 300s, plan for tens of minutes per horizon and hours for
the full sweep; cap with `SCENARIOS=K` when wall clock matters more
than completeness.

## Run

```sh
sh run.sh                      # full sweep, horizons 5..10
BUDGET=900 sh run.sh           # more solving time per scenario
HORIZONS="8 9 10" sh run.sh    # a partial sweep / resume
SCENARIOS=6 sh run.sh          # cap the spread at 6 scenarios/horizon
```

`run.sh` builds the venv itself (via `setup.sh`) if it is missing, so
on a fresh server a clone + `sh run.sh` is the whole procedure.

## Artifacts (per horizon H, under `results/`)

| file | what it is |
|---|---|
| `2026-01-01-hH.lp` | the complete logic program handed to clingo — re-runnable standalone (`clingo <file>`, python-enabled build; header carries a no-binary fallback) |
| `2026-01-01-hH.md` | the narrated scenarios: world tables, every telling, how the tellings differ |
| `2026-01-01-hH.ledger.json` | machine-readable account: cost vector, roles, premise, per-beat drivers, every implausibility charge |
| `hH.log` | the run's full console output |

## GDELT cache

The first run downloads the window's GDELT daily exports (Oct 2025 –
Jan 2026) into `topics/cameo/gdelt-cache/`. To run on a machine
without network access (or to skip the download), copy that directory
from a warmed machine first — the runs are then fully reproducible
offline from the cache.
