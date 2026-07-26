# macrofin — a macro-financial crisis

A small open economy in a credit boom; the funding market that can turn
on it; the peers and the program provider that can backstop it. The
engine judging it is the same engine, unchanged, that judges a
geopolitical crisis and a product launch.

```sh
# the offline board: no network, no cache, seconds
venv/bin/python examples/macrofin/main.py --horizon 8 --ledger
venv/bin/python examples/macrofin/main.py --horizon 8 --scenarios 5 \
    --spread terminal_funding_state resolution_mode backstop_source

# grounded in real data, as of a quarter
venv/bin/python examples/macrofin/main.py --bis ES IT US DE GB \
    --as-of 2012-Q2 --horizon 7 --budget 300 --ledger
```

To see what this topic cost to build — what the engine supplied, what
macro-finance had to write itself, and why its grounder runs on a
different clock from CAMEO's — read [`TUTORIAL.md`](TUTORIAL.md), which
walks one real run end to end.

**Two boards, one topic.** Without `--bis` the board is written by hand,
for the reason [`examples/toy/`](../toy/) is: the question it answers is
whether the *engine* can tell this kind of story, and that shows up on
six principals in seconds. With `--bis`,
[`grounder.py`](grounder.py) fetches the BIS bulk statistics and the
World Bank reserve series and classifies the panel as it stood in a given
quarter. Nothing downstream of `ground()` knows which one it got.

## Why this topic

Not mainly because it is a new domain. Because it is the domain where the
root README's two hardest open roadmap items become mechanically
runnable.

To ask *"was the realized future admissible under the same gates?"* you
must first have the realized future as typed beats. For geopolitics that
means hand-coding weeks of news. Here it is already machine-readable:

- **IMF iMaPP** (Alam et al.) is a monthly panel of typed, signed
  macroprudential policy actions — the 17 instrument categories,
  tightening and loosening, ~190 economies, from 1990. That is the
  `observable`/`rarity` contract handed over pre-built.
- **Laeven & Valencia**'s systemic banking crises database supplies the
  crisis dates *and* the response taxonomy — liquidity support, blanket
  guarantees, deposit freezes, recapitalizations, nationalizations,
  restructurings — with fiscal costs and output losses attached.
- **BIS** supplies the state: credit-to-GDP gaps, debt service ratios,
  property prices, and — in the consolidated banking statistics — the
  bilateral claims matrix that is exactly the `exposed` relation.

So *replay a real crisis as a candidate telling and ask the encodings
whether it is admissible* is a script, not a research programme. Same for
calibration: shuffle a country's actual iMaPP sequence and check the
family budgets separate the real from the shuffled.

Two smaller gains. The protagonist election stops being hegemon-shaped —
it runs on **stress**, which is a level, not on volume, so the biggest
economy on the board does not win by construction. And "a severe but
plausible scenario carrying no probability" is not a stance this topic
has to defend; it is the standing regulatory description of a stress
test.

## The contract, filled

| Question | member | answer |
|---|---|---|
| What CAN happen | `domain` | [`domain.pddl`](domain.pddl) — 41 actions from three taxonomies |
| What SHOULD happen | `encodings` | [`macrofin.lp`](macrofin.lp) — the driver menu, four charge families, the elections, nine axes |
| What IS the case | `ground()` | [`grounder.py`](grounder.py) — BIS + World Bank in, a finished board out; or the hand-written board in [`topic.py`](topic.py) |
| What was OBSERVED | `facts()` | [`topic.py`](topic.py) + [`tables.py`](tables.py) |
| *(optional)* what it SOUNDS like | `scenario_class` | [`narration.py`](narration.py) |

## The grounder

`MacrofinGrounder(countries, as_of='2018-Q2')` fetches and caches four
BIS bulk CSVs and two World Bank indicators, then classifies the panel
with pure comparisons on published levels:

| series | dataset | what it decides |
|---|---|---|
| credit-to-GDP gap | `WS_CREDIT_GAP` | the condition ladder (Basel III's 2pp buffer point) |
| debt service ratios | `WS_DSR` | strain, and the market's opening view |
| credit to government | `WS_TC` | the fiscal-space ladder (60 / 90 % of GDP) |
| consolidated banking statistics | `WS_CBS_PUB` | **the bilateral exposure matrix** |
| reserves, GDP | World Bank | the `buffer` number |

**`as_of` is a QUARTER, and that is the point.** BIS credit gaps lag by
roughly two quarters; the crisis catalogue is retrospective by
construction, because an episode is coded systemic only once it is known
to have been one. So this topic has no "now" — which is exactly what
backtesting needs: build the board from data through T, generate, then
ask whether what happened after T was admissible under the same gates.

The consolidated banking statistics deserve their own line, because they
are the one place this topic's data fits *better* than CAMEO's did:
`exposed(a, b)` is a published object here, where cameo had to aggregate
dyads out of an event stream. At 2018-Q2, Spanish banks' claims on Turkey
were **$74.3bn** — 43‰ of Spain's total foreign book — so
`exposed(spain, turkey)` lands on the board, and it is the channel the
lira crisis actually ran through.

Two sources cannot be fetched: IMF **iMaPP** and **Laeven–Valencia** are
spreadsheets attached to publications behind a server that returns 403 to
any programmatic client. They are read from [`data/`](data/) if vendored
— see [`data/README.md`](data/README.md) for the schema — and the
grounder states plainly what it lost when they are absent rather than
degrading quietly.

## Three ladders and one number

Each ladder is single-valued — every move onto a rung clears the rung it
came from, which the engine's `upshift`/`downshift` derivations assume.

| ladder | rungs | role |
|---|---|---|
| **confidence**, per (lender, country) | `funding-open → wary → shut-out → in-default` | the **dyadic** ladder: the engine's `stanceAt` |
| **condition**, per country | `calm ↔ boom → strained → in-crisis → resolved` | the domestic strand |
| **fiscal space**, per country | `ample → tight → exhausted` | what a rescue is paid out of |

And **one number**, `buffer` — reserves plus bank capital, the engine's
`capacity`. Defending a peg burns it; liquidity support and
recapitalization spend it; swap lines and programs refill it.

That discipline is deliberate and it is the CAMEO topic's lesson taken
seriously. The compiler cannot mix two fluents in one numeric
comparison, so a world wanting five numbers compared against each other
*cannot be written*. Rungs can be compared; numbers mostly cannot. Every
quantity that could have been a second number is a ladder instead.

## Where the actions come from

| tag | source | classes |
|---|---|---|
| `[iMaPP]` | the 17 instruments, collapsed to the four families that move differently here | `tighten-`/`loosen-borrower`, `tighten`/`release-capital`, `tighten-liquidity`, `tighten-fx` |
| `[CB]` | central-bank action types | `hike-rate`, `cut-rate`, `intervene-fx`, `devalue`, `provide-liquidity`, `open-swap-line` |
| `[LV]` | the Laeven–Valencia response taxonomy | `guarantee-deposits`, `freeze-deposits`, `recapitalize`, `nationalize`, `restructure-debt`, `default-on-debt`, the program trio |

The market's own register — `reprice`, `sudden-stop`, `run-on-banks`,
`attack-peg`, `cut-off`, and the conciliatory `resume-lending` /
`restore-access` — is not from a taxonomy. It exists because **market
moves have to be first-class beats, not consequences of state.** A run is
adversarial. If the market only ever appeared as a threshold being
crossed, the engine's contest spine would find no exchange to score and
the opposition role would go unpunched ([`roles.lp`](../../src/polyscene/encodings/roles.lp)
makes an antagonist that never clashes *infeasible*, not merely
unrewarded).

### The precondition that shapes every run

```lisp
(:action open-swap-line
  :parameters (?a - country ?c - country)
  :precondition (and (anchor ?a) (not (= ?a ?c)) (not (swap-line ?a ?c))
                     (or (partners ?a ?c) (exposed ?a ?c)))
  :effect (and (swap-line ?a ?c) (swap-line ?c ?a)
               (increase (buffer ?c) 3)))
```

A swap line is the cheapest way out of a funding squeeze, and it takes
the reserve currency **and** a standing relationship — a central bank
does not swap with a stranger. On the shipped board that leaves exactly
one candidate:

| | anchor? | tied to Borvia? | can open a swap line? |
|---|---|---|---|
| Alden | **yes** | holds claims on it | **yes** |
| Dunmar | no | partnered with it | no — it takes the reserve currency |
| Caldis | no | holds claims on it | no |

Nobody wrote that Alden is the rescuer. It falls out of one precondition
meeting one board — the same shape as the CAMEO topic's *China is the
only country that can broker between Washington and Tehran*. Dunmar,
which cannot swap, can still `extend-bilateral`, because that needs a
partnership rather than the reserve currency; so the two exits have
different gatekeepers and the spread finds both.

## The driver menu

The engine's `thaw_from_nowhere` charges any conciliatory beat with no
reason behind it. **What counts as a reason for confidence to come back
is irreducibly topical** — it is the substance of this topic — so the
whole menu lives in `macrofin.lp`: a program in force and its
conditionality met, a swap line standing, a peer's line drawn, the
buffers rebuilt, the policy rate raised and held, the macroprudential
stance tightened and not since reversed, a maturity paid through, the
overhang cleared, the banks recapitalized, the guarantee holding, the peg
gone, the peer's crisis resolved, the anchor easing, the story's own
thread, and the squeeze itself.

Each writes a `drivenBy` entry, which becomes the sentence's leading
clause. One scar is worth naming: the menu reads the country at *either*
end of the beat (`concerns/4`). Reading only the target end — the obvious
first cut — silently deletes half the menu, and every move the sovereign
itself makes comes back charged as unmotivated.

## Four charge families

| family | pool / cap | example |
|---|---|---|
| `coher` | p_coher / 6 | `unbacked_guarantee` (6) — guaranteeing the system against fiscal space already tight; `unforced_rescue` (8) — money handed to a country under no pressure; `crisis_ignored` (5) |
| `dynam` | p_dynam / 8 | `policy_whipsaw` (4) — reversing an iMaPP instrument family inside two beats; `guarantee_then_freeze` (6); `defend_then_devalue` (5); `dangling` (5) |
| `rational` | p_rational / 6 | `upstream_rescue` (7) — the minnow bankrolling the whale; `lend_into_default` (6); `defend_over_banks` (5) |
| `doctrine` | p_doctrine / 8 | the named theories, below |

The **doctrine family** is deliberately unhoisted, exactly as the CAMEO
topic's IR family is. These are named theories about money and banking
with no domain-independent analogue; pretending otherwise would be false
generality, so they stay topical, entire, with the citation in the
comment:

- **`trilemma`** (5) — Mundell 1963 / Fleming 1962: a peg, an open
  capital account and an independent rate move. Pick two.
- **`original_sin`** (4) — Eichengreen & Hausmann 1999: devaluation is
  relief only if the debt is in your own currency.
- **`diabolic_loop`** (5) — Brunnermeier et al. 2016: a sovereign
  recapitalizing banks while itself shut out relocates the risk rather
  than removing it.
- **`bagehot`** (4) — *Lombard Street*, 1873: lend freely, at a penalty
  rate, against good collateral — **to solvent institutions**.
- **`moral_hazard`** (4) — an unconditional backstop to a country that
  has not adjusted.
- **`time_inconsistency`** (5) — Kydland & Prescott 1977: the announced
  tightening abandoned as soon as it hurt.

One absence is a judgement rather than an oversight, and is commented as
such in the source: a devaluation alongside a banking crisis is **not**
charged. Twin crises are the *documented* pattern (Kaminsky & Reinhart
1999); charging the co-occurrence would price an empirical regularity as
a mistake.

## The elections

**Protagonist** — the most stressed economy, nominated within half of the
maximum stress score. On the shipped board only Borvia clears it (10,
against Caldis's 3). In a data-grounded run the score is the BIS credit
gap and debt service ratio with the vulnerability marks.

**Antagonist** — the funding market, when the protagonist actually
depends on it: its access already impaired, its buffer thin, or a credit
boom running. Also eligible: a peer holding claims on the protagonist
*without* a partnership, because a creditor is not a friend.

**Supporting cast** — whoever has skin in the game (a partnership, a swap
line, an exposure), plus the program provider. Every elected supporter
must earn it: one that never helps, or that moves seriously against the
protagonist, makes the telling infeasible.

## The nine feature axes

Five tonal — `tightening_beats`, `loosening_beats`,
`net_confidence_drift`, `opening_condition`, `terminal_condition` — and
four analyst-facing, each mapping onto a named question:

| axis | the question |
|---|---|
| `terminal_funding_state` | where market access *stands* at the close |
| `resolution_mode` | *how* it closed — restructuring, devaluation, controls, nationalization, recapitalization, program, or just the market's change of heart |
| `backstop_source` | who stood behind it, and how far outside the country the money came from: `none < domestic < swap < bilateral < program` |
| `contagion_reach` | how many peers the market repriced on somebody else's account |

`resolution_mode` carries a scar worth repeating. Ranking it by
**recency** — the obvious first cut — reported `market-reopened` for four
tellings out of five and hid the restructuring, the devaluation and the
controls that actually did the work. It ranks by what the resolution
**cost** instead: a country that restructures and then regains access
closed by restructuring, and the market's later change of heart is the
consequence. An axis that answers "the market came back" for every path
answers nothing.

## Checking for dead rules

`ScenarioEngine` runs `Topic.check()` on every compile and warns, so a
plain run already reports this. `-W` turns the warning into a gate:

```sh
venv/bin/python -W error::UserWarning examples/macrofin/main.py --horizon 1
```

The check runs *before* the task is compiled, so a dead rule fails in the
time it takes to ground the board — no solve, no horizon, no cost.

The dangerous failure mode here is not an error, it is **silence**. Every
interface read-back is `#defined`, which is what lets a topic run against
a subset of the engine's layers — and the price is that
`holds1("pegged", C, t-1)` against a *binary* fluent grounds cleanly,
fires never, and costs nothing.

That is not hypothetical: writing this topic, exactly two rules had it,
and one was the whole trilemma charge. A story could hold a peg, run an
open capital account and move the policy rate in one beat and pay nothing
for it. Nothing failed; the ledger was simply cheaper than it should have
been.

The check now lives on **`Topic.check()`** in the engine, because it is
generic: it reads the engine's own half of the seam (`holds1`, `holds2`,
`event1..4`, `numval`), which means the same thing in every topic, and
cross-references it against the compiled task by name **and by arity**.
`ScenarioEngine` runs it on every compile and warns, so a topic gets told
without having to ask. A topic extends the coverage to its *own*
vocabulary tables by declaring `fluent_predicates` / `class_predicates`;
this one and the cameo topic both do.

## What was free, and what had to be built

**Free** — the engine already had it, and `macrofin.lp` never mentions
it: the causal chain and its depth objective; the contest spine and the
opposition ticket; stakes, cast and breadth; the pacing family
(`ladder_jump`, `bad_faith`, `see_saw`, `drift_glut`) stated over
`stanceAt` without knowing what a rung means; repetition (`stutter`,
`retold`); self-interest (`kick_when_down`, `own_goal`); premise
parsimony and the whole abduction mechanism; the budget schema; the
entire spread loop.

**Built** — because it is irreducibly about money: the domain and its
three ladders; the driver menu; the four charge families; the elections;
the premise menu; nine feature axes; the voice.

`see_saw` and `bad_faith` transfer *better* here than they did to
geopolitics, incidentally: confidence that steps down and back up inside
one window is the signature of a story that does not hold together, and
the engine polices it for free.

## Where it leaks

- **Two sources are vendored, not fetched.** Without Laeven–Valencia no
  economy can *open* in crisis, so a grounded board always starts from a
  funding squeeze; without iMaPP the macroprudential stance marks are
  unset and `ACTION_RATE` stays hand-set.
- **The constants are first guesses** — the rarity table, the pool caps,
  the whipsaw's two-beat window, `thin_buffer`/`solid_buffer`, and the
  grounder's own thresholds. Two of the latter are sourced (Basel's 2pp,
  the 60/90 debt bands); the rest are marked FIRST GUESS in the source,
  and real data already caught one of them (`STRAIN_GAP` at −5 called the
  US and UK "strained" in 2018).
- **Reserve adequacy measures nothing for some countries**, so the
  `buffer` rule carries two editorial floors — a reserve-currency issuer
  cannot run out of its own currency, and a monetary-union member has the
  union's central bank behind it. The second is right after the ECB's
  2012 OMT and overstates the pre-2012 position, which is exactly the
  period a euro-periphery run would want to model.
- **The time base is mixed.** iMaPP is monthly, BIS quarterly,
  Laeven–Valencia annual; a run is a weekend. A beat is a month here, so
  the acute phase compresses into one beat. A real limit, not a
  narration choice.
- **The contact family is structurally quiet.** `funding-open` counts as
  a tie, so the market is never a stranger to a sovereign and `bolt` can
  never fire on a market move. That is a true statement about funding
  markets rather than a workaround — but it does mean one engine family
  contributes nothing here.
- **The market is one principal.** Real funding markets are not a single
  agent with a single view, and modelling them as one is what makes the
  contest spine work. The simplification is load-bearing.
- **No probability, by design.** Nothing here says which of five
  scenarios is likelier, and nothing here could.

---

**See also** — [the root `README.md`](../../README.md) for the engine and
its objective stack; [`examples/cameo/TUTORIAL.md`](../cameo/TUTORIAL.md)
for one run of the geopolitics topic walked end to end;
[`examples/toy/`](../toy/) for the same contract filled by a world with
no politics and no money in it at all.
