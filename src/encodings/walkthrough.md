# One solve, rule batch by rule batch

This is a walkthrough of a single toy solve showing what **each
encoding file contributed** to the story that came out — what it
carved away, what it derived, what it gated, what it chose. Every
story below is real solver output; the last section has the script
to reproduce all of it.

> **A note on what is NOT here.** The engine deliberately computes
> no probability: the record's surprise weights exist only to be
> compared against the `surpriseMax` floor (a beat over it is out),
> nothing is summed or minimized over them, and no story carries a
> likelihood. Which admissible story comes back is decided by
> structure — the focal question, the breadth objective, the four
> shapes. The weights shown below are *admissibility checks*, not
> prices paid.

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
this document takes apart, each beat with its surprise weight
against the record (the floor is 300; the weight's only job is to
sit under it):

```
 1. Borvia presses demands on Alden.                demand(borvia,alden)   170
 2. Borvia issues open threats against Alden.       threaten(borvia,alden) 170
 3. Protests break out across Borvia.               protest(borvia)        130
 4. Cedra steps in to mediate between Alden
    and Borvia, reopening channels.                 mediate(cedra,a,b)     148
 5. Facing unrest at home, Borvia's leadership
    manufactures a dispute with Cedra.              divert(borvia,cedra)   130
The week belongs to Borvia.                         (elected focal)
What changed: alden/borvia neutral→hostile; borvia/cedra neutral→tense;
              alden/borvia channels opened
```

## The staircase

The clearest way to see what each rule batch buys is to solve the
same window with the batches added one at a time. Each rung below is
a real solve; each added batch changes *which* story is admissible
or preferred — not what it costs, because nothing costs anything:

| Rules active | Story returned |
|---|---|
| engine floor (pacing + soundness + realism) | `forge-ties(borvia, cedra)` — one admissible beat, any would do |
| + focal election | `forge-ties(alden, borvia)` — borvia elected; its standing changed by a tie |
| + breadth objective | `demand(borvia, cedra)`, `demand(borvia, alden)` — two ladder shifts, the maximum |
| + all four shapes (the standing question) | the five-beat story above |

Constraints carve the space of admissible stories; the one objective
(breadth) chooses within what survives; with no objective active the
first admissible story simply stands. The sections below follow that
order.

## Rule batch zero: the world model's own gates

Before any encoding file speaks, the compiled PDDL preconditions
have already carved hardest. The board offers **41 ground actions**
per beat, but:

- the *lowest-weighted* event of the week is inadmissible —
  `attack(alden, borvia)` weighs only 23 (war on that pair is what
  the news reported) but `attack` requires an already **hostile**
  dyad, a **mobilized** attacker and an economy above the war floor;
  and `demand(cedra, borvia)` weighs 28 but `demand` requires a
  **revisionist** initiator, and only borvia is one;
- so every story must *walk* the ladder: nobody attacks from
  neutral, nobody starts a dispute but borvia.

This is the division of labor to keep in mind throughout: **the
domain says what is possible, the record says what is realistic,
the encodings say what is a story.**

## `defaults.lp` — the question being asked

Six facts and the floor rules:

```prolog
electFocal.  maximizeLadderShifts.
shape("escalation").  shape("crisis_diplomacy").
shape("multi_theater").  shape("plot").
surpriseMax(300) :- not hasPriors.   surpriseMax(500) :- hasPriors.
```

This file is why the five-beat story differs from the one-beat
engine floor: it switches on the focal question, the breadth
objective, all four narrative shapes and the realism floor. Delete
a fact here and you climb down the staircase.

## `pacing.lp` — the horizon is a window, not a quota

At most one event per beat; a beat with no event ends the story; a
stop is a commitment (no resuming after a pause); the empty story is
not a scenario.

**In this solve:** it defines the candidate space — stories of one
to five beats. With nothing minimized, a short story is not
"cheaper" than a long one: the engine floor returns a one-beat week
because the first admissible story the solver finds is enough, and
the full question returns a five-beat week because breadth and the
shapes *need* five beats — every beat is there because some
constraint demands it, never for color.

## `soundness.lp` — the story is one connected plot

Closed-world falsity at the opening (so "provided nothing…"
preconditions work), the `actionBase` name bridge (an embedded
`#script` that folds compiled variant names back to lifted ones —
also the dump's CLI entry point), and four families of constraints:
connectivity, forward motion, repetition limits, endings.

**In this solve:**

- *Connectivity* — every beat after the first must involve an actor
  already in the cast or read a fact an earlier beat wrote. The
  final story passes cleanly: borvia opens and stays on stage; beat
  4 brings cedra in *against* the alden–borvia crisis. A candidate
  like `recover(cedra)` then `demand(borvia, alden)` is killed here
  — beat 2 shares no cast with beat 1 and reads nothing it wrote.
- *Endings* — the engine floor's one-beat story had to end on a
  **landmark**, and `forge-ties` is one (a stabilizing move). The
  full story ends at the horizon — a legitimate cliffhanger, no
  landmark needed (and under a focal question the goal defines done
  anyway: any justified beat may close the story).
- *Forward motion and repetition* — inert but load-bearing: they are
  why "one admissible beat, repeated five times" is never an
  available degenerate story.

## `realism.lp` — the record admits every beat

The raw observed counts (`observed/4` facts) are aggregated in the
encoding itself — `eventCost/4`, surprise `-100·log₁₀` of each
event's smoothed share on its acting pair, via the embedded
`@surprise` helper — then join each `occurs` through the name
bridge, and a single constraint delivers the verdict:

```prolog
:- stepCost(t, W), surpriseMax(M), W > M, acted(t).
```

**In this solve**, the envelope check per beat:

| Beat | Weight | Floor 300 |
|---|---|---|
| `demand(borvia, alden)` | 170 | in — unseen class on a pair with 30 reports |
| `threaten(borvia, alden)` | 170 | in — same pair, same reasoning |
| `protest(borvia)` | 130 | in — the flat unseen weight: borvia's street made no news |
| `mediate(cedra, alden, borvia)` | 148 | in — mutual, both orientations pooled |
| `divert(borvia, cedra)` | 130 | in — unseen on a silent pair |

On this 115-event toy record nothing weighs past 300 — the floor
stands guard idle, and that is honest: it prunes classes the record
*actively argues against* (an unreported class on a pair with a
thousand reports), which thin toy records cannot produce. On real
GDELT worlds it bites — and with the historical base rates attached
(`rootPrior/4`, the product default) the envelope goes
*level-conditional*: each beat is judged against the ladder level
its pair held at the previous beat, so war is admissible exactly
where the story has earned it (`tests/test_realism.py` pins both
behaviours).

The envelope never *ranks* — everything inside it is equally
admissible, and what fills the window is decided by the batches
below.

## `report.lp` — what the week changed, derived

Pure derivation, gated on `hasReport` (raised by the focal question
and by any shape): compare beat 0 to the horizon, net of reversals,
and `#show` the differences as `change/N` atoms — `"shift"` for
ladder moves, `"gained"`/`"lost"` for ties,
`"dom-gained"`/`"dom-lost"` for street states (shown in the task's
dash spelling via `@pddl`, `soundness.lp`).

**In this solve** it derived the three lines under "What changed" —
and, more importantly, those derived atoms are the *raw material*
of every batch below: the focal constraint, the breadth count, the
escalation check and the plot's goal marks all read the report
vocabulary. Note what it did *not* show: beat 3's protests were
consumed by beat 5's diversion (rally-around-the-flag is `divert`'s
precondition and effect), so no street line survives to the report
— it is NET of reversals.

## `focal.lp` — the question, the election, the justification

Three mechanisms, all visible in the staircase:

**Election.** With `electFocal`, one rule turns the protagonist into
a solver choice:

```prolog
1 { focalCountry(C) : has(C, type("country")) } 1 :- electFocal.
```

The story must leave the focal country's standing changed
(`:- query(t), hasFocal, not focalMoved.`). On the election rung the
solver satisfied it with the *smallest* move available: a
`forge-ties(alden, borvia)` beat, borvia elected — a tie gained
counts as standing changed. No ladder needs to move until breadth
asks for it.

**Breadth.** `maximizeLadderShifts` — the engine's one standing
objective — maximizes the count of countries the focal ladder ends
shifted with, at priority 2:

```prolog
#maximize { 1@2, C : focalLadderMoved(C), maximizeLadderShifts }.
```

Third rung: one demand shifts borvia's ladder with one country; two
demands shift it with both neighbors — the maximum a three-country
world allows — so the two-demand week wins. In the final story the
same pressure holds: borvia ends shifted with alden *and* cedra.
What checks breadth's ambition is the floor, not a price: a widening
beat over `surpriseMax` is out however much breadth it would buy
(`tests/test_breadth.py` pins the veto).

**Justification.** `writer/4` tracks whose write of a fact still
stands; `supports/2` links a beat to the earlier beat whose standing
write (or numeric resource) it read; `justified/1` closes the chain
backwards from the goal marks; and every beat must be justified.
The chain for the final story:

```
demand(b,a)  ──tense read──▶  threaten(b,a)  ──▶ goal: a/b neutral→hostile
protest(borvia) ──protesting read──▶ divert(b,c) ──▶ goal: b/c neutral→tense
mediate(c,a,b) ─────────────────────────────────▶ goal: a/b channels opened
```

Beat 3 is the one earning its place indirectly: the protests write
no net change themselves (beat 5 consumes them), but `divert`'s
precondition *reads* the protesting street — unrest at home is what
makes the manufactured dispute tellable. A causal link, not
decoration.

## `shapes.lp` — four carving knives, conjoined

Each shape is one derived marker plus one integrity constraint; all
four hold at once. What each one did here:

- **escalation** (`:- shape("escalation"), deescalated(_,_,_).` plus
  "somewhere it rose"): three escalations, no step-downs. It is why
  no `negotiate`/`deescalate` beat can appear — and why beat 4's
  mediation is the *only* conciliatory gesture available: reopening
  talks is not a ladder move.
- **crisis_diplomacy** (some escalation answered on its own dyad):
  beats 1–2 escalate alden–borvia to hostile, beat 4 opens talks
  *there* — cedra mediates the crisis on the dyad that had it. One
  answered escalation suffices; beat 5's stays open, a legitimate
  cliffhanger.
- **multi_theater** (two beats whose scored pairs share no
  participant): beat 3 is scored on borvia's street, beat 4 on
  (cedra, alden) — disjoint. This is the shape that forces the
  story off the single alden–borvia rail.
- **plot** (every beat justified toward the week's net changes —
  the focal machinery with the goal generalized): the chain above.

**What the shapes killed.** The breadth rung's two-demand week is
the concrete example: `demand(b,c)` + `demand(b,a)` satisfies
breadth but dies three deaths under the standing question —
multi_theater (borvia is in both scored pairs), crisis_diplomacy
(two escalations, neither answered), and it takes the five-beat
completion above to satisfy all four shapes at once. The shapes
also interact with the window: at horizon 2 the conjunction is
**unsatisfiable** — crisis_diplomacy needs both beats on one dyad,
multi_theater needs them disjoint — and clingo proves UNSAT rather
than bending a shape.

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
rule, a curated `warAggressor` fact would seed the aggressor's
`initiated` mark (so no one condemns the invaded side), and the
verdicts land as `initialState/2` atoms the driver copies back onto
the UP task — so validation and narration see the same derived
world.

## `utility.lp` — inert here, and what it would do

No utility-weight facts (`include_utilities` is off by default).
Switched on (`ground(..., include_utilities=True)` —
`UtilityEstimator` learns the weights from the grounding window's
own revealed choices, shrunk toward its `PRIOR` profile), every beat
that leaves its own initiator worse off by the weighted state
features would count against the telling at priority 0 — *below*
breadth: among the widest admissible weeks, the most rational one
wins — and the report would gain a winners-and-losers ledger
(`utilityShift/2`). Borvia's demands, which raise its own
`tense_dyad` count, would each carry a rationality penalty unless
its weights say it minds tension little.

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
    FACTS = 'surpriseMax(300).'   # standing facts restored one at a time
    def _facts(self):
        return super()._facts() + '\n' + self.FACTS

class Elect(Bare):
    FACTS = 'surpriseMax(300). electFocal.'

class Breadth(Bare):
    FACTS = 'surpriseMax(300). electFocal. maximizeLadderShifts.'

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

for cls in (Bare, Elect, Breadth, CAMEOScenarioGenerator):
    print(cls.__name__, '->',
          generate(cls, toy()).outcome(budget=90).narrate(), '\n')
```

Each rung is also a template for isolating any batch: the `Bare`
subclass plus one standing fact exercises any rule group on its own
(the tests go further and pin whole stories with `force_beat`
constraints — see `tests/conftest.py`), and any generator's
`lp_program` attribute is the complete program — banners marking
each batch — for reading or for running straight in clingo.
