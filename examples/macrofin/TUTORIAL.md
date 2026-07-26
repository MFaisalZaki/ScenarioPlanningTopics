# Tutorial — the macro-financial topic

### How a funding squeeze becomes a story, and what a second world cost

This walks one real run end to end: **five European economies as they
stood in the second quarter of 2012**, seven beats, five scenarios. Every
number, table and sentence below comes from that run's artifacts —
[`sandbox/2012-Q2-h7.md`](sandbox/2012-Q2-h7.md) (the stories),
`sandbox/2012-Q2-h7.ledger.json` (the account) and
`sandbox/2012-Q2-h7.lp` (the program). Nothing here is illustrative, and
nothing on the board was typed in by hand.

```sh
venv/bin/python examples/macrofin/main.py \
    --bis ES IT US DE GB --as-of 2012-Q2 \
    --horizon 7 --scenarios 5 --budget 300 --ledger \
    --spread terminal_funding_state resolution_mode backstop_source
```

The quarter is chosen, not arbitrary: 2012-Q2 is the euro sovereign
crisis at its worst, the quarter before Draghi said *whatever it takes*
and the one in which Spain requested European assistance for its banks.
The board below is what the BIS and World Bank series say about that
moment; the stories are what the engine finds admissible in it.

The [CAMEO tutorial](../cameo/TUTORIAL.md) answers *what does a topic
cost to build*. This one answers a narrower and sharper question:
**having built one full-size topic, does the second one come cheaper —
and does the engine bend?** The engine did not change. Not a line.

---

## 0. The thing itself

The board, the five stories told about it, and the table saying how
they differ. Everything after this section answers *where did that come
from*. (The exposure table is trimmed to the rows that bear on the
story; the artifact carries all 26.)

```text
The board today:
  Each economy:
  ┌────────────────┬────────────────────┬──────────────┬────────┬──────────────┬───────────────────────────────────────────────────┐
  │ Economy        │ Market access      │ Condition    │ Buffer │ Fiscal space │ Standing                                          │
  ├────────────────┼────────────────────┼──────────────┼────────┼──────────────┼───────────────────────────────────────────────────┤
  │ Germany        │ funded freely      │ steady       │ 5      │ tight        │ open capital account                              │
  │ Italy          │ funded freely      │ credit boom  │ 5      │ exhausted    │ open capital account                              │
  │ Spain          │ wary — spreads out │ under strain │ 5      │ tight        │ open capital account                              │
  │ United Kingdom │ funded freely      │ steady       │ 2      │ exhausted    │ open capital account                              │
  │ United States  │ funded freely      │ steady       │ 9      │ exhausted    │ issues the reserve currency; open capital account │
  └────────────────┴────────────────────┴──────────────┴────────┴──────────────┴───────────────────────────────────────────────────┘
  Between them:
  ┌────────────────┬─────────────────┬────────────────┐
  │                │ Relation        │                │
  ├────────────────┼─────────────────┼────────────────┤
  │ Germany        │ holds claims on │ Italy          │
  │ Germany        │ holds claims on │ Spain          │
  │ Germany        │ partnered with  │ Spain          │
  │ Italy          │ holds claims on │ Germany        │
  │ Italy          │ holds claims on │ Spain          │
  │ Italy          │ holds claims on │ United Kingdom │
  │ Italy          │ holds claims on │ United States  │
  │ Italy          │ partnered with  │ Spain          │
  │ Spain          │ holds claims on │ Germany        │
  │ Spain          │ holds claims on │ Italy          │
  │ Spain          │ holds claims on │ United Kingdom │
  │ Spain          │ holds claims on │ United States  │
  │ Spain          │ partnered with  │ United Kingdom │
  │ Spain          │ partnered with  │ United States  │
  └────────────────┴─────────────────┴────────────────┘

────── scenario 1 of 5 ──────
The story:
   1. Spain goes to the Fund.
   2. Spain having asked, and the terms agreed, the Fund agrees a program with Spain, conditions attached.
   3. With the Fund's programme in force, Spain pays the maturity through, out of reserves it can barely spare.
   4. Spain's central bank lends to its banks against collateral.
   5. With the squeeze on, Spain pays the maturity through, out of reserves it can barely spare.
   6. Spain loses market access outright: a sudden stop.
   7. On the thread the story has already opened, Spain pays the maturity through, out of reserves it can barely spare.
The year's story is Spain's. Against it: the market. Beside it: the Fund.

────── scenario 2 of 5 ──────
The story:
   1. The market reprices United States's debt: funding costs step up.
   2. Spain loses market access outright: a sudden stop.
   3. United States extends Spain a bilateral credit line.
   4. Spain's central bank lends to its banks against collateral.
   5. Spain's central bank lends to its banks against collateral.
   6. Spain's central bank lends to its banks against collateral.
   7. With United States's line already drawn, Spain pays the maturity through, out of reserves it can barely spare.
The year's story is Spain's. Against it: the market. Beside it: United States.

────── scenario 3 of 5 ──────
The story:
   1. The market reprices United States's debt: funding costs step up.
   2. United States extends Spain a bilateral credit line.
   3. With United States's line already drawn, Spain pays the maturity through, out of reserves it can barely spare.
   4. Spain loses market access outright: a sudden stop.
   5. Spain's central bank lends to its banks against collateral.
   6. Spain having paid through the squeeze, Spain gets back to market, on sufferance.
   7. On the thread the story has already opened, the market lends to Spain freely again.
The year's story is Spain's. Against it: the market. Beside it: United States.

────── scenario 4 of 5 ──────
The story:
   1. Depositors run on Spain's banks, and the strain becomes a crisis.
   2. The market marks Italy down on Spain's account — the exposure is on its banks' books.
   3. Italy raises the policy rate and holds it there.
   4. Its own banks on the hook in Spain, Italy extends Spain a bilateral credit line.
   5. Spain's central bank lends to its banks against collateral.
   6. With Italy's line already drawn, Spain pays the maturity through, out of reserves it can barely spare.
The year's story is Spain's. Against it: the market. Beside it: Italy.

────── scenario 5 of 5 ──────
The story:
   1. Depositors run on Spain's banks, and the strain becomes a crisis.
   2. The market marks Germany down on Spain's account — the exposure is on its banks' books.
   3. Germany raises the countercyclical capital buffer.
   4. Its own banks on the hook in Spain, Germany extends Spain a bilateral credit line.
   5. With Germany's line already drawn, Spain pays the maturity through, out of reserves it can barely spare.
   6. Spain's central bank lends to its banks against collateral.
The year's story is Spain's. Against it: the market. Beside it: Germany.

How they differ:
  ┌──────────┬────────────────────────────────┬────────────────────────┬─────────────────────────────────┐
  │ Scenario │ terminal_funding_state         │ resolution_mode        │ backstop_source                 │
  ├──────────┼────────────────────────────────┼────────────────────────┼─────────────────────────────────┤
  │ 1        │ shut-out(spain, creditors)     │ program(imf, spain)    │ program(imf, spain)             │
  │ 2        │ shut-out(spain, creditors)     │ none                   │ bilateral(united-states, spain) │
  │ 3        │ funding-open(spain, creditors) │ market-reopened(spain) │ bilateral(united-states, spain) │
  │ 4        │ wary(spain, creditors)         │ none                   │ bilateral(italy, spain)         │
  │ 5        │ wary(spain, creditors)         │ none                   │ bilateral(germany, spain)       │
  └──────────┴────────────────────────────────┴────────────────────────┴─────────────────────────────────┘
```

Take scenarios 4 and 5, which differ in one name. Every line is a claim
about the world:

- that **Spain is the economy this story is about** — a debt service
  ratio of 21.3% of income and a stress score of 22, against the United
  Kingdom's 15 and Italy's 11, say so;
- that **Spain opens already repriced** — `wary`, not `funded freely`,
  because that same DSR clears the threshold at which the market is
  taken to have moved;
- that **Italy and Germany are the ones who get marked down when Spain
  runs** — Italian banks held $21.8bn of Spanish claims and German banks
  $122.5bn, 26‰ and 45‰ of their foreign books;
- that **they are also the ones who lend to Spain, and for a reason** —
  *"Its own banks on the hook in Spain"* is the same exposure read the
  other way, which is why the United States, with no claims on Spain,
  helps in scenarios 2 and 3 and pays the conciliation gate 5 for it;
- that **the whole thing is worth telling at all** — the objective stack
  says so, having compared it against everything else the board admits.

---

## 1. What we wanted

The brief: **turn a panel of financial conditions into a realistic story
of the window — not a forecast.** And one demand the CAMEO topic did not
have to meet: *be backtestable*.

| We wanted | Which means |
|---|---|
| Policy-shaped beats | One reportable action per beat, of a kind a real policy database has a row for — iMaPP for macroprudential, Laeven–Valencia for crisis response |
| A world, not an accounting identity | A crisis is not a threshold being crossed. Somebody decides to stop lending |
| Causal connection | Beat 6 happens **because** of beat 4. A plot, not a time series |
| Grounded in the record | The board is what the series say, and how ordinary a move is comes from how often the archive records its kind |
| No probability, ever | *Admissible* against the record and the rules. Which, here, has a name already: this is what a stress test's "severely adverse scenario" is |
| **Replayable** | It must be possible to feed a *realized* crisis back in and ask whether the rules would have admitted it |

And the same constraint that shaped everything in cameo: **the engine
must not know any of this.** The mechanical test is that nothing in
[`src/polyscene/`](../../src/polyscene/) may name a fluent, an action
class or a constant. It still holds — `git diff` on the engine across
this whole topic is empty except for the sanity check in §12, which
names nothing.

---

## 2. The contract we had to fill

The same four members, answered in five files:

| Question | member | macrofin's answer |
|---|---|---|
| What CAN happen | `domain` | [`domain.pddl`](domain.pddl) — 41 actions from three taxonomies |
| What SHOULD happen | `encodings` | [`macrofin.lp`](macrofin.lp) — ~800 lines |
| What IS the case | `ground()` | [`topic.py`](topic.py) — the board |
| What was OBSERVED | `facts()` | [`topic.py`](topic.py) + [`tables.py`](tables.py) |
| *(optional)* what it SOUNDS like | `scenario_class` | [`narration.py`](narration.py) |

**The second topic came cheaper, and by a knowable amount.** CAMEO's
`geopolitics.lp` is ~965 lines against macrofin's ~770 — but the saving
is not 20%, because the *shape* was known. Everything in §11's "free"
column had already been proven generic once; the work here was filling
it, not discovering whether it could be filled. What genuinely cost the
same was the domain and the driver menu, which are irreducibly about the
world.

---

## 3. What CAN happen — the PDDL domain

41 actions, each tagged with the taxonomy it abstracts. Three ladders,
each single-valued (every move onto a rung clears the rung it came from
— the engine's `upshift`/`downshift` derivations assume it):

| ladder | rungs |
|---|---|
| **confidence**, per (lender, country) — the **dyadic** ladder, the engine's `stanceAt` | `funding-open → wary → shut-out → in-default` |
| **condition**, per country | `calm ↔ boom → strained → in-crisis → resolved` |
| **fiscal space**, per country | `ample → tight → exhausted` |

And **one number**, `buffer` — reserves plus bank capital, the engine's
`capacity`.

### The single most important decision in the topic

**One number, not five.** Macro-finance wants a credit gap, a reserve
level, a capital ratio, a debt-service ratio and a spread — and it wants
to compare them *to each other*. The upstream compiler cannot mix two
fluents on one side of a numeric comparison, so `(>= (buffer ?c)
(recap-floor))` compiles only because `(recap-floor)` is inlined to a
literal before parsing. A world that genuinely needs `(> (credit-gap ?c)
(threshold ?c))` **cannot be written at all.**

So every quantity that could have been a second number is a ladder
instead. That is not a workaround, it is the discipline the CAMEO topic
arrived at (one `economy` fluent, everything else on rungs) taken as a
design rule from the start. Rungs can be compared; numbers mostly cannot.

### The market has to be an actor

The market's own register — `reprice`, `sudden-stop`, `run-on-banks`,
`attack-peg`, `cut-off`, `resume-lending`, `restore-access` — comes from
no taxonomy. It exists because
[`roles.lp`](../../src/polyscene/encodings/roles.lp) contains this:

```prolog
hasClash(A) :- roleClash(A,TT), not dismissedClash(A,TT).
:- query(t), antagonist(A), not hasClash(A).
```

An antagonist that never moves seriously on the protagonist makes the
telling **infeasible** — not merely unrewarded. So if the market appeared
only as a threshold being crossed, this topic would have no opposition
and no story. A run is adversarial; modelling it as one is what makes the
engine applicable at all.

### The precondition that generated this whole run

```lisp
(:action open-swap-line
  :parameters (?a - country ?c - country)
  :precondition (and (anchor ?a) (not (= ?a ?c)) (not (swap-line ?a ?c))
                     (or (partners ?a ?c) (exposed ?a ?c)))
  :effect (and (swap-line ?a ?c) (swap-line ?c ?a)
               (increase (buffer ?c) 3)))
```

A swap line is the cheapest exit from a funding squeeze, and it takes the
reserve currency **and** a standing relationship — a central bank does not
swap with a stranger. Read it against the board:

| Candidate | anchor? | tied to Spain? | Qualifies? |
|---|---|---|---|
| United States | **yes** | partnered with it | **yes** |
| Germany | no | holds claims on it, partnered | no — it takes the reserve currency |
| Italy | no | holds claims on it, partnered | no |
| United Kingdom | no | partnered with it | no |

**The United States is the only principal on this board that can open a
swap line to Spain**, and it qualifies only because the claims matrix
puts a partnership between them. Nobody wrote that; it falls out of one
precondition meeting one quarter of BIS data, exactly as *only China can
broker between Washington and Tehran* fell out of the CAMEO domain.

The mechanism generalizes rather than repeating: Germany and Italy, which
cannot swap, *can* `extend-bilateral`, because that needs a partnership
rather than the reserve currency. Different exits, different gatekeepers.

And run the same precondition on the 2018 Turkey panel and it says the
opposite: no anchor is exposed to Turkey or partnered with it, **so no
swap line exists at all** and the cheapest way out is simply unavailable.
The Fed did not open one to Turkey. The rule did not change; the board
did — which is the whole argument for grounding one rather than writing
it.

---

## 4. What IS the case — the grounder, and why its clock is different

Here the two topics genuinely part company, and it is worth being precise
about why, because "just do what CAMEO did" does not work.

There are two boards. The one quoted in §0 is **written by hand**
([`topic.py`](topic.py)), the way [`examples/toy/`](../toy/) is and for
the same reason: it runs with no network in seconds, so the engine's
behaviour is what you are looking at. The other is
[`grounder.py`](grounder.py), and it is real:

```sh
venv/bin/python examples/macrofin/main.py --bis TR ES US DE GB --as-of 2018-Q2
```

```text
  ┌────────────────┬───────────────┬──────────────┬────────┬──────────────┐
  │ Economy        │ Market access │ Condition    │ Buffer │ Fiscal space │
  ├────────────────┼───────────────┼──────────────┼────────┼──────────────┤
  │ Germany        │ funded freely │ steady       │ 5      │ tight        │
  │ Spain          │ funded freely │ under strain │ 5      │ exhausted    │
  │ Turkey         │ funded freely │ credit boom  │ 4      │ ample        │
  │ United Kingdom │ funded freely │ steady       │ 2      │ exhausted    │
  │ United States  │ funded freely │ steady       │ 9      │ exhausted    │
  └────────────────┴───────────────┴──────────────┴────────┴──────────────┘
   Spain  holds claims on  Turkey        ← BIS consolidated banking statistics
```

*(That is `sandbox/2018-Q2-h9.md`'s board with the wide `Standing`
column dropped for width — a second episode, on the same rules, quoted
here to show what changes when only the quarter does.)*

Every cell is computed: Turkey's credit-to-GDP gap of **+4.48pp** at
2018-Q2 clears the Basel III buffer threshold, so it opens in a credit
boom and its stress score of 20 elects it; Spain's gap of **−52.8pp**
reads as a system still working off a bust; and *Spanish banks' claims on
Turkey were $74.3bn*, which is what puts `exposed(spain, turkey)` on the
board. That number is not an illustration — it is the exposure the 2018
lira crisis actually ran through.

Note also what the board does **not** say. No anchor is exposed to Turkey
or partnered with it, so `open-swap-line` has no eligible actor and the
cheapest exit is simply unavailable. The Fed did not open a swap line to
Turkey in 2018. Nobody encoded that; it falls out of the claims matrix.

But the reason a grounder could not simply copy CAMEO's is structural,
not a matter of effort.

### Why GDELT was easy and this is not

GDELT is a **feed**: bulk CSV over plain HTTP, no key, one stable URL per
day, refreshed every fifteen minutes. And crucially it is already an
*event stream* — every row is an actor-action-actor tuple, which is the
shape a beat has. `GdeltGrounder` aggregates and classifies; it does not
have to invent the event concept.

The macro-financial sources differ in four ways, and each one changes the
design:

**1. Only one of them is an event stream.** BIS credit-to-GDP gaps, IMF
reserves, debt-service ratios are *levels* — they describe a state, not a
move. **IMF iMaPP is the exception and it is why this topic is
tractable**: it is a genuine panel of typed, signed policy actions
(tighten/loosen, per instrument, per month). That is the `rarity`
contract handed over pre-built. Laeven–Valencia is a third thing again: a
*catalogue* of episodes with their responses.

**2. Two of the four have no API at all.** BIS publishes bulk CSV at
stable URLs — `WS_CREDIT_GAP`, `WS_DSR`, `WS_TC` and the 26MB
`WS_CBS_PUB` all download and cache without a key, and the World Bank
republishes the IMF's reserve series openly. But the IMF's own site
returns **HTTP 403 to any programmatic client**, and iMaPP and
Laeven–Valencia live there as spreadsheets attached to publications,
revised in vintages (L–V: 2008 → 2012 → 2018 → 2020). So the grounder is
*bulk download plus two vendored snapshots*, and the vendored ones carry
a recorded vintage, because "the Laeven–Valencia database" is not one
object. [`data/README.md`](data/README.md) is that contract.

The grounder runs without them and says what it lost, rather than
degrading quietly:

```
[macrofin] no data/laeven-valencia.csv: no economy can open in crisis or
           resolved, and the confidence ladder loses its
           sovereign-distress rung
```

**3. The latency is not weeks, it is quarters.** BIS credit gaps arrive
with roughly a two-quarter lag. And Laeven–Valencia's crisis dating ends
years before the present **by construction**: a crisis is coded as
systemic retrospectively, once it is known to have been one. There is no
live feed of *is this a systemic banking crisis*, and there cannot be.
So "this week's macro-financial crisis" is not a thing the data can
express.

**4. The judgements the series cannot make are worse here.** CAMEO needed
`RIVAL_FLOORS`, `WAR_AGGRESSORS` and `MOTIVES` as curated tables. This
topic needs more: whether a country is *actually* pegged (the IMF's
AREAER distinguishes de jure from de facto and publishes annually, in
prose), what share of its debt is FX-denominated, which partnerships are
real, who counts as an anchor. Those are editorial and will stay
editorial.

### Which is why the clock is different, and better

Put those together and the grounder's natural signature is not
`as_of=last week`. It is:

```python
MacrofinGrounder(countries, as_of='2008Q2')   # vintage-correct
```

**Grounding as of a past quarter is not a fallback, it is the point.**
Backtesting — the roadmap's hardest open item — needs exactly as-of
grounding: build the board from data through T only, then ask whether the
realized T+1..T+h is admissible under the same family gates. A live feed
would not help with that; a vintage-correct one is what the experiment
requires. "Live" is then just `as_of=latest`, and it inherits the
two-quarter lag that the underlying series have anyway.

So: not *cannot*, but *differently, and on a different clock*. What is
wired, and from where:

| board field | source | status |
|---|---|---|
| condition ladder | BIS credit-to-GDP gap; L–V crisis dates | **live** (+ vendored) |
| fiscal-space ladder | BIS credit to general government | **live** |
| `buffer` | World Bank reserves / GDP | **live** |
| confidence ladder | BIS debt service ratios; L–V | **live** (+ vendored) |
| `exposed`, `partners` | **BIS consolidated banking statistics** — already a bilateral matrix, the same shape GDELT dyads had to be aggregated *into* | **live** |
| `stressWeight` | BIS credit gap + DSR | **live** |
| `motive` | derived from the board: you play against your own default, and against the crisis of anyone you lent to | **live** |
| macroprudential stance | iMaPP | vendored |
| `ACTION_RATE` | iMaPP counts; L–V response frequencies | vendored |
| `pegged`, `fx-debt`, `anchor` | IMF AREAER, in prose | **curated** |

The last row is the honest one. CAMEO needed `RIVAL_FLOORS` and
`WAR_AGGRESSORS` for what the event stream could not see; this topic
needs the same kind of table for what no series states in
machine-readable form — whether a peg is de facto real, whose debt is in
someone else's currency, who issues a reserve currency.

Two of the grounder's rules are editorial in the same way, and both are
about the same thing: **reserve adequacy measures nothing for some
countries.** A reserve-currency issuer cannot run out of its own currency
(the raw rule gave the United States a buffer of 2 in 2018 — the weakest
board on the panel, which is absurd), and a monetary-union member holds
few reserves because the union's central bank is its backstop. Both get
a floor. The second one is flagged in the source as *right after the
ECB's 2012 OMT and wrong before it* — which is precisely the period when
having no central bank of one's own was the binding constraint.

---

## 5. What was OBSERVED — `facts()`

Four families of facts, all raw counts and levels. Every piece of
weighting is the encoding's business, which keeps the Python↔ASP boundary
thin.

| fact | what it carries | in this run |
|---|---|---|
| `actionRate/2` | per-class rarity from the record | 41 facts |
| `stressWeight/2` | the election's input | 4 facts |
| `driftRate/2` | the record's net confidence churn | 1 fact |
| `motive/3` | who plays for what, at what worth | 9 facts |

### Rarity is where "ordinary" comes from

The rarity table is the one place where the two archives most directly
shape the prose, and the contrast in it is the whole content of the
novelty family:

```
tighten-borrower  1      recapitalize        5
tighten-capital   1      run-on-banks        6
hike-rate         1      nationalize         6
reprice           1      restructure-debt    6
honour-debt       2      cut-off             7
sudden-stop       4      freeze-deposits     7
```

**Routine macroprudential adjustment is the ordinary weather of financial
policy; a deposit freeze is a once-a-decade event.** That is not a
judgement anyone typed in as drama — it is the ratio between iMaPP, which
records many thousands of instrument actions since 1990, and
Laeven–Valencia, which records ~150 systemic banking crises in half a
century.

The consequence is visible in the run. Scenario 5's beat 2 — *"Spain
restructures pre-emptively"* — is charged **6**, the most expensive beat
in that telling, while Italy's borrower-limit tightening in scenario 2
costs **1**. And the budget is what stops every telling from being a
catastrophe: four of the five saturate `p_freq` exactly.

---

## 6. What SHOULD happen — `macrofin.lp`

The engine's families are shape-shaped: *a serious move between
strangers*, *a top-rung move with no prelude*, *conciliation with no
driver*, *the same beat retold*. What they cannot supply is **content**.

### The driver menu — the topic's largest single job

The engine's `thaw_from_nowhere` charges any conciliatory beat with no
`driven(S,T,t)` behind it. **What counts as a reason for confidence to
come back is irreducibly topical**, so the whole menu lives here: a
program in force and its conditionality met, a swap line standing, a
peer's line drawn, buffers rebuilt, the policy rate raised and held, the
macroprudential stance tightened and not since reversed, a maturity paid
through, the overhang cleared, the banks recapitalized, the guarantee
holding, the peg gone, a peer's crisis resolved, the anchor easing, the
story's own thread, and the squeeze itself.

**One scar, and it is the expensive kind.** The menu reads the country at
*either* end of the beat:

```prolog
concerns(S,T,t,T) :- concilBeat(S,T,t), country(T).
concerns(S,T,t,S) :- concilBeat(S,T,t), country(S).
```

The obvious first cut read only the target end — which is right when the
market conciliates a sovereign, and silently deletes the entire menu when
a *sovereign* conciliates the market. Every move the sovereign made
toward its creditors came back charged `thaw_from_nowhere`, and the prose
read "Spain pays the maturity through" with no clause in front of it,
because there was no reason the rules could see. It is not a missing
driver; it is a missing *half*.

The grounded run turned up the same bug's twin. A programme granted to a
country that had asked for one, with conditionality standing on the
record, matched nothing on the menu either — so three of the five
tellings were paying 5 for the one relief class that is motivated by
construction. `asked_on_terms` is the fix, and the general lesson is that
a gate is only as good as the menu behind it: an unmatched conciliatory
beat is indistinguishable from an unmotivated one.

### Four charge families the engine cannot own

| family | pool / cap | example charge |
|---|---|---|
| `coher` | p_coher / 6 | `unbacked_guarantee` (6) — guaranteeing against fiscal space already tight; `unforced_rescue` (8) — money handed to a country under no pressure; `crisis_ignored` (5) |
| `dynam` | p_dynam / 8 | `policy_whipsaw` (4), `guarantee_then_freeze` (6), `defend_then_devalue` (5), `dangling` (5) |
| `rational` | p_rational / 6 | `upstream_rescue` (7) — the minnow bankrolling the whale; `lend_into_default` (6) |
| `doctrine` | p_doctrine / 8 | `trilemma` (5), `original_sin` (4), `diabolic_loop` (5), `bagehot` (4), `moral_hazard` (4), `time_inconsistency` (5) |

The `doctrine` family is deliberately unhoisted, exactly as CAMEO's IR
family is. Mundell–Fleming's trilemma, Bagehot's rule and
Eichengreen–Hausmann's original sin are *named theories about money*;
there is no domain-independent analogue, and pretending otherwise would
be false generality. So they stay topical, entire, with the citation in
the comment.

**One absence is a judgement, not an oversight**, and is commented as
such in the source: a devaluation alongside a banking crisis is **not**
charged. Twin crises are the *documented* pattern (Kaminsky & Reinhart
1999); charging the co-occurrence would price an empirical regularity as
a mistake.

---

## 7. Who the story is about

Nobody named the protagonist. `macrofin.lp` holds elections.

**Protagonist** — the most stressed economy, nominated within
three-quarters of the maximum:

```
spain            22  ← nominated   (DSR 21.3, credit gap −4.5, space tight)
united-kingdom   15
united-states    13
italy            11
germany           6
```

This is the one place the topic can do better than CAMEO, and the
improvement is structural rather than incidental. The CAMEO tutorial
admits its elections are hegemon-shaped: on any panel containing the
United States, the half-max *news volume* gate leaves exactly one
nominee, because what elects a protagonist there is largely how much a
country reports on itself. **Stress is a level, not a volume.** On this
panel the United States is the largest economy, holds the reserve
currency and carries the strongest buffer on the board — and it comes
third, behind Spain and the United Kingdom, because none of that is what
the election reads.

The threshold, though, had to change — and the real data is what changed
it. Stress is a level on a *compressed* scale, so half-max is far more
permissive here than it is on news volume: on the grounded 2018-Q2 panel
Turkey scored 20 and the United States 13, which meant four economies out
of five were nominated, and the solver duly told a story in which **the
United States lost market access and Spain bailed it out.** Three
quarters says "clearly the most stressed one", which is what the election
is for. The instructive part is that the absurd telling was not itself a
bug — `upstream_rescue` correctly stayed silent, because by that beat two
repricings had drained the American buffer to 5 while Spain's had risen
to 7, so Spain really was the richer party. The rules were right about a
board the election should never have produced.

**Antagonist** — the funding market, when the protagonist actually
depends on it: access already impaired, buffer thin, or a credit boom
running. Also eligible, though not elected here: a peer holding claims on
the protagonist *without* a partnership — a creditor is not a friend.

**Supporting cast** — whoever has skin in the game. And every elected
supporter must earn it: one that never helps makes the telling
infeasible. Scenarios 1, 3 and 4 elected the Fund — precisely the three
in which a programme is agreed. Scenarios 2 and 5 elected nobody, and
their `@3` tier is correspondingly thinner (−8 and −10 against −11 and
−12). Germany and Italy were eligible throughout, on real claims, and
were never cast. That is the division of labour working: **the board
decides who is eligible, the story tiers decide who is cast.**

---

## 8. One sentence, end to end

Scenario 4, beat 2 — the contagion beat, chosen because it is the one
whose precondition is *pure published data*. Five subsystems and a bank
statistic, one line of prose.

```
⓪ the record   BIS consolidated banking statistics, 2012-Q2: Italian
               banks' total claims on Spain are $21,756mn — 26‰ of
               Italy's foreign book, over the grounder's 20‰ share test
               and its $10bn floor. So `exposed(italy, spain)` is on
               the board. Nobody typed it.

① PDDL         reprice_peer(creditors, italy, spain) needs
               (funding-open creditors italy), (in-crisis spain) and
               (exposed italy spain). The board supplied the first,
               beat 1's run on the banks the second, the claims matrix
               the third.

② engine       reification.lp turns occurs/2 into
               event3("reprice_peer", creditors, italy, spain, 2);
               chain.lp sees the beat read the `in-crisis` mark beat 1
               wrote and emits supports(1,2) → grounded, so no episodic
               charge.

③ topic        ladderLevel("reprice_peer",1) makes it a coercive beat,
               so the conciliation gate does not apply. Two beats later
               the SAME exposure fires the other way: `own_book(italy,
               spain)` drives Italy's credit line, because its banks
               are on the hook for the country it just marked down.

④ engine       realism.lp charges novelty: rarity("reprice_peer") = 3.
               budget.lp sums it into p_freq — 19 of 20 in this telling.

⑤ narration    TEMPLATES["reprice_peer"] → "{0} marks {1} down on {2}'s
               account — the exposure is on its banks' books". No
               drivenBy clause: coercive beats do not carry one.
```

Result:

> *2. The market marks Italy down on Spain's account — the exposure is on
> its banks' books.*
>
> *4. Its own banks on the hook in Spain, Italy extends Spain a bilateral
> credit line.*

Read the chain backwards and the claim the sentence makes is a claim
about a number in a BIS spreadsheet. That is the difference between the
grounded board and the hand-written one, and it is the only difference:
everything from ① down is identical either way.

The clause ordering is inherited scar tissue. CAMEO learned the hard way
that a broker who opens a channel and is never mentioned again reads as a
hole in the story, and promoted `brokered-channel` to the top of its
docket. This topic put `backstopped` and `program_complied` at the top of
`REASON_ORDER` from the first line, for exactly that reason — the second
topic gets the lesson for free.

---

## 9. What the budget actually bought

Scenario 1's account, by pool:

| pool | spent | cap | |
|---|---:|---:|---|
| p_coher | 4 | 6 | `episodic(6)` — the sudden stop leans on the board, not on the story |
| p_dynam | **8** | **8** | **full** — two `retold("honour_debt", spain, creditors)` |
| p_rational | 0 | 6 | |
| p_freq | **20** | **20** | **full** — the programme trio and three maturities paid |
| p_motive | 0 | 6 | every conciliatory beat found a driver |
| p_doctrine | 0 | 8 | no trilemma, no violated Bagehot rule |

**Two pools saturated exactly.** `p_freq` scales with the horizon
(`b_freq + 2t` = 6 + 14 = 20), and this story spends all of it; `p_dynam`
is full on repetition alone. One more rare beat, or one more repeat, and
the telling is not admissible at all — which is why every one of the five
pays 19 or 20 in `p_freq` and none pays more.

The most interesting charges across the run are the ones a reader would
otherwise argue with:

- `bagehot(spain)` in scenarios 4 and 5. Lender-of-last-resort support to
  a system in crisis that has not been recapitalized is not liquidity
  support — it is an unacknowledged recapitalization. *Lombard Street*,
  1873, charging a 2012 board.
- `moral_hazard(italy, spain)` beside it, at beat 4: a peer's credit line
  to a country in crisis that has not adjusted. Together they saturate
  `p_doctrine` at 8, so those two tellings can afford no further
  departure from doctrine at all.
- `dangling(creditors, united_states)` in scenarios 2 and 3. The market
  reprices the United States in beat 1 and nobody ever answers — a
  coercive move that goes nowhere, charged 5, and the honest signal that
  those two tellings open on a beat that is not really part of the story.
- `thaw_from_nowhere("extend_bilateral", united_states, spain)` in the
  same two. The United States lends to Spain and the driver menu finds no
  reason, because the claims matrix says it has no book at risk there.
  Germany and Italy, which do, are driven (`own_book`) and pay nothing.
  **The same data both transmits the contagion and motivates the
  rescue**, and the gate can tell the difference.

And the cost vector:

```
[-16, -11, -649, -6, 0, 32]
  @4   @3    @2   @1 @0  @-1
depth spine stakes+cast breadth premises implausibility
```

`@0 = 0` in **all five** tellings: no premise was posited. The abduction
layer offered four (hidden losses, a private assurance, supervisory
forbearance, quiet deposit flight) and parsimony rejected every one,
because a premise-free story matched the tiers above. Forcing the issue
(`:- not posit(_).`) shows the machinery is live and routed —
`assumption(supervisory_forbearance(…))` duly appears as a `drivenBy`
clause. Loaded, and silent. Which is what you want from an assumption
license.

---

## 10. Five stories, not one

| # | terminal access | resolution | backstop | cast | `@4` depth |
|---|---|---|---|---|---|
| 1 | `shut-out` | **programme** | programme (Fund) | the Fund | −16 |
| 2 | `shut-out` | none | bilateral (US) | US | −15 |
| 3 | `funding-open` | market reopened | bilateral (US) | US | −14 |
| 4 | `wary` | none | bilateral (Italy) | Italy | −14 |
| 5 | `wary` | none | bilateral (Germany) | Germany | −14 |

Five genuinely different futures for one quarter: a Fund programme that
ends with Spain shut out anyway; an American credit line that does not
stop the sudden stop; the same line in a telling where the market does
come back; and two in which **the run happens first and the rescue comes
from whoever is exposed** — Italy in one, Germany in the other, each
arriving through the contagion beat that marked them down.

The depth column decays monotonically — **diversity is bought with
optimality, one round at a time**, and each round gets its own budget.
That is the finding from the diversity work, reproduced unchanged in a
second world and on real data.

Two things the spread did *not* produce are worth as much as what it did.
**No swap line**, though the United States is eligible (§3) and the axis
explicitly asks for backstop variety — eligibility is not prediction.
And **no restructuring or default**: on a board where the protagonist
opens merely `wary` with a buffer of 5, the objective stack never needs
them. Both appear readily on the 2018 Turkey board. The rules did not
change; the quarter did.

### The read-out that lied, and the fix

`resolution_mode` was first written to report the **last** resolution
beat. On the equivalent run it returned `market-reopened` for **four
tellings out of five**, hiding the restructuring, the controls and the
devaluation that actually did the work — because in most tellings the
market's return is simply the last thing that happens.

It now ranks by what the resolution **cost**:

```
restructuring 7 · nationalization 6 · devaluation 5 · recapitalization 4
· capital-controls 3 · program 2 · market-reopened 1
```

A country that restructures and then regains access closed by
restructuring; the market's later change of heart is the *consequence*.
Worth stating plainly because it is a general trap for this whole
approach: **an axis that returns the same value for every path is not a
neutral read-out, it is a broken instrument** — and it is broken in the
most dangerous direction, because a spread table full of distinct
scenarios that all read alike looks like a *negative result about
diversity* rather than a bug.

---

## 11. What was free, and what we had to build

**Free — the engine already had it, and `macrofin.lp` never mentions it:**

| | |
|---|---|
| the causal chain | `supports`, depth, and `episodic` for a beat that starts a fresh thread — visible as `episodic(5)` in scenario 3 |
| pacing | `ladder_jump`, `bad_faith`, `see_saw`, `drift_glut`, all stated over `stanceAt` with no idea what a rung means |
| repetition | `stutter`, `retold` — which priced four of the five tellings for repricing the same pair twice |
| self-interest | `kick_when_down`, `own_goal` |
| the objective stack | depth, spine, stakes and cast, breadth, parsimony, ordinariness |
| the abduction mechanism | at-most-one posit, necessity via `@0`, the coverage floor |
| the budget schema | per-pool sums, caps, the `@-1` tiebreak |
| the whole spread loop | fingerprints, banning, `ScenarioSet`, the difference table |

`see_saw` and `bad_faith` transfer *better* here than to geopolitics:
confidence stepping down and back up inside one window is the signature
of a story that does not hold together, and the engine polices it for
nothing.

**Built — because it is irreducibly about money:** the domain and its
three ladders; the driver menu; the four charge families; the elections;
the premise menu; nine feature axes; the voice.

**Negotiated — where the design had to bend:**

| friction | resolution |
|---|---|
| A financial crisis is not obviously actor-on-actor | The market is promoted to a first-class `agent` with its own coercive register. Without it there is no antagonist and `roles.lp` makes the telling infeasible |
| `intervene-fx` / `devalue` name the anchor, not a target | `dyadExempt`, the same seam CAMEO needed for `mediate` |
| `funding-open` is a relation, so nobody is a stranger | The engine's `contact` family (`bolt`) is structurally quiet in this topic. A true statement about funding markets, and an honest cost: one engine family contributes nothing |
| Five numbers wanted, one number allowed | Everything else became a ladder (§3) |
| Monthly iMaPP, quarterly BIS, annual Laeven–Valencia, a weekend run | A beat is a month; the acute phase compresses into one beat |

---

## 12. The check that should have existed all along

Building this topic surfaced a failure mode the architecture has always
had and nothing had ever caught.

`holds1("pegged", C, t-1)` against a **binary** fluent grounds cleanly,
fires never, and costs nothing. Two rules had it. One was the entire
Mundell–Fleming trilemma charge — so a story could hold a peg, run an
open capital account and move the policy rate in a single beat and **pay
nothing for it.** Nothing failed. No error, no UNSAT, a perfectly good
story; just one quietly cheaper than the rules said it should be, and the
only symptom a doctrine family that never appeared in any ledger.

The cause is the seam's own best property. Every read-back in
[`interface.lp`](../../src/polyscene/encodings/interface.lp) is declared
`#defined` — which is what lets a topic run against any *subset* of the
engine's layers, so dropping `abduction.lp` makes premise rules go quiet
instead of failing to ground. A typo goes quiet in exactly the same way.
Nothing downstream can tell the difference: clingo is right to accept the
rule, and the solver is right to find a model.

So `Topic.check()` now cross-references every engine read-back
(`holds1`/`holds2`, `event1..4`, `numval`) against the compiled task —
by name **and by arity** — and `ScenarioEngine` runs it on every compile
and warns:

```
macrofin.lp:568: holds1("pegged", …) — the domain declares it with
arity 2. The rule grounds but can never fire.
```

It is generic by construction: those four read-backs are the engine's
half of the contract, so they mean the same thing in every topic, and the
check names no fluent, action or constant of any world. A topic can
additionally declare its *own* vocabulary tables
(`fluent_predicates`, `class_predicates`) to extend the coverage —
both shipped topics now do.

There is no separate lint script, and deliberately so: a check you have
to remember to run is a check that goes stale. This one is on the path
every run already takes, and it fires before the task is compiled, so
promoting it to a gate costs nothing but a `ground()`:

```sh
venv/bin/python -W error::UserWarning examples/macrofin/main.py --horizon 1
```

All three topics pass, toy and macrofin and cameo. That the CAMEO topic
passes is worth something on its own: it is the first evidence that the
seam's silence has not been hiding anything there either.

---

## 13. Where it leaks

- **Two sources are vendored, and this run had neither.** Without
  Laeven–Valencia no economy can *open* in crisis, so every grounded
  board above starts from a funding squeeze rather than a live banking
  crisis, and the `[LV]` response classes are reachable only by the story
  putting the country there first. Without iMaPP the macroprudential
  stance marks are unset and `ACTION_RATE` is still hand-set.
- **The constants are first guesses** — the rarity table, the pool caps,
  the whipsaw window, `thin_buffer`/`solid_buffer`, and now the
  grounder's own thresholds. Two of the grounder's are sourced (Basel's
  2pp buffer point, the 60/90 debt bands) and the rest are marked FIRST
  GUESS in the source. One of them was already caught by real data:
  `STRAIN_GAP` at −5 called the United States and the United Kingdom
  "strained" in 2018, because a mildly negative credit gap is the
  ordinary post-2008 condition of most advanced economies.
- **Contagion is rare, and the rarity is the budget's doing.** Exactly
  one telling of the five uses it (`contagion_reach` reads 0,1,0,0,0).
  The channel works and the exposure behind it is real, but
  `reprice_peer` costs 3 in a novelty pool four of the five tellings
  already saturate. Whether that is the right price is unknown until the
  rarity table comes from iMaPP rather than by hand.
- **The crisis branch is thin in practice.** `run-on-banks` and the
  Laeven–Valencia response classes are reachable and correctly priced —
  a story that ends in crisis with no response pays `crisis_ignored` — but
  the objective stack prefers the funding-squeeze arc, and the
  guarantee/freeze/nationalize paths appear only when a spread forces
  them. Without Laeven–Valencia no board can *open* in crisis either, so
  the whole `[LV]` register is under-exercised on grounded runs.
- **The swap line is eligible and never used.** §10: the axis asked for
  backstop variety, the United States qualified, and the programme won
  every time. That is not wrong, but it means the scarcest and most
  distinctive mechanism in the domain is evidenced only by *eligibility*
  on this board, not by use.
- **The market is one principal.** Real funding markets are not one agent
  with one view. That simplification is what makes the contest spine
  work, so it is load-bearing rather than incidental.
- **The contact family is dead here** (§11), by an honest structural
  argument rather than by oversight.
- **The run only reproduces if every round proves optimality.** The solve
  is anytime: a round the budget cuts short keeps whatever incumbent the
  clock caught, and that depends on wall-clock timing, so two identical
  invocations can return different tellings. At horizon 9 with a 50-second
  budget they did. This tutorial quotes horizon 7 with `--budget 300`,
  where every round proves and two runs are byte-identical — which is
  worth knowing before quoting any generated artifact anywhere.
- **No probability, by design.** Nothing here says which of the five is
  likelier, and nothing here could.

---

## 14. Try it, then change it

```sh
./setup.sh

# this tutorial's run, grounded (first call downloads ~27MB of BIS bulk
# CSV and caches it; every later call is network-free)
venv/bin/python examples/macrofin/main.py --bis ES IT US DE GB --as-of 2012-Q2 \
    --horizon 7 --scenarios 5 --budget 300 --ledger \
    --spread terminal_funding_state resolution_mode backstop_source

# the offline board — no network, seconds
venv/bin/python examples/macrofin/main.py --horizon 8 --ledger

# the dead-rule check as a gate rather than a warning
venv/bin/python -W error::UserWarning examples/macrofin/main.py --horizon 1
```

Change `--as-of` and the board changes under the same rules; that is the
cheapest experiment here and the one the roadmap wants. `--as-of 2018-Q2`
with `--bis TR ES US DE GB` gives the Turkish lira crisis and a board on
which no swap line exists at all.

Three artifacts land in `sandbox/`: the stories (`.md`), the account
(`.ledger.json`) and the complete logic program (`.lp`), directly
runnable under `clingo`. When a story reads wrong, the ledger says what
it cost and the dump says why it was legal. (Grounded artifacts are named
`<quarter>-h<horizon>` and offline ones `macrofin-h<horizon>`, so
re-running the command above overwrites the very files this tutorial
quotes — change the horizon, or copy them aside.)

Adding an action is a four-step change, and only the first touches logic:

1. `domain.pddl` — the action, its taxonomy tag, preconditions, effects;
2. `macrofin.lp` — its rung (`ladderLevel`) or its register
   (`reliefClass` / `signalClass` / `mpFamily`), if it has one;
3. `tables.ACTION_RATE` — how ordinary it is in the record;
4. `narration.TEMPLATES` — its sentence.

Then re-run under `-W error::UserWarning` to confirm nothing went
silently dead, and regenerate to see how the `implausibility/4` ledger
prices it.

Nothing in [`src/polyscene/`](../../src/polyscene/) changes. That is the
whole claim of the architecture, and a second full-size topic — built
against it without bending it once — is what tests the claim rather than
restating it.

---

**See also** — [`README.md`](README.md) for this topic's reference
documentation; [`examples/cameo/TUTORIAL.md`](../cameo/TUTORIAL.md) for
the same walk through the geopolitics topic;
[the root `README.md`](../../README.md) for the engine and its objective
stack.
