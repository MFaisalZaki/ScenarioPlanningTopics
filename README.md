# nrr-topics

Risks from the UK **National Risk Register 2026** (NRR), written as scenario
planning problems for [polyscene](https://github.com/MFaisalZaki/polyscene).

Each topic is one risk. Its domain (what *can* happen) is built with the
unified_planning API. An instance (what *is* the case, and what each actor
wants) fills it in. The result is a unified_planning `Problem` plus polyscene
`Criteria`, which every polyscene backend takes.

```python
from unified_planning.shortcuts import AnytimePlanner
from nrr_topics import load

problem, criteria = load("power_outage")          # the development instance
params = {"backend": "asp", "criteria": criteria}  # or "compiled"
with AnytimePlanner(name="polyscene", params=params) as planner:
    for result in planner.get_solutions(problem):
        print(result.plan)
```

## The topics

The six risks the NRR 2026 spotlights. Impact and likelihood are the
register's: likelihood band 3 is 1–5% and band 4 is 5–25%, over 5 years for
non-malicious risks and 2 years for malicious ones.

| Key | NRR risk | Impact, likelihood | Happenings (the world's moves) | Actors |
|---|---|---|---|---|
| `power_outage` | 25a National power outage | catastrophic, 1–5% | voltage surge, an operator's service fails, a generator runs out of fuel | system operator, water company, telecoms, Cabinet Office |
| `water_supply` | 38 Water infrastructure failure; cyber attack: water infrastructure | catastrophic, 5–25% | treatment failure, contamination, main burst | water company, local resilience forum, hostile group |
| `flooding` | 53b Fluvial flooding | significant, 1–5% | heavy rain, overtopping, substation floods, river falls | Environment Agency, resilience forum, distribution network operator |
| `pandemic` | 56 Pandemic ("disease X") | catastrophic, 5–25% | emergence, hospital surge | UKHSA, government, NHS |
| `terrorism` | 3 Terrorist attack in a publicly accessible location | significant, >25% | radicalisation, tip-off | a cell, counter-terrorism police, venue operator |
| `state_threats` | 10 Attacks on infrastructure (threats from states) | significant, 1–5% | services degrade | hostile state, UK government |

Each module's docstring in `src/nrr_topics/risks/` gives the register's
reasonable worst case it follows, and what each action stands for.

## Layout

```
src/nrr_topics/
  topic.py        RiskTopic (the domain builder) and Instance (one situation)
  risks/          one module per risk: its domain, built with unified_planning
  sources/        where instances come from
    __init__.py   InstanceSource, FileSource (the JSON files below)
    news.py       GdeltSource, GoogleNewsSource: the planned news sources (not built)
  check.py        judged_scenarios: the judge's answer by brute force (small instances)
instances/<topic>/dev.json   the hand-written development instances
tests/            every topic through both backends
```

## Writing a domain

A topic subclasses `RiskTopic`, names its happenings, and builds its domain
in `build`:

```python
class PowerOutage(RiskTopic):
    key, nrr, title = "power_outage", "25a", "National power outage"
    happenings = ("voltage_surge", "service_fails", "fuel_runs_out")

    def build(self, problem):
        operator = self.type("operator")
        grid_up = self.fluent("grid_up")
        backup_on = self.fluent("backup_on", o=operator)
        self.action("switch_to_backup", {"o": operator},
                    pre=lambda o: [Not(grid_up()), Not(backup_on(o))],
                    eff=lambda o: [(backup_on(o), True)])
```

Rules that keep a domain readable by both backends and the judge:

- **The actor comes first.** An actor's action names its actor as its first
  parameter, and that object must be in the instance's `actors`. If the
  target isn't the second parameter, or there is none, set `principals`
  (see `terrorism.py`).
- **The world's moves are happenings.** A hazard or a cascade is a happening.
  An action with no parameters has no actor, so it must be a happening.
- **A happening must matter to an actor.** Some later actor action must read
  what it changed, or the judge refuses the telling.
- **Keep it small.** Domains have boolean fluents and 7–9 action schemas, and
  instances have a budget of 5. That keeps the brute-force check in
  `check.py` to seconds.

## Instances

An instance is a JSON file of the topic's objects, opening facts and stakes.
Facts and fluents are written as PDDL atoms.

```json
{
  "topic": "power_outage",
  "title": "national blackout after a voltage surge",
  "source": {"kind": "hand-written"},
  "objects": {"operator": ["neso", "water_co", "telecom"], "agency": ["cabinet_office"]},
  "init": ["(grid_up)", "(system_operator neso)", "(service_up water_co)", "(service_up telecom)"],
  "actors": ["neso", "water_co", "telecom", "cabinet_office"],
  "preferences": [["water_co", "(service_up water_co)", true, 2]],
  "concerns": ["(grid_up)", "(service_up water_co)", "(service_up telecom)"],
  "conventional": {"(grid_up)": true},
  "budget": 5
}
```

`preferences`, `concerns`, `conventional` and `budget` are polyscene's
criteria fields (polyscene's README, "The criteria file"). The topic adds
`happenings` and `principals` from its domain. An instance whose names don't
fit the domain is refused before any backend runs.

**From the news, later.** The development instances are hand-written. A news
source (`sources/news.py`) will fill the same fields from GDELT or Google
News coverage:
- entities become typed objects;
- reported events become opening facts;
- `source` records the query and the articles each fact came from.

The domain never changes with the source. `news.py` states the contract;
both sources currently raise `NotImplementedError`.

## Do the backends agree?

On every development instance, the asp backend returns exactly the scenarios
the judge finds by brute force, and the compiled backend returns one that the
`polyscene-validator` accepts:

| Topic | Scenarios (budget 5) | Judge by brute force | asp backend, all of them |
|---|---|---|---|
| `power_outage` | 19 | 1.1 s | 0.1 s |
| `water_supply` | 70 | 6.7 s | 0.1 s |
| `flooding` | 64 | 5.7 s | 0.1 s |
| `pandemic` | 32 | 2.9 s | 0.1 s |
| `terrorism` | 14 | 0.2 s | 0.1 s |
| `state_threats` | 38 | 1.4 s | 0.1 s |

`tests/test_topics.py` checks this for every topic.

## Setup

```bash
scripts/setup.sh        # venv with polyscene from ../main, then these topics
venv/bin/python -m pytest
```
