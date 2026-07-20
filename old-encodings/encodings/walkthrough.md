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
> structure — the focal question, the breadth objective, the
> tightest-telling beat minimum, the four shapes. The weights shown
> below are *admissibility checks*, not prices paid.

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
 1. Alden turns to rebuilding at home.              recover(alden)            130
 2. Alden extends aid to Borvia.                    provide-aid(alden,borvia) 185
 3. Borvia presses demands on Alden.                demand(borvia,alden)      170
 4. Borvia presses demands on Cedra.                demand(borvia,cedra)      130
 5. Borvia and Cedra open direct talks.             consult(borvia,cedra)     160
The month belongs to Borvia.                        (elected focal)
What changed: alden/borvia neutral→tense; borvia/cedra neutral→tense;
              alden→borvia aid; alden/borvia partners; borvia/cedra talks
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
| + all four shapes + the tightest telling (the standing question) | the five-beat story above — and five is the proven minimum |

Constraints carve the space of admissible stories; the objectives —
breadth first, then the fewest beats — choose within what survives;
with no objective active the first admissible story simply stands.
The sections below follow that order.

## Rule batch zero: the world model's own gates

Before any encoding file speaks, the compiled PDDL preconditions
have already carved hardest. The board offers **41 ground actions**
per beat, but:

- the *lowest-weighted* event on the board is inadmissible —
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

Seven facts and the floor rules:

```prolog
electFocal.  maximizeLadderShifts.  tightestTelling.
shape("escalation").  shape("crisis_diplomacy").
shape("multi_theater").  shape("plot").
surpriseMax(300) :- not hasPriors.   surpriseMax(500) :- hasPriors.
pairFloor(200)   :- hasPairHist.
```

This file is why the five-beat story differs from the one-beat
engine floor: it switches on the focal question, the breadth
objective, the tightest-telling beat minimum, all four narrative
shapes and the realism floors. Delete a fact here and you climb
down the staircase.

## `pacing.lp` — the horizon is a window, not a quota

At most one event per beat; a beat with no event ends the story; a
stop is a commitment (no resuming after a pause); the empty story is
not a scenario.

**In this solve:** it defines the candidate space — stories of one
to five beats — and, under `tightestTelling`, supplies the beat
minimum (`#minimize { 1@1, t : acted(t), ... }`, priority 1, below
breadth). The engine floor returns a one-beat story because the
first admissible story the solver finds is enough; the full
question returns a five-beat story because breadth and the shapes
*need* five beats and the beat minimum refuses a sixth — every beat
is there because some constraint demands it, never for color, and
now that is enforced rather than hoped: with beats unpriced, any
lasting change would otherwise be self-justifying padding under
`shape("plot")`.

## `soundness.lp` — the story is one connected plot

Closed-world falsity at the opening (so "provided nothing…"
preconditions work), the `actionBase` name bridge (an embedded
`#script` that folds compiled variant names back to lifted ones —
also the dump's CLI entry point), and four families of constraints:
connectivity, forward motion, repetition limits, endings.

**In this solve:**

- *Connectivity* — every beat after the first must involve an actor
  already in the cast or read a fact an earlier beat wrote. The
  final story passes narrowly: alden opens (beats 1–2), and beat 3
  brings borvia in *through alden*. A candidate like
  `recover(alden)` then `demand(borvia, cedra)` is killed here —
  beat 2 shares no cast with beat 1 and reads nothing it wrote.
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
| `recover(alden)` | 130 | in — the flat unseen weight: alden made no domestic news |
| `provide-aid(alden, borvia)` | 185 | in — unseen class on a pair with 50 reports |
| `demand(borvia, alden)` | 170 | in — unseen on a pair with 30 reports |
| `demand(borvia, cedra)` | 130 | in — unseen on a silent orientation |
| `consult(borvia, cedra)` | 160 | in — mutual, both orientations pooled |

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

## `report.lp` — what the window changed, derived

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
vocabulary. A change made mid-story and undone by the end would
show nothing — the report is NET of reversals — and under the
tightest telling such a beat rarely survives anyway: a reversed
write justifies nothing and buys no breadth.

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
world allows — so the two-demand telling wins. In the final story the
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
recover(alden)  ──economy (numeric read)──▶  provide-aid(alden,borvia) ──▶ goal: aid, partners
demand(borvia,alden)  ──────────────────────────────────────────────────▶ goal: a/b shift
demand(borvia,cedra)  ──────────────────────────────────────────────────▶ goal: b/c shift
consult(borvia,cedra) ──────────────────────────────────────────────────▶ goal: b/c talks
```

Beat 1 is the one earning its place indirectly: `recover` writes
only a number, but `provide-aid`'s precondition *reads* alden's
economy, so the rebuilding *funds the aid* — a causal link, not
decoration. (And under the tightest telling that link is
load-bearing twice over: an unjustified recover would violate the
plot shape, and a justified-but-needless one would cost a beat the
minimum refuses.)

## `shapes.lp` — four carving knives, conjoined

Each shape is one derived marker plus one integrity constraint; all
four hold at once. What each one did here:

- **escalation** (`:- shape("escalation"), deescalated(_,_,_).` plus
  "somewhere it rose"): both demands step a dyad up, nothing steps
  down. It is why no `negotiate`/`deescalate` beat can appear — and
  why beat 5's consult is the *only* conciliatory gesture
  available: opening talks is not a ladder move.
- **crisis_diplomacy** (some escalation answered on its own dyad):
  beat 4 escalates borvia–cedra, beat 5 opens talks *there*. One
  answered escalation suffices — beat 3's stays open, a legitimate
  cliffhanger.
- **multi_theater** (two beats whose scored pairs share no
  participant): beat 1 is scored on (alden, alden), beat 4 on
  (borvia, cedra) — disjoint. This is the shape that *forces the
  second theater into existence*: every other beat touches borvia.
- **plot** (every beat justified toward the window's net changes —
  the focal machinery with the goal generalized): the chain above.

**What the shapes killed — and what the beat minimum killed.** The
breadth rung's two-demand telling is the concrete example:
`demand(b,c)` + `demand(b,a)` satisfies breadth but dies under the
standing question — multi_theater (borvia is in both scored pairs)
and crisis_diplomacy (two escalations, neither answered) — and it
takes the five-beat completion above to satisfy all four shapes at
once: the answer beat, and a justified non-borvia beat with its own
justifier. Five is therefore the *minimum*, and the tightest
telling makes it the *maximum* too: a sixth admissible beat (every
lasting change self-justifies under plot) would have been legal
padding before, and is refused now. The shapes also interact with
the window: at horizon 2 the conjunction is **unsatisfiable** —
crisis_diplomacy needs both beats on one dyad, multi_theater needs
them disjoint — and clingo proves UNSAT rather than bending a
shape.

## The opening state — the grounder's, not an encoding's

The toy hands the solver a handwritten opening state
(`problem.pddl`: all dyads neutral, borvia's street discontent), so
nothing was inferred — a handwritten problem keeps its own board.
On a GDELT-grounded task the board arrives the same way, just
inferred: `GdeltGrounder` classifies the window's raw aggregates
with its own verdict rules (a 50-event, mean-tone −2.0, q4-share
.40 week opens a dyad at **in-conflict with open channels**,
`mobilized` follows — whoever is at war is on a war footing — and a
curated aggressor of record seeds the `initiated` mark so no one
condemns the invaded side) and writes it all into the task init
before compilation. Either way the encodings receive a finished
world, and validation and narration see the same board by
construction.

## `utility.lp` — inert here, and what it would do

No utility-weight facts (`include_utilities` is off by default).
Switched on (`ground(..., include_utilities=True)` —
`UtilityEstimator` learns the weights from the grounding window's
own revealed choices, shrunk toward its `PRIOR` profile), every beat
that leaves its own initiator worse off by the weighted state
features would enter the raw ledger — and be judged by the
CAMPAIGN at the window's close: forgiven if the initiator ends the
window at or above where it began it, counted against the telling at
priority 0 if not — *below* breadth: among the widest admissible
stories, the most rational one wins — and forbidden outright past
`irrationalityMax`. Borvia's demands, which raise its own
`tense_dyad` count, would carry a rationality penalty only if the
story never pays borvia back for the pressure. The backdown price
would make borvia's later `deescalate` on a dyad it escalated cost
standing, the diversion payoff would make an embattled government's
outward hostility rational, an unanswered war act would price its
victim's silence — and the report would gain a winners-and-losers
ledger (`utilityShift/2`) plus the per-beat price atoms
(`irrationality/2`, `backdownAt/2`, `unansweredAggression/1`).
Motive facts (`motive/3` — the board's standing wars and sanctions,
GKG themes, the curated table) would sharpen the judgment further:
each country's directed stakes score at the opening and the close,
so the campaign that keeps its stake is forgiven its costs and the
story that loses one is not saved by an even state ledger.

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
