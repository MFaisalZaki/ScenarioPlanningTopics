# outbreak — an epidemic and the response to it

A pathogen moving down travel corridors; the health authorities that
answer it with the OxCGRT and WHO PHSM instruments; the neighbours that
help or shut the door; and the coordinator that can declare a public
health emergency of international concern. The engine judging it is the
same engine, unchanged, that judges a funding squeeze and a geopolitical
crisis.

```sh
# the offline board: no network, no cache, seconds
venv/bin/python examples/outbreak/main.py --horizon 10 --ledger
venv/bin/python examples/outbreak/main.py --horizon 10 --scenarios 5 \
    --spread containment_mode terminal_transmission terminal_stringency

# grounded in real data, as of a date
venv/bin/python examples/outbreak/main.py --panel VN TH SG KR US \
    --as-of 2020-03-15 --horizon 9 --budget 150 --ledger
```

**Two boards, one topic.** Without `--panel` the board is written by
hand, for the reason [`examples/toy/`](../toy/) is: the question it
answers is whether the *engine* can tell this kind of story, and that
shows up on four countries in seconds. With `--panel`,
[`grounder.py`](grounder.py) fetches the OxCGRT policy panel, a JHU-style
case series and WHO's Disease Outbreak News, and classifies the panel as
it stood on a given date. Nothing downstream of `ground()` knows which
one it got.

## Why this topic

Because the action set already exists, twice over, and both versions are
public, dated and typed.

- **OxCGRT** — the Oxford COVID-19 Government Response Tracker — records
  policy *levels*, daily, per indicator, for ~185 jurisdictions across
  three years. School closures, workplace closures, gathering limits,
  stay-at-home orders, travel controls, testing policy, contact tracing,
  masks, vaccination. That is the `rarity` contract handed over
  pre-built: count the days an indicator changes level and you have the
  base rate, from the record, without a judgement call.
- **WHO's PHSM taxonomy** is the same instrument set organised by what
  the measures *do* — individual measures, distancing, movement
  restrictions, surveillance and response, drugs and biologics — which is
  how the response actions in [`domain.pddl`](domain.pddl) are grouped.
- **The International Health Regulations (2005)** supply the
  institutional half: notification under Article 6, the emergency
  determination under Article 12, temporary recommendations under
  Article 15, and the proportionality rule for additional measures under
  Article 43. A treaty with numbered articles is a taxonomy you do not
  have to invent, and the doctrine family below is mostly a reading of
  it.

And the state is machine-readable too: a JHU-style confirmed-case series
gives incidence and growth per country, which is what the epidemic ladder
is classified from.

Two smaller gains. The protagonist election runs on **burden** —
incidence, growth and what the health system has left — which is a level
rather than a volume, so the largest country on the panel does not win by
construction. And "a severe but plausible scenario carrying no
probability" is not a stance this topic has to defend: it is what a
public-health planning scenario has always been.

## The contract, filled

| Question | member | answer |
|---|---|---|
| What CAN happen | `domain` | [`domain.pddl`](domain.pddl) — 50 actions from three taxonomies |
| What SHOULD happen | `encodings` | [`outbreak.lp`](outbreak.lp) — the driver menu, four charge families, the elections, nine axes |
| What IS the case | `ground()` | [`grounder.py`](grounder.py) — OxCGRT + a case series + WHO DON in, a finished board out; or the hand-written board in [`topic.py`](topic.py) |
| What was OBSERVED | `facts()` | [`topic.py`](topic.py) + [`tables.py`](tables.py) |
| *(optional)* what it SOUNDS like | `scenario_class` | [`narration.py`](narration.py) |

## The world

**Three ladders**, each single-valued, and **one number**.

| ladder | over | rungs |
|---|---|---|
| epidemic | (pathogen, country) — the engine's `stanceAt` | `clear` → `imported` → `clusters` → `community`, after WHO's own transmission classification |
| border | (country, country) | `border-open` → `screening` → `restricted` → `sealed`, OxCGRT's C8 with its five levels collapsed to four |
| health system | country | `capacity-ample` → `capacity-strained` → `capacity-overwhelmed` |

`stockpile` is the number: countermeasures and responders on hand, and
the engine's `capacity`. The standing measures are *marks* rather than a
ladder, because they do not order each other — a country can close
schools without closing workplaces.

**The pathogen is a principal.** It has to be: the engine's opposition
role requires the antagonist to *move* on the protagonist, and an
epidemic curve cannot do that as a state variable. It gets a register of
moves — emerge, seed, establish, surge, overwhelm care, escape immunity
— and a conciliatory register that the driver menu gates.

That choice has one honest consequence, and the encoding states it rather
than burying it: **the pathogen has no interests.** It takes no motive in
the stake table, so the engine's `own_goal` charge can never fire on it,
and its moves are never priced as self-harm. What it has is a set of
conditions under which each move is plausible, which is all the contest
needs.

It also does not stand for election. On a board where it can reach the
protagonist, a telling in which it does nothing is not an outbreak
scenario, so it takes the role by right and the opposition ticket then
forces at least one serious move. Peers still stand — a country that
supplies the protagonist without a standing partnership qualifies, and so
does one that has already shut its border — but as an election on top.

## The driver menu, and the one claim it makes

The engine's `thaw_from_nowhere` charges any conciliatory beat with no
reason behind it. **What counts as a reason for an epidemic curve to
bend** is the substance of this topic and the largest single thing the
engine could not supply, so the whole menu lives in
[`outbreak.lp`](outbreak.lp).

The menu makes one claim worth pulling out, because it is what stops the
generator from telling a story about competence: **support is not
suppression.** A deployed WHO mission, a consignment that landed, an
emergency on the record — these are how a response is *resourced*. They
are not, on their own, a reason for sustained community transmission to
fall, because something still has to be done with them. Find-test-trace-
isolate is scoped the same way and for a published reason: contact
tracing controls an outbreak at low case counts and loses the race at
high ones (Hellewell et al. 2020), so it turns the clusters-to-sporadic
tail and does not, by itself, turn a wave.

What *can* turn a wave: measures in force, distancing in force,
vaccination, and susceptible depletion after five unbroken beats of
community transmission — the one driver on the menu that belongs to the
disease rather than to the response, and the one whose absence would have
made every plausible telling a story about government performance.

## The families

Four topical families on top of the engine's own. The doctrine family is
the one with no domain-independent analogue, so it stays topical entire,
with the citation beside each charge:

| charge | what it prices | source |
|---|---|---|
| `article_43` | a border sealed against a country with no local transmission | IHR (2005) Art. 43 — measures must not be more restrictive than reasonably available alternatives |
| `barn_door` | a border measure taken once the thing is already established at home | Mateus et al. 2014; Errett, Sauer & Rutkow 2020 |
| `ihr_silence` | community transmission at the close and WHO never told | IHR (2005) Art. 6 — notification within 24 hours |
| `flying_blind` | the surveillance stood down while the pathogen is still there | you cannot control what you cannot see |
| `hoarding` | supplies withheld from a country in an epidemic while your own has none | WHO's equitable-allocation framework, and the export controls of 2021 |
| `prevention_paradox` | the heaviest measures lifted the beat after transmission fell, before it was contained | Rose 1981 |

One **deliberate non-charge**, noted because its absence is a judgement
rather than an oversight: a border measure taken during the containment
phase, before local transmission, is not priced. Restrictions imposed
early *do* delay importation (Chinazzi et al. 2020), so charging border
measures as such would price a documented effect as a mistake. That is
exactly why `barn_door` is conditioned on local transmission — the
distinction is the whole content of the finding.

## The grounder

`OutbreakGrounder(countries, as_of='2020-03-15')` fetches and caches
three sources plus the World Bank denominators, then classifies the panel
with pure comparisons on published levels:

| source | what it decides |
|---|---|
| JHU CSSE confirmed cases | the epidemic ladder, the capacity ladder, the burden score |
| OxCGRT national panel | the standing measures, the border ladder, **and the novelty family's base rates** |
| WHO Disease Outbreak News | which pathogen, and where the reservoir is |
| World Bank | population, hospital beds, health expenditure per capita |

**`as_of` is a DATE, and that is the point.** The policy panel runs
2020-01-01 to 2022-12-31 and both it and the case series are revised in
place, so this topic has no "now" — which is exactly what backtesting
needs: build the board from data through T, generate, then ask whether
what happened after T was admissible under the same gates.

Three things the sources will not do, stated here because a grounded
board is only as good as its known gaps:

- **WHO's transmission classification is a judgement, not a set of
  cut-offs.** Every threshold that stands in for it in
  `OutbreakGrounder` is therefore a first guess by construction, and each
  is named and grouped so that calibrating them is a matter of editing
  one block.
- **OxCGRT's C8 is one national level, not a matrix.** The domain models
  a bilateral border posture; the tracker records a single number per
  country per day. So a country's level is applied to every corridor it
  has, which overstates how uniform border policy is — the 2020 record is
  full of countries that closed one border and not another.
- **The DON archive is near-empty through the first half of 2020**, when
  WHO moved COVID-19 reporting to situation reports. A board dated then
  will usually find no bulletin naming a panel country, leave the
  pathogen unnamed, and put the reservoir in the panel's worst affected.
  It says so when it does.

Two further sources cannot be fetched at all — ProMED/HealthMap, and a
bilateral travel matrix. See [`data/README.md`](data/README.md) for what
they unlock and the CSV schemas to vendor them in.

## The axes

Nine of this topic's own, on top of the engine's seven. Five tonal
(`closure_beats`, `easing_beats`, `net_transmission_drift`,
`opening_transmission`, `terminal_transmission`) and four analyst-facing:

- **`containment_mode`** — how it closed, ranked by what the containment
  *cost*: elimination > lockdown > vaccination > border closure >
  find-and-trace > WHO mission > natural waning. Ranked by cost and not
  by recency, for the reason macrofin's `resolution_mode` is: a
  recency-ranked axis reports "the curve turned" for nearly every telling
  and hides the lockdown that actually did the work.
- **`support_source`** — none < domestic < bilateral < mission <
  allocation. Not a ranking of generosity but of how far outside the
  country the help came from.
- **`spread_reach`** — how many countries it arrived in during the window.
- **`terminal_stringency`** — OxCGRT's Stringency Index in miniature: a
  banded count of the measures the protagonist is still living under at
  the close. Two scenarios that end with the same case count and
  different stringency are two different futures, which is why this is
  the axis an analyst reads first.

A five-scenario spread on the offline board separates the ways an
outbreak can close — who put it out, with whose help, and what the
country is still living under afterwards:

```
┌──────────┬─────────────────────────┬───────────────────────┬─────────────────────┬─────────────────────────────┐
│ Scenario │ containment_mode        │ terminal_transmission │ terminal_stringency │ support_source              │
├──────────┼─────────────────────────┼───────────────────────┼─────────────────────┼─────────────────────────────┤
│ 1        │ find-and-trace(serrana) │ clear                 │ none                │ mission(who, serrana)       │
│ 2        │ find-and-trace(serrana) │ clear                 │ none                │ bilateral(ostara, serrana)  │
│ 3        │ elimination(serrana)    │ clear                 │ none                │ bilateral(kavenne, serrana) │
│ 4        │ find-and-trace(serrana) │ clear                 │ none                │ bilateral(kavenne, serrana) │
│ 5        │ lockdown(serrana)       │ imported              │ light               │ mission(who, serrana)       │
└──────────┴─────────────────────────┴───────────────────────┴─────────────────────┴─────────────────────────────┘
```

Scenario 5 is the one an analyst reads twice: it is the only telling that
ends with the pathogen still in the country and measures still standing,
and it got there by locking down rather than by tracing.

## The probe

```sh
venv/bin/python examples/outbreak/probe.py --horizon 10
```

[`probe.py`](probe.py) asks one question of every charge this topic
declares: **can it fire at all?** It forces a model containing the charge
and reports whether one exists.

This catches a kind of silence `Topic.check()` cannot. The engine's check
cross-references citations against the compiled task, so it finds a
fluent named wrongly or read at the wrong arity. It cannot find a charge
whose weight exceeds its pool's cap — such a charge is not *priced*, it
is *prohibited*, and a prohibition that calls itself a price is
indistinguishable from a rule that never fires. Nothing in a run reports
it: the solver is right to find stories that avoid the charge, and a
ledger has nothing to say about a family that never appears.

It earned its keep immediately. At the caps this topic first inherited
from macrofin, **five of the six coherence charges and one of the
rationality charges could never fire** — because each pool also carries
an engine family that almost every story pays into (`episodic` at 4 in
the coherence pool, `see_saw` at 4 in the dynamics pool), leaving less
headroom than the topical charge weights assumed. The caps in
[`outbreak.lp`](outbreak.lp) are now derived from that arithmetic rather
than inherited, and the derivation is written down beside them.

At the derived caps, 23 of 25 charges are reachable. The other two are
decisions rather than oversights: `unforced_relief` is deliberately
near-prohibitive, and `measure_without_cause` is undecided rather than
refuted — it needs a country whose whole neighbourhood has been cleared
first, and the search for one does not finish.

What the probe does *not* check is that a charge fires on the *right*
stories. It checks reachability, which is the property that disappears
silently.

## Two things this topic learned the hard way

Both are recorded in the code beside the rule that fixes them, because
they are the kind of thing that comes back.

**`stanceAt` is filled in both directions.** The engine canonicalizes an
unordered pair with `S < T` (realism.lp's `bad_faith` and `see_saw`), so
a ladder supplied in one direction only fires those two families
precisely when the supplied direction happens to sort the right way. The
pathogen's name is *data* — `disease_x` on the offline board, `ebola` or
`mpox` on a grounded one — so a one-directional fill would make two
implausibility families come and go with the alphabet. `interface.lp`
calls `stanceAt` "the PAIR's position on the ladder", and a pair position
is symmetric; filling it symmetrically is both the faithful reading and
the robust one.

**`t` in `#program base` is a constant, not the step variable.** Three
rules in the first cut of `outbreak.lp` were written `reachedAt(P,D,t)`
inside `base`. They grounded cleanly, fired never, and cost nothing — so
the pathogen was never eligible for the antagonist role and every story
the generator told was about export controls. `Topic.check()` cannot
catch this: every fluent name in those rules is real and read at the
right arity. It is the exact failure mode the root README describes, met
in a form the check does not cover, and the only symptom was a topic
quietly telling the wrong kind of story.
