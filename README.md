# nrr-topics

Scenario planning problems for
[polyscene](https://github.com/MFaisalZaki/polyscene): six risks from the UK
**National Risk Register 2026** (NRR), two worlds from the game
*Paper Walls*, and one of conflict between countries.

Each topic is one domain (what *can* happen). An instance (what *is* the
case, and what each actor wants) fills it in. The result is a
unified_planning `Problem` plus polyscene `Criteria`, which every polyscene
backend takes. A risk's domain is built with the unified_planning API; the others
are PDDL files.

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

### Risks

The six risks the NRR 2026 spotlights. Impact and likelihood are the
register's: likelihood band 3 is 1–5% and band 4 is 5–25%, over 5 years for
non-malicious risks and 2 years for malicious ones.

| Key | NRR risk | Impact, likelihood | Actions | What it covers |
|---|---|---|---|---|
| `power_outage` | 25a National power outage | catastrophic, 1–5% | 37 | shortage, demand control or a planned rota, collapse, black start, reconnection, backup power, military aid, the regulator |
| `water_supply` | 38 Water infrastructure failure; cyber attack: water infrastructure | catastrophic, 5–25% | 35 | works and mains failing, an attack on the controls, contamination, notices, bottled water and tankers, evacuation, compensation and enforcement |
| `flooding` | 53b Fluvial flooding | significant, 1–5% | 34 | alerts and warnings, barriers, evacuation, rescue, substations, the hospital, recovery and the investigation |
| `pandemic` | 56 Pandemic ("disease X") | catastrophic, 5–25% | 31 | tracing, restrictions and reopening, hospitals, care homes, vaccines, income support, public fatigue, an inquiry |
| `terrorism` | 3 Terrorist attack in a publicly accessible location | significant, >25% | 35 | prevention, threat levels, protecting venues, the emergency response, recovery and the inquiry. The attacker's side is abstract |
| `state_threats` | 10 Attacks on infrastructure (threats from states) | significant, 1–5% | 32 | sabotage, hired proxies, cyber footholds and disinformation, against attribution, warnings, arrests, repair and an ally |

### Geopolitics

| Key | Actions | What it covers |
|---|---|---|
| `cameo` | 100 | countries that demand, threaten, sanction, mobilize, strike, blockade, occupy, mediate, settle, aid and ally, and what goes on below the threshold of war (cyber attacks, militias, detained citizens, gas cut off, a nuclear programme); their people at home, in revolt and in flight; the Security Council, a court and a relief agency; after the [CAMEO](https://www.gdeltproject.org/data/lookups/CAMEO.eventcodes.txt) event codes |

Its `dev` instance is set between six countries in the week of 25 to 31 December
2020. How hostile each pair is, who talks, where the street is discontented and
most trade ties were read from GDELT; alliances, borders, sanctions, economies,
who is revisionist and many stakes are the topic's own editorial assumptions.
The Security Council, its permanent members, and Iran's disputed and inspected
nuclear programme are from the public record, and the stakes in them editorial. So
is its opening as not `enriching`, which here means a step well beyond the level of
late 2020, itself over the limits of the 2015 deal.
What it tells is what the criteria admit, not a claim about these countries or a
forecast. `three_capitals` is the same week cut to three. The other five are set
between invented countries, along one conflict: `winter_gas` and
`restive_street` before the war, `allied_war` and `occupied_border` in it, and
`uneasy_truce` after it.

### Games

From the prototypes of [Polyscene-Games](https://github.com/MFaisalZaki/Polyscene-Games)
(branch `claude/engine-setup`, `prototypes/paper-walls-branches-concept`).

| Key | Actions | What it covers |
|---|---|---|
| `paper_walls` | 41 | an archivist, an informer, a dissident and an officer in the last weeks of a one-party state |
| `paper_walls_act1` | 66 | act one of the game: plan weeks 40 and 41, nine people around one ledger |

The prototypes, and the original `cameo`, also have rules written for the ASP
engine alone (laws, licences, unknowns, drifts and axes). The criteria language
cannot state these. Where they matter, the topics express them as preconditions,
opening facts and happenings.
Each module's docstring says what was kept.

Each module's docstring says what the topic follows (for a risk, the
register's reasonable worst case) and what its actions stand for.

## Layout

```
src/nrr_topics/
  topic.py        Topic (a domain and its criteria), RiskTopic (built in Python),
                  PddlTopic (read from PDDL), Instance (one situation)
  risks/          one module per risk
  games/          one module and one PDDL domain per game world
  geopolitics/    the same for conflict between countries
  sources/        where instances come from
    __init__.py   InstanceSource, FileSource (the JSON files below)
    news.py       GdeltSource, GoogleNewsSource: the planned news sources (not built)
  check.py        python -m nrr_topics.check: one topic through the judge and both backends
instances/<topic>/  the instances; dev.json is the default one
tests/            properties, tested with Hypothesis
  strategies.py       what they are tested on: changed instances, walks, states
  test_topics.py      every instance of every topic, and changes of them,
                      through the backends
  test_plausibility.py  what no topic may tell
```

## Writing a domain

A topic subclasses `RiskTopic`, names its happenings, and builds its domain
in `build` (shortened from `power_outage.py`):

```python
class PowerOutage(RiskTopic):
    key, nrr, title = "power_outage", "25a", "National power outage"
    happenings = ("voltage_surge", "service_fails", "fuel_runs_out")

    def build(self, problem):
        operator = self.type("operator")
        grid_up = self.fluent("grid_up")
        backup_on = self.fluent("backup_on", o=operator)
        self.action("start_backup", {"o": operator},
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
- **Every action must be told somewhere.** An action that appears in no
  scenario of any instance is dead: `check` lists it.
- **Keep it searchable.** The risks have 31–37 action schemas and at most
  about 60 ground actions per instance, with a budget of 5 or 6. `cameo` has
  about 600 with three countries, and takes minutes to check.

`check` compares the asp backend with the judge at a small budget, so run it
after every change. It says that the backends agree, not that a telling makes
sense: when one doesn't, state the rule it breaks as a property in
`tests/test_plausibility.py`. A polyscene from before
[polyscene#3](https://github.com/MFaisalZaki/polyscene/pull/3) (merged on 25
December 2026) misses scenarios without a warning on some shapes. Avoid them only
if you use such a version:

- a schema in `principals` that has no ground action in an instance, or whose
  name ends in `_<digits>`: the instance tells nothing at all;
- `Or` in an actor's precondition where only a false branch links to an
  earlier action, and `Or` inside `Or`;
- actions with more than four parameters;
- `assign` on a number an actor has a preference on, and an increase or decrease
  of one by a constant of the domain, as in `cameo`
  (`(decrease (economy ?t) (heavy-toll))`), rather than by a literal number.

## Instances

An instance is a JSON file of the topic's objects, opening facts and stakes.
Facts and fluents are written as PDDL atoms, and a number as an equality:
`"(= (breath marta) 3)"`. This one is cut down to show the shape:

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

**From the news, later.** The instances are hand-written, but for the December
2020 week of `cameo`: an earlier version of that topic read part of it from
GDELT, and took the rest from hand-written tables. A news source
(`sources/news.py`) will fill the same fields from GDELT or Google News
coverage:
- entities become typed objects;
- reported events become opening facts;
- `source` records the query and the articles each fact came from.

The domain never changes with the source. `news.py` states the contract;
both sources currently raise `NotImplementedError`.

## Do the backends agree?

```bash
python -m nrr_topics.check flooding            # every instance of a topic
python -m nrr_topics.check flooding dev        # one of them
```

For each instance, `check` compares the judge's brute force with both
backends at budget 3 (2 for `paper_walls_act1` and `cameo dev`, see `BRUTE` in
`check.py`; `--brute` sets another), has the judge pass the scenarios the asp
backend tells at the full budget, and lists the actions told nowhere. The
compiled backend is solved by
[pyBehaviourPlanningASP](https://github.com/MFaisalZaki/pyBehaviourPlanningASP),
which gives one scenario per outcome, so outcomes are compared there.

All instances pass. In no instance does the judge refuse a scenario the asp
backend tells, and no topic has a dead action. Per instance, in alphabetical
order:

| Topic | Instances | Scenarios at budget 3, judge and asp alike | Outcomes at budget 3, judge and compiled alike |
|---|---|---|---|
| `power_outage` | day_two, dev, last_region, tight_winter | 15, 4, 3, 17 | 6, 3, 1, 4 |
| `water_supply` | dev, going_home, long_outage, tap_water_outbreak | 6, 25, 19, 4 | 3, 5 *, 4, 4 |
| `flooding` | aftermath, dev, record_peak, rising_river | 22, 33, 22, 28 | 5, 4, 3, 4 |
| `pandemic` | dev, exit_strategy, first_wave, new_variant | 4, 14, 16, 13 | 1, 3, 2, 5 |
| `terrorism` | dev, night_of_attack, weeks_after | 2, 26, 41 | 2, 5 *, 11 |
| `state_threats` | cable_standoff, dev, proxy_campaign | 9, 7, 14 | 4, 4, 5 |
| `paper_walls` | arrest, dev, gate_night | 12, 21, 15 | 6, 5, 3 |
| `paper_walls_act1` (budget 2) | dev, leaflets, review_week, seized_parcel | 1, 7, 2, 10 | timed out |
| `cameo` (`dev` at budget 2) | allied_war, dev, occupied_border, restive_street, three_capitals, uneasy_truce, winter_gas | 69, 1, 51, 14, 31, 156, 438 | 4, 1, 1, 3, 3, 9, 11 (see below) |

\* The judge's: the compiled backend has not been run on `going_home`, nor on the
other instances since the changes that `tests/test_plausibility.py` covers.

`paper_walls_act1` is too wide for the compiled backend: it finds nothing
within the time limit, so only the asp backend is checked there.

`cameo` takes about 28 minutes on a 4-core machine, 10 of them on `dev`, whose
4,142 ground actions are brute-forced at budget 2. The outcomes above are the
judge's. Within the 40 seconds that `check` gives it, the compiled backend finds
few of them or none, but no wrong one; given up to ten minutes it finds all of
them on each of the six small instances. `dev` was not tried for longer.

At budget 4 the judge and asp agree on the two instances tried: 849 scenarios on
`occupied_border` and 617 on `three_capitals`. All of this needs polyscene with
#3.

`tests/test_topics.py` checks the same for every instance, and for all but `cameo`
that the asp backend agrees with the judge when a few facts and stakes are changed.

polyscene's `benchmarks/` runs these instances on Slurm.

## Setup

```bash
scripts/setup.sh        # venv with polyscene from ../main (or POLYSCENE=<path>), then these topics
venv/bin/python -m pytest
```

The tests are properties: [Hypothesis](https://hypothesis.readthedocs.io) draws
walks through the topics, states of `cameo` and changes to the instances, and
shrinks what breaks a rule to a short telling. Before it is committed, put back
the mistake that a new rule is about and see the rule fail: a walk may never get
there. If so, name the actions that lead there in `toward`, or give the telling
as an `@example`. `pytest -k "not cameo"` leaves out the slowest checks.

The compiled backend's checks need pyBehaviourPlanningASP, a private
repository: `scripts/setup.sh` installs it if it can, and without it they are
skipped.
