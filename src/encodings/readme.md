# The scenario encodings

This folder is the **rulebook** that turns a raw "what could happen next?"
machine into a generator of readable, plausible future scenarios about
world events.

This page explains what these files are and what each one does, assuming
no background in logic programming, AI planning, or scenario planning.

## The big picture

The wider project works like this:

1. **Read the news.** Real, machine-coded news events are downloaded from
   the GDELT database — a public archive that records who did what to
   whom, worldwide, every day (see `src/gdelt_grounding.py`).
2. **Set the board.** Those events are distilled into a snapshot of the
   current world: which countries are hostile, allied, trading, sanctioning
   each other, and so on. This snapshot becomes the *opening state* of a
   simplified world model whose vocabulary of actions (threaten, negotiate,
   impose sanctions, attack, cease fire, …) is based on CAMEO, a standard
   taxonomy for coding political events.
3. **Explore the futures.** A logic solver called **clingo** is asked:
   *"starting from this opening state, enumerate the different ways the
   next N moves could unfold."* Think of the solver as a tireless
   brainstormer: it will happily produce every sequence of moves that the
   world model allows.

The problem is that "every sequence the model allows" is mostly junk —
millions of move lists that are repetitive, incoherent, off-topic, or
absurd. That is where this folder comes in.

Each `.lp` file here is a set of extra rules loaded on top of the base
world model. Together they act like a demanding **editor** sitting next to
the brainstormer: they throw out sequences that don't read as stories, put
a price tag on moves that current real-world signals argue against, and
collapse thousands of near-duplicate futures into a handful of genuinely
different ones. What comes out the other end is a small set of distinct,
internally consistent scenarios — the kind a human analyst could present.

## What is an `.lp` file?

`.lp` stands for **logic program**. The files are written in the language
of *Answer Set Programming* (ASP), which is read by the clingo solver.
You don't write step-by-step instructions in ASP; you write **facts** and
**rules** ("a story may not start with an empty day", "an event must
involve someone already in the story"), and the solver finds every
world-history that satisfies all of them at once. Lines starting with `%`
are comments. Rules starting with `:-` and nothing on the left are
**constraints** — "throw away any candidate future in which this holds."

The Python driver (`src/asp_scenario_generator.py`) loads these files in a
fixed order on top of ASPPlanner's base encoding:

| Order | File | One-line job |
|---|---|---|
| 1 | `scenario-core.lp` | Pacing: one event at a time, stories may end early |
| 2 | `soundness.lp` | Story editing: one connected plot that moves forward and ends properly |
| 3 | `focus.lp` | Topic control: the story must be about the question asked |
| 4 | `plausibility.lp` | Reality check: unlikely moves are priced, not banned |
| 5 | `dimensions.lp` | Summarizing: reduce each story to its one-line signature |
| 6 | `likelihood.lp` | Reality floor: beats wildly against the observed record are out |
| — | `minimize-surprise.lp` | The optimizing twin's objective (never in the harvest) |

The order matters: later files use vocabulary (like "an event happened at
step t" or "who is in the cast") defined by earlier ones. Running the
pipeline with `--raw` skips all five and returns unedited move sequences —
useful for seeing exactly how much work the editor does.

## The files, one by one

### `scenario-core.lp` — the horizon is a window, not a quota

The base planner wants to fill every time step with exactly one action —
like a novelist forced to write exactly 20 chapters, no more, no fewer.
This file relaxes that:

- **At most one event per "beat"** (time step), so scenarios read as a
  sequence of developments rather than a pile of simultaneous moves.
- **A story may end before the horizon.** The number of steps is a
  *window* we watch, not a length quota to fill. Real scenario writing
  runs a story until the situation reaches a resting point, then stops.
- **A stop is final.** Once the story goes quiet, it stays quiet — "and
  then, after a pause, things picked back up" would just be a longer
  story, not a shorter one.
- **The empty story doesn't count.** At least one thing must happen.

### `soundness.lp` — one connected story that moves forward and ends at a resting point

This is the core "editor" file. It encodes, as formal rules, three
disciplines that professional scenario writers follow (Schwartz, van der
Heijden, and the Shell scenario practice):

1. **Internal consistency.** Every event after the first must connect to
   the story so far — either it involves an actor who is already in the
   cast, or it reacts to a fact an earlier event created. One plot; no
   unrelated side-plots suddenly starting in another part of the world.
2. **Forward motion.** Every beat must actually change the world
   (re-opening talks that are already open is not an event), and no beat
   may be immediately *vacated* by the next one — "mobilize, then
   demobilize" with nothing in between is noise, not narrative. Reversals
   are allowed, but they need an intervening beat to mean something.
3. **Landmark endings.** A story that stops *before* the window closes
   must stop at a resting point: either a stabilizing move (ceasefire,
   negotiation, concession, …) or a punchline that *is* the end state
   (a war begins, sanctions land). A story can't end early on a
   transitional beat like "forces mobilized", and it can't end mid-protest
   with the unrest unanswered. Stories still in motion when the window
   closes are fine — that's a legitimate cliffhanger.

The file also contains a small embedded Python helper that maps compiled
action names back to their human-readable base names, which the other
files' rule tables are written against.

### `focus.lp` — every scenario elects the question it answers

The first step of classical scenario planning (Schwartz, Schoemaker) is
choosing the *focal issue*: scenarios are futures **of something** — say,
"Russia–Ukraine over the next month" — not open-ended world simulations.
But a human-chosen question is a prior: it concentrates every future
where the analyst is already looking, which is tunnel vision. Since this
project's goal is to take the human out of the loop, the question is not
an input here — it is **part of the answer**. Each story *elects* the
pair of countries it is about, the election is emitted with the story,
and the generator sweeps the whole question space (one solve per
askable pair), so the output surfaces answers to questions nobody asked.
A question may also come back with *no* sound answers — that silence is
itself a finding. Whoever still wants to ask a specific question can pin
the election (`--focal A B`).

For each story, relative to its elected (or pinned) question:

1. **The story opens on its question** — the first event involves at
   least one of the focal countries.
2. **The story touches its question** — at some point, an event
   involves *both* focal countries. A story that never visits its own
   question is about something else.
3. **Gated entry** — a new country may join the cast only if the opening
   state already couples it to someone in the story (an alliance, a shared
   border, trade, dependence, sanctions, open talks, or a standing
   tension). Nobody wanders in from nowhere. The same coupling relation
   defines which questions are *askable* in the first place — questions
   are grounded in the world's structure, not free-floating.

### `plausibility.lp` — price the implausible, never forbid it

Scenario analysts want *plausible surprises*: futures that current signals
argue against are exactly the ones worth seeing — as long as you know
their price. So instead of forbidding unlikely moves, this file attaches
**penalty points** to them and leaves them in. The driver then ranks
stories by likelihood *minus* penalties, rather than letting the solver
optimize the surprise away. This mirrors the intelligence-analysis
discipline that every step of a scenario needs a stated driver — a "what
would have to be true".

Two kinds of penalties exist:

- **Signal penalties**, computed against real data. The grounding step
  passes in each country pair's recent "heat" — the average *Goldstein
  score* of their news events (a standard −10…+10 scale rating each kind
  of political event from most conflictual to most cooperative). Escalating
  against a pair the data shows as clearly friendly costs 2 points;
  escalating on a pair the news window never showed interacting at all
  costs 1.
- **Structural penalties**, judgments about statecraft baked into the
  model: demobilizing while your own war still burns (3 points), sending
  aid "uphill" to a country at least as strong as you with no alliance to
  explain it (3), extending friendship toward the ally of a country you
  are at war with (3), piling a fresh sanctions package onto a country you
  already sanction (1 — real, but weakly informative).

### `dimensions.lp` — the behaviour signature of a future

Two futures are meaningfully different when they differ in what an analyst
would put in the scenario's **one-line summary** — not in the ordering or
dressing of the beats that got there. This file computes that summary for
every story, as a set of "signature" facts:

- where each pair of countries ends up on the security ladder
  (neutral / tense / hostile / in conflict);
- whether a new war was entered anywhere in the story;
- how each country's domestic strand ends (reformed / repressed / still
  protesting);
- who ends on a war footing;
- each economy's direction over the story (up / down / flat);
- whether the story *settled* (reached a resting point) or is still
  *open* at the window's edge;
- each dyad's stance **change** over the story (its ladder shift, and
  trade ties forged or severed) — the outcome-first query surface: the
  optimizing twin can be asked, for every possible stance change, for
  the most plausible story that realizes it, ranking "who is likely to
  go to war, who warms up" probability-first.

The solver can then be told to enumerate one story **per signature**
rather than one per move sequence, collapsing thousands of near-duplicates
into a handful of genuinely distinct futures — in the spirit of Dator's
observation that the many imaginable futures fall into a small number of
archetypes. This is the behaviour-planning view of diversity: define the
space of *behaviours* that matter, then keep one best witness per
behaviour class.

### `likelihood.lp` — the observed record as a floor, never a target

The Python side already scores every story's likelihood against the
observed event record; this file gives the solver the same numbers, as
integer "surprise" weights per event class per country pair (the
negative log of the smoothed observed share — small for routine beats,
large for beats the news window argues against). They are used for one
thing only during generation: a **floor**. A single beat whose surprise
exceeds the ceiling — an event class never once observed between two
countries the window covered very heavily — is thrown out before it
wastes any budget. Deliberately *not* a target: telling the solver to
maximize likelihood would turn scenario generation into forecasting,
and every future would collapse onto the most-reported strand repeating
itself. Rare-but-conceivable beats survive the floor by design; they
are the plausible surprises the whole exercise exists to find.

### `minimize-surprise.lp` — the optimizing twin

A one-statement file that turns the surprise weights into a solver
objective. It is **never loaded in the harvesting stack** (see above);
a separate generator (`SurpriseMinimizer`) uses it for the two queries
where optimization cannot hurt diversity, because what is being asked
for is already fixed: *the most likely story answering one question*
(the forecast baseline against which the surprises are measured), and
*the most plausible re-telling of a future the harvest already found* —
same question, same one-line signature, minimum surprise. The second
fixes a real defect of sampling: which witness of a behaviour class the
enumeration happens to return is search-order arbitrary; re-solving the
class with the objective returns its best face.

## Small glossary

- **Beat / step / horizon** — a story unfolds in numbered time steps
  ("beats"); the *horizon* is the last step the solver looks at.
- **Dyad** — a pair of countries and the relationship between them.
- **CAMEO** — a standard coding scheme that classifies political events
  ("consult", "threaten", "provide aid", …); the world model's action
  vocabulary is based on it.
- **GDELT** — a public database of machine-coded news events, updated
  daily; the source of the opening state and the heat signals.
- **Goldstein score** — a −10…+10 rating of how conflictual or cooperative
  a class of political event is; averaging it over a country pair's recent
  events gives that pair's "heat".
- **Answer Set Programming (ASP) / clingo** — a way of programming where
  you state rules and constraints and a solver (clingo) finds every
  solution consistent with them.
- **PDDL** — the standard language in which the underlying world model
  (actions, preconditions, effects) is written before being compiled to ASP.

## References

The disciplines these files formalize, and the data and tools they build
on:

**Scenario-planning craft** (the disciplines in `scenario-core.lp`,
`soundness.lp`, and `focus.lp`)

- Schwartz, P. (1991). *The Art of the Long View: Planning for the Future
  in an Uncertain World.* Doubleday. — the focal issue, scenario logics,
  and running stories to their resting points.
- Schoemaker, P. J. H. (1995). "Scenario Planning: A Tool for Strategic
  Thinking." *Sloan Management Review*, 36(2), 25–40. — the step-by-step
  method, starting from the focal question.
- van der Heijden, K. (1996; 2nd ed. 2005). *Scenarios: The Art of
  Strategic Conversation.* Wiley. — internal consistency and plausibility
  as the tests of a usable scenario.
- Wack, P. (1985). "Scenarios: Uncharted Waters Ahead" and "Scenarios:
  Shooting the Rapids." *Harvard Business Review*, 63(5–6). — the Royal
  Dutch/Shell scenario practice the "professional scenario writers" rules
  refer to.

**Futures archetypes and analytic discipline**

- Dator, J. (2009). "Alternative Futures at the Manoa School." *Journal of
  Futures Studies*, 14(2), 1–18. — many futures, few archetypes; the idea
  behind enumerating one story per behaviour class in `dimensions.lp`.
- Heuer, R. J., Jr. (1999). *Psychology of Intelligence Analysis.* CIA
  Center for the Study of Intelligence. — the "what would have to be true"
  driver discipline behind pricing rather than forbidding in
  `plausibility.lp`.

**Data sources** (the signals in `plausibility.lp` and the grounding)

- Leetaru, K., & Schrodt, P. A. (2013). "GDELT: Global Data on Events,
  Location, and Tone, 1979–2012." ISA Annual Convention. Data at
  <https://www.gdeltproject.org>.
- Schrodt, P. A. (2012). *CAMEO: Conflict and Mediation Event Observations
  — Event and Actor Codebook.* Pennsylvania State University. — the event
  taxonomy the action vocabulary is modelled on.
- Goldstein, J. S. (1992). "A Conflict–Cooperation Scale for WEIS Events
  Data." *Journal of Conflict Resolution*, 36(2), 369–385. — the scale
  behind the dyad heat signal.

**Solver and planning technology**

- Gebser, M., Kaminski, R., Kaufmann, B., & Schaub, T. (2019). "Multi-shot
  ASP Solving with clingo." *Theory and Practice of Logic Programming*,
  19(1), 27–82. Tooling at <https://potassco.org>. — the clingo solver and
  the `#program base/step/check` incremental-solving idiom these files use.
- Lifschitz, V. (2019). *Answer Set Programming.* Springer. — an
  introduction to the rule language the `.lp` files are written in.
- McDermott, D., et al. (1998). "PDDL — The Planning Domain Definition
  Language." Yale/AIPS-98 Planning Competition Committee. — the language
  of the underlying world model.
- Abdelwahed, M. F., et al. *Behaviour Planning: A Toolkit for Diverse
  Planning.* — the diverse-planning framework (behaviour spaces, one
  witness per behaviour class) that ASPPlanner and `dimensions.lp`
  implement.
