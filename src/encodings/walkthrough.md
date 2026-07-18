# One solve, rule batch by rule batch

This is a walkthrough of a single toy solve showing what **each
encoding file contributed** to the story that came out — what it
carved away, what it derived, what it priced, what it chose. Every
number below is real solver output; the last section has the script
to reproduce all of it.

> **A note on the breadth objective.** This walkthrough's staircase
> uses the *lexicographic* breadth fact, `maximizeLadderShifts` —
> breadth above everything, the wide week at any price — because it
> makes each batch's contribution starkest. The shipped standing
> question has since moved to `breadthBonus(50)` (breadth as an
> exchange rate at the surprise level; see readme.md), under which
> this same window resolves to a four-beat, one-shift week at 514.
> Both optima are pinned by `tests/test_standing.py`; every solve
> below still reproduces exactly with the facts shown in
> [Reproduce it](#reproduce-it).

The setup is the three-country toy world
([`../cameo-v7/problem.pddl`](../cameo-v7/problem.pddl): alden the
status-quo major power, borvia the revisionist in the middle, cedra
the small ally — all dyads neutral) under the v8 domain, with a
synthetic week of news:

```python
task.event_record = {('ALDEN', 'BORVIA', '19'): 40,   # war events
                     ('ALDEN', 'BORVIA', '13'): 10,   # threats
                     ('BORVIA', 'ALDEN', '19'): 30,
                     ('CEDRA', 'BORVIA', '10'): 20,   # demands
                     ('CEDRA', 'CEDRA', '06'): 15,    # domestic cooperation
                     ('ALDEN', 'CEDRA', '17'): 10}    # sanctions pressure
outcome = generate(CAMEOScenarioGenerator, task, horizon=5).outcome()
```

(`generate` is the four-line shim from [Reproduce it](#reproduce-it):
a generator over a pre-grounded task, no GDELT round trip.)

And this is what the full engine returns — the story the rest of
this document takes apart:

```
 1. Cedra turns to rebuilding at home.              recover(cedra)            34
 2. Cedra extends aid to Borvia.                    provide-aid(cedra,borvia) 160
 3. Borvia presses demands on Cedra.                demand(borvia,cedra)      130
 4. Borvia and Cedra open direct talks.             consult(borvia,cedra)     160
 5. Borvia presses demands on Alden.                demand(borvia,alden)      170
The week belongs to Borvia.                         (elected focal)
What changed: alden/borvia neutral→tense; borvia/cedra neutral→tense;
              cedra→borvia aid; borvia/cedra partners; borvia/cedra talks
surprise 654  →  probability 10^(-654/100) ≈ 2.9e-07
```

## The staircase

The clearest way to see what each rule batch buys is to solve the
same window with the batches added one at a time. Each rung below is
a real solve; each added batch makes the story *richer* and pays for
it in probability:

| Rules active | Optimal story | Surprise |
|---|---|---|
| engine floor (pacing + soundness + plausibility) | `recover(cedra)` — one beat | 34 |
| + focal election | `demand(borvia, cedra)` — one beat | 130 |
| + breadth objective | `demand(borvia, alden)`, `demand(borvia, cedra)` | 300 |
| + all four shapes (the standing question) | the five-beat story above | 654 |

Constraints carve the space of admissible stories; objectives choose
within what survives. The sections below follow that order.

## Rule batch zero: the world model's own gates

Before any encoding file speaks, the compiled PDDL preconditions
have already carved hardest. The board offers **41 ground actions**
per beat, but:

- the two *cheapest priced* events of the week are inadmissible —
  `attack(alden, borvia)` costs only 23 surprise (war on that pair
  is what the news reported) but `attack` requires an already
  **hostile** dyad, a **mobilized** attacker and an economy above
  the war floor; and `demand(cedra, borvia)` costs 28 but `demand`
  requires a **revisionist** initiator, and only borvia is one;
- so every story must *walk* the ladder: nobody attacks from
  neutral, nobody starts a dispute but borvia.

This is the division of labor to keep in mind throughout: **the
domain says what is possible, the record says what is likely, the
encodings say what is a story.**

## `defaults.lp` — the question being asked

Six facts, no rules:

```prolog
electFocal.  maximizeLadderShifts.
shape("escalation").  shape("crisis_diplomacy").
shape("multi_theater").  shape("plot").
```

This file is why the five-beat story differs from the one-beat
engine floor: it switches on the focal question, the breadth
objective and all four narrative shapes below. Delete a fact here
and you climb down the staircase.

## `pacing.lp` — the horizon is a window, not a quota

At most one event per beat; a beat with no event ends the story; a
stop is a commitment (no resuming after a pause); the empty story is
not a scenario.

**In this solve:** it defines the candidate space — stories of one
to five beats — and, because quiet beats are free (no `quietCost`
fact), it makes *shorter always cheaper*: 654 > 300 > 130 > 34 is no
accident, every extra beat multiplies another probability. That is
why the engine floor's optimum is a **single** beat, and why every
beat of the final story has to be *forced* by some constraint below
— nothing is there for color.

## `soundness.lp` — the story is one connected plot

Closed-world falsity at the opening (so "provided nothing…"
preconditions work), the `actionBase` name bridge (an embedded
`#script` that folds compiled variant names back to lifted ones —
also the dump's CLI entry point), and four families of constraints:
connectivity, forward motion, repetition limits, endings.

**In this solve:**

- *Connectivity* — every beat after the first must involve an actor
  already in the cast or read a fact an earlier beat wrote. The
  final story passes narrowly: cedra opens (beats 1–2), and beat 3
  brings borvia in *through cedra*. A candidate like
  `recover(cedra)` then `demand(borvia, alden)` is killed here —
  beat 2 shares no cast with beat 1 and reads nothing it wrote.
- *Endings* — the engine floor's one-beat story had to end on a
  **landmark**, and `recover` is one (a stabilizing move). Note the
  full story ends on `demand`, which is *not* a landmark: under a
  focal question the goal defines done instead, and any justified
  beat may close the story. The landmark gate stood down.
- *Forward motion and repetition* — inert but load-bearing: they are
  why "cheap beat, repeated five times" is never an available
  degenerate optimum.

## `plausibility.lp` — the record prices every beat

The raw observed counts (`observed/4` facts) are aggregated and
priced in the encoding itself — `eventCost/4`, surprise
`-100·log₁₀` of each event's smoothed share on its acting pair, via
the embedded `@surprise` helper — then join each `occurs` through
the name bridge, and a single `#minimize` sums them. The optimal
model's cost *is* the story's log-likelihood.

**In this solve**, the bill decomposes exactly:

| Beat | Price | Why |
|---|---|---|
| `recover(cedra)` | 34 | cedra's domestic cooperation was reported 15× |
| `provide-aid(cedra, borvia)` | 160 | never reported on that pair — near the unseen floor |
| `demand(borvia, cedra)` | 130 | the flat unseen price: borvia→cedra had no events at all |
| `consult(borvia, cedra)` | 160 | unseen; mutual, so both orientations pooled |
| `demand(borvia, alden)` | 170 | unseen on a pair with 30 observed events — rarer than unseen-on-quiet |
| **total** | **654** | = the solver's cost, `p ≈ 2.9e-07` |

The pricing never *forbids* — it *ranks*. Everything expensive in
this story is there because a constraint below demanded it and this
was the cheapest way to comply. (`surpriseMax(300)` would prune a
single wildly-against-the-record beat; nothing here reaches it.)

## `report.lp` — what the week changed, derived

Pure derivation, gated on `hasReport` (raised by the focal question
and by any shape): compare beat 0 to the horizon, net of reversals,
and `#show` the differences as `change/N` atoms — `"shift"` for
ladder moves, `"gained"`/`"lost"` for ties,
`"dom-gained"`/`"dom-lost"` for street states (shown in the task's
dash spelling via `@pddl`, `soundness.lp`).

**In this solve** it derived the five lines under "What changed" —
and, more importantly, those derived atoms are the *raw material*
of every batch below: the focal constraint, the breadth count, the
escalation check and the plot's goal marks all read the report
vocabulary. Requesting the report never changes which story is
optimal; asking questions *about* it does.

## `focal.lp` — the question, the election, the justification

Three mechanisms, all visible in the solve:

**Election.** With `electFocal`, one rule turns the protagonist into
a solver choice:

```prolog
1 { focalCountry(C) : has(C, type("country")) } 1 :- electFocal.
```

The story must leave the focal country's standing changed
(`:- query(t), hasFocal, not focalMoved.`), and since the objectives
minimize over the choice too, the solver elects the country whose
standing-change story is cheapest — here borvia, the revisionist
whose demands are the cheapest admissible ladder moves. This is the
staircase's second rung: the engine floor's `recover(cedra)` (34)
changes no one's standing, so the constraint kills it, and the
cheapest survivor is a single borvia demand (130).

**Breadth.** `maximizeLadderShifts` puts the *count of countries the
focal ladder ends shifted with* at priority 2, above all pricing.
Third rung: one demand shifts borvia's ladder with one country; two
demands shift it with both neighbors (300). In the final story the
same pressure holds: borvia ends shifted with alden *and* cedra —
the maximum a three-country world allows — and only then did
plausibility pick the telling.

**Justification.** `writer/4` tracks whose write of a fact still
stands; `supports/2` links a beat to the earlier beat whose standing
write (or numeric resource) it read; `justified/1` closes the chain
backwards from the goal marks; and every beat must be justified.
The chain for the final story:

```
recover(cedra)  ──economy (numeric read)──▶  provide-aid(cedra,borvia) ──▶ goal: aid, partners
demand(borvia,cedra)  ──────────────────────────────────────────────────▶ goal: b/c shift
consult(borvia,cedra) ──────────────────────────────────────────────────▶ goal: b/c talks
demand(borvia,alden)  ──────────────────────────────────────────────────▶ goal: a/b shift
```

Beat 1 is the one earning its place indirectly: `recover` writes
only a number, but `provide-aid`'s precondition *reads* cedra's
economy, so the rebuilding *funds the aid* — a causal link, not
decoration.

## `shapes.lp` — four carving knives, conjoined

Each shape is one derived marker plus one integrity constraint; all
four hold at once. What each one did here:

- **escalation** (`:- shape("escalation"), deescalated(_,_,_).` plus
  "somewhere it rose"): both demands step a dyad up, nothing steps
  down. It is why no `negotiate`/`deescalate` beat can appear —
  and why the consult of beat 4 is the *only* de-escalatory gesture
  available: opening talks is not a ladder move.
- **crisis_diplomacy** (some escalation answered on its own dyad):
  beat 3 escalates borvia–cedra, beat 4 opens talks *there*. One
  answered escalation suffices — beat 5's stays open, a legitimate
  cliffhanger.
- **multi_theater** (two beats whose scored pairs share no
  participant): beat 1 is scored on (cedra, cedra), beat 5 on
  (borvia, alden) — disjoint. This is the shape that *forces the
  second theater into existence*.
- **plot** (every beat justified toward the week's net changes —
  the focal machinery with the goal generalized): already satisfied
  by the chain above; its teeth show in the counterfactuals below.

**What the shapes killed.** Two cheaper candidates make the
conjunction concrete:

| Candidate | Cost | Killed by |
|---|---|---|
| `demand(b,c)`, `consult(b,c)`, `demand(b,a)` | 460 | **multi_theater** — every beat contains borvia; no two disjoint |
| `recover(c)`, `demand(b,c)`, `consult(b,c)`, `demand(b,a)` | 494 | **plot** — the lone `recover` writes only a number no one reads: unjustified |

The surviving cheapest completion adds `provide-aid` after the
recover (160): the aid *reads* the rebuilt economy (justifying beat
1) and is *itself* a net change (justifying beat 2) — 654, the
proven optimum. The shapes also interact with the window: at
horizon 2 the conjunction is **unsatisfiable** — crisis_diplomacy
needs both beats on one dyad, multi_theater needs them disjoint —
and clingo proves UNSAT rather than bending a shape.

## `grounding.lp` — inert here, and what it would do

The toy hands the solver a handwritten opening state
(`problem.pddl`: all dyads neutral, borvia's street discontent) and
no `task.dyad_record`, so this file contributed nothing — by design:
without `dyadStat/7` facts every rule in it is inert, and a
handwritten problem keeps its own board. On a GDELT-grounded task
the board itself would be derived here: a fact like
`dyadStat(constant("alden"), constant("borvia"), 50, -10000, 5, 20, 15)`
(50 events, mean tone −2.0, q4 share .40, 15 consults) opens the
dyad at **in-conflict with open channels**, `mobilized` follows by
rule, and the verdicts land as `initialState/2` atoms the driver
copies back onto the UP task — so validation and narration see the
same derived world.

## `outcome-pricing.lp` — inert here, and what it would do

No `ladderCount`/`tieCount` facts were attached, so this file contributed
nothing — by design: it is the parked forecast mode
(`task.transition_record`, API only). With
measured week-over-week transition rates attached
(`task.transition_record`), every
dyad's *net weekly outcome* would be priced at priority 1, between
breadth and the telling: persistence-heavy rates would steer the
solve toward whichever *forced* changes are most probable by base
rate, and the reported probability would become the weekly
outcome's.

## `utility.lp` — inert here, and what it would do

No utility-weight facts either (`include_utilities` is off by
default). Switched on (`ground(..., include_utilities=True)` —
`UtilityEstimator` learns the weights from the grounding window's
own revealed choices, shrunk toward its `PRIOR` profile), every beat
that leaves its own initiator worse off by the weighted state
features would add scaled surprise — borvia's demands, which raise
its own `tense_dyad` count, would each carry a rationality surcharge
unless its weights say it minds tension little — and the report
would gain a winners-and-losers ledger (`utilityShift/2`).

## Reproduce it

```python
import os, sys
sys.path.insert(0, 'src')
from unified_planning.io import PDDLReader
from cameo_scenario_generator import CAMEOScenarioGenerator
from gdelt_grounding import GdeltGrounder

RECORD = {('ALDEN', 'BORVIA', '19'): 40, ('ALDEN', 'BORVIA', '13'): 10,
          ('BORVIA', 'ALDEN', '19'): 30, ('CEDRA', 'BORVIA', '10'): 20,
          ('CEDRA', 'CEDRA', '06'): 15, ('ALDEN', 'CEDRA', '17'): 10}

class Bare(CAMEOScenarioGenerator):                    # the engine floor
    ENCODINGS = [e for e in CAMEOScenarioGenerator.ENCODINGS
                 if e != 'defaults.lp']
    FACTS = ''                    # standing facts restored one at a time
    def _facts(self):
        return super()._facts() + '\n' + self.FACTS

class Elect(Bare):
    FACTS = 'electFocal.'

class Breadth(Bare):
    FACTS = 'electFocal. maximizeLadderShifts.'

def toy():
    task = PDDLReader().parse_problem('src/cameo-v8/domain.pddl',
                                      'src/cameo-v7/problem.pddl')
    task.event_record = dict(RECORD)
    return task

def generate(cls, task, horizon=5):
    """A generator over the pre-grounded toy task — no GDELT round
    trip (to_code upcases the toy names, so an empty grounder serves
    as the record's key mapping)."""
    g = cls.__new__(cls)
    g.gdelt_grounder = GdeltGrounder([])
    g._compile(task, horizon)
    return g

print(generate(Bare, toy()).outcome(budget=60).surprise)     # 34
print(generate(Elect, toy()).outcome(budget=60).surprise)    # 130
print(generate(Breadth, toy()).outcome(budget=60).surprise)  # 300
print(generate(CAMEOScenarioGenerator, toy())
      .outcome(budget=90).narrate())                         # 654
```

Each rung is also a template for isolating any batch: the `Bare`
subclass plus one standing fact exercises any rule group on its own,
and any generator's `lp_program` attribute is the complete program —
banners marking each batch — for reading or for running straight in
clingo.
