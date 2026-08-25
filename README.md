# polyscene

A **generic scenario generator**: an ASP engine that finds the widest
sound story a world admits, and a `Topic` you extend to say what the
world *is*.

The engine knows how to tell a sound story about *some* world. It does
not know which. Supply a topic and it becomes a scenario planner for
that domain — geopolitics, product launches, supply chains, anything you
can write a PDDL domain and a page of rules for.

The engine deliberately attaches **no probability** to what it tells: a
scenario is a realistic, internally consistent future, not a forecast.
Realism is a gate, and structure — a protagonist, stakes, cast, breadth —
picks the story among the admissible.

```python
from polyscene import ScenarioEngine, Topic

class MyTopic(Topic):
    name      = 'my-world'
    domain    = 'domain.pddl'        # what CAN happen
    encodings = ['my-world.lp']      # what SHOULD happen
    def ground(self):     ...        # what IS the case
    def facts(self, task): ...       # what was OBSERVED

engine = ScenarioEngine(MyTopic(), horizon=5)
stories = engine.outcome(budget=300, k=1)    # a ScenarioSet: one telling
print(stories.narrate())                     # under the story tiers, many
                                             # for MyTopic(spread=[axes]) —
                                             # board once, then each story,
                                             # then how they differ
```

## Layout

```
src/polyscene/          the engine
  encodings/*.lp        the engine itself — 14 rule groups
  encodings-v2/*.lp     the second generation (its README): table-driven
                        worlds, the driver bus, the opt-in packs
  encodings-v3/*.lp     the third generation (its README): v2 plus the
                        foresight instruments borrowed from CSF's
                        "Thinking About Tomorrow" (backcasting anchors,
                        wind-tunnel pins, signposts, wild-card knobs)
  engine.py             ScenarioEngine: compile → load → ground → solve,
                        once per telling under a spread
  topic.py              the Topic ABC — the extension point, and
                        Topic.check(), the seam's own sanity check
  scenario.py           Scenario, the engine's half of the model digest,
                        and ScenarioSet, a run's tellings read together
  weave.py              a run's tellings read as ONE story graph: every
                        stretch of world two of them share, and every
                        place different pasts re-converge on one board
topics/
  cameo/                last week's news as a story of the window, via GDELT
  winedark/             Homer's Odyssey as a SPACE of stories: the same
                        past, a different future, cut where the solver
                        chooses — the topic that grew forks() and the weave
  braintrust/           the craft of story as a generic program: rules from
                        the storytelling literature (the Pixar story rules,
                        Adams' spine, the Poetics) as an engine-shaped pack,
                        proved on a Pixar-shaped fable and on winedark
  detroit/              Detroit: Become Human's narrative machine in
                        miniature — three playable androids, one shared
                        November, the protagonist ELECTED per telling; the
                        game's flowchart is the weave, and the braintrust
                        pack grades every ending
baselines/
  scenario_search/      somebody else's method, implemented to be measured
                        against: the two-step scenario search of Steinmann
                        et al. (SESMO 2025), the three methods it was
                        compared with, and the three criteria it was judged
                        on — plus the bridge that reads a polyscene run as
                        points in outcome space, so the engine can be put
                        in the same table
```

## Try it

```sh
./setup.sh                              # venv + polyscene (editable, with deps)
```

Four topics ship in the tree. [`topics/cameo/`](topics/cameo/) grounds a
week of GDELT and tells the story of that window:

```sh
venv/bin/python topics/cameo/main.py --gdelt USA CHN RUS UKR POL BLR
```

[`topics/winedark/`](topics/winedark/) asks the other question — not
*the* story but the SPACE of them. It needs no network at all: the
world is authored, so a fork tree grows in seconds.

```sh
venv/bin/python topics/winedark/main.py --horizon 6 --forks 3
```

[`topics/braintrust/`](topics/braintrust/) asks the question after
that one — what makes any telling in the space a GOOD story — and
answers with the craft literature encoded once, generically: a story
must break an equilibrium early, chain because-of-that, turn, peak
late, be carried by its hero, and never be rescued by a coincidence
it did not pay for. Its fable grows a 27-telling tree in seconds,
spread across sweet, bittersweet, hollow and tragic closes:

```sh
venv/bin/python topics/braintrust/main.py --horizon 12 --forks 2
```

[`topics/detroit/`](topics/detroit/) then takes a question from the
other direction — can the engine recreate a shipped narrative game? —
and answers with *Detroit: Become Human*'s machine in miniature: three
playable androids over one November, the protagonist ELECTED per
telling (the first topic to use that seam), the game's famous
cross-character couplings as plain shared state, and its flowchart as
the weave:

```sh
venv/bin/python topics/detroit/main.py --horizon 12 --forks 2
```

To see what a topic actually costs to build — what the engine supplies
and what geopolitics had to write itself — read
[`topics/cameo/TUTORIAL.md`](topics/cameo/TUTORIAL.md), which walks
one real run end to end. Then
[`examples/macrofin/TUTORIAL.md`](examples/macrofin/TUTORIAL.md) does the
same for a *second* full-size world, and answers the sharper question:
having built one, does the next come cheaper, and does the engine bend?
(It did not.)

[`examples/outbreak/`](examples/outbreak/) is the third, and it is the
one that tested a claim the first two could not. Its antagonist is not a
state or a market but a **pathogen** — an agent with a register of moves
and no interests at all — and the engine took it without a line of
change, including the parts that price self-interest, which simply go
quiet where there is no self to serve. It also found the first genuine
gap in `Topic.check()`: a rule written with `t` inside `#program base`
names a *constant*, grounds cleanly, and fires never, and no
cross-reference against the compiled task can see it because every name
in it is real.

## The two halves

| | supplied by | holds |
|---|---|---|
| **engine** | this package (`encodings/`) | the mechanics, the causal chain, the roles, the implausibility families, the budget, the objective stack |
| **topic** | you | the world model, its ladders, its own families, its instance, its voice |

Neither names the other. The engine never mentions a domain fluent, an
action class or a constant; the topic never touches the solve. They meet
at a declared predicate contract — `encodings/interface.lp` — which
runs in both directions: what a topic **supplies** the engine, and what
engine-derived predicates a topic may **read back**.

Because the read-backs are declared `#defined`, dropping an engine layer
makes a topic's dependent rules go *quiet* rather than fail to ground.
You can withdraw the premise license by not loading `abduction.lp`, and
everything still works.

That property has a price, and `Topic.check()` is what pays it. A typo
goes quiet in exactly the same way a withdrawn layer does:
`holds1("pegged", C, t-1)` against a *binary* fluent grounds cleanly,
fires never, and costs nothing — no error, no UNSAT, just a charge that
silently never applies. Nothing downstream can tell, because clingo is
right to accept the rule and the solver is right to find a model. So the
engine cross-references every read-back (`holds1`/`holds2`, `event1..4`,
`numval`) against the compiled task, by name **and by arity**, on every
compile, and warns with a file and a line. It is generic for the same
reason the seam is: those read-backs mean the same thing in every topic.

It runs itself, on every compile, in every topic — there is no separate
lint pass to remember. A warning is the right default (a topic is
entitled to a dead rule if that is what its author wants), and one flag
turns it into a gate:

```sh
# any topic, any invocation; the check runs before the task is compiled,
# so this costs a ground() and exits non-zero on the first dead citation
venv/bin/python -W error::UserWarning topics/winedark/main.py --horizon 1
```

The contract is declared in `src/polyscene/encodings/interface.lp`,
which lists every predicate a topic may supply and every engine
predicate it may read back.

## What the engine ships

`encodings/`, 14 files, loaded before your topic:

| file | job |
|---|---|
| `tuning.lp` | every charge weight and threshold as a `#const` — the `-c` override surface |
| `runtime.lp` | the only `#script (python)`: the `@base`/`@q`/`@pddl` spelling bridges |
| `scenario-core.lp` | at-most-one-beat mechanics, stop rules, the horizon fence |
| `reification.lp` | compiled task facts → beat shapes (`event1..4`, `holds1/2`) |
| `interface.lp` | the two-way contract, all `#defined` |
| `scale.lp` | the declared numeric scale: constant-delta effects saturate at a topic's `numBound` — inert until one is declared |
| `shapes.lp` | contact and motion: `interacted`, `campaign`, `up`/`downshift` |
| `chain.lp` | the causal track: `supports`, `grounded`, `chainEdge`, `depth` |
| `roles.lp` | protagonist, opposition, the spine (**@4**, **@3**) |
| `consequence.lp` | stakes and cast (**@2**), breadth (**@1**) |
| `realism.lp` | the implausibility families |
| `abduction.lp` | the premise license and parsimony (**@0**) |
| `budget.lp` | the per-pool caps and the ordinariness tiebreak (**@-1**) |
| `features.lp` | a `feature(Axis,Value)` vector per telling — pure read-out |

## How a solve works

The topic's PDDL task goes to the
[ASPPlanner](https://github.com/MFaisalZaki/ASPPlanner) compiler, which
turns it into plain facts: every world fact becomes a term like
`variable(("neutral", "alden", "borvia"))`, every ground action an
`action(...)` term carrying its preconditions and effects. On that
vocabulary, three atoms tell the whole story:

- `occurs(A, t)` — event `A` happens at beat `t`: the one genuine
  *choice* the solver makes; everything else follows;
- `holds(V, Val, t)` — what is true after beat `t` (beat 0 is the
  opening state);
- `caused(V, Val, t)` — what beat `t` *wrote*: the rules read writes,
  not just states, because "who did what" matters to soundness.

The engine then loads `encodings/*.lp` and the topic's own rules,
appends whatever `Topic.facts()` returned, and solves. The
implausibility families **gate** what may be told; the objectives
**pick** among the admissible:

| Priority | Objective | Owner |
|---|---|---|
| @4 | **depth**: the longest driver-chain the protagonist's telling carries — each beat bids once per rung of the chain it answers, so one beat triggering the next outbids scattered gestures | `roles.lp` |
| @3 | the **contest spine**: exchanges on the protagonist–antagonist dyads, each answered antagonist's bid, and each engaged supporter's | `roles.lp` + topic |
| @2 | **stakes and cast**: motives realized at the close, weighted by worth, with the breadth of the acting cast on the same tier | `consequence.lp` |
| @1 | **breadth**, demoted to a tiebreak: as many net relation shifts as the world admits | `consequence.lp` |
| @0 | **premise parsimony**, doubling as the necessity gate: a premise survives only where no premise-free story matches the tiers above | `abduction.lp` |
| @-1 | **ordinariness**: among equally good tellings, the least implausible one | `budget.lp` |

With no objectives grounded the solve is pure satisfaction and the first
sound admissible story stands — one admissible story is as good as
another.

**One grounding, then rounds.** `base`, `step(1..horizon)` and
`check(horizon)` are grounded once; raising the `query(horizon)`
external starts the solve. The horizon is a maximum, not a quota —
`scenario-core.lp` lets the telling stop early — so a story is complete
whatever length it comes back at.

The solve is **anytime**: `budget` seconds per round, and the best story
found stands in if the optimum was not proven in time
(`Scenario.optimality_proven` records which).

Asking for a **spread** turns one solve into several. Each round is a
full lexicographic solve; the engine then reads the round's
`behaviour/2` fingerprint — its values on the axes the topic named — off
the model, adds an integrity constraint forbidding exactly that
fingerprint, and solves again. So every telling after the first is *the
best story that differs on the axes you asked about*, not an unranked
one: the objectives never stand down, they simply run out of ways to
tell the same shape twice. Without a spread there is no fingerprint to
ban, and a run is one round and one story.

**Asking for a fork asks the other question.** `outcome()` promises
distinct tellings and nothing about shared states: two of them may part
at beat one and never stand in the same state again. Where the question
is instead *what else could have happened from here*,
`engine.forks(seed, k=…)` gives the opposite promise — every telling
out of a fork has lived the same prefix — and the SOLVER picks the cut.
The seed travels as `seedBeat/2` externals (raised for one enumeration,
lowered after; false is inert, so an unforked solve is the solve it
always was), and a topic that wants deep cuts reads them and bids the
agreement depth above the engine's own stack. What counts as a
different story is not re-decided: it is the same diversity contract,
the spread fingerprint, banned on entry. Three choices a rewind game
made are parameters rather than law — whether bans persist beyond the
call, whether the seed is banned on entry, and whether a new exact
telling counts as a new story where no spread is raised.

Read a run's tellings together and they are one **weave**:
`shared_prefixes` names every stretch of world two of them share, and
`graph` merges them into a single story graph where re-converging
suffixes fold into one node — so a node with two incoming edges is
different pasts standing on one board with one future, which the prefix
map structurally cannot see. Both read nothing but plans against a
task. [`topics/winedark/`](topics/winedark/) is where they grew and
what keeps them honest.

`engine.lp_program` is the complete program as text, directly runnable —
`clingo <dump>.lp` reproduces the driver's story exactly — and it carries
the diagnostic vocabulary (`implausibility/4`, `feature/2`) for reading a
solve against the machinery.

And no number claims to say how likely any of it is. By design: the
story is *admissible* against its world, sound as a telling, maximal in
stakes and breadth; its probability the engine deliberately does not
compute.

## The cost of a horizon

Each added beat used to multiply the solve by nearly an order of
magnitude: on a compiled three-country cameo board the proven optimum
cost 10s at horizon 5, 96s at 6, 380s at 7 (single thread, the pinned
`bb,lin`), with the first admissible story alone taking 7s / 76s / 294s
of those. Profiling found the wall in the **vendored planner's numeric
layer**: every numeric comparison joined two reified `numValue` atoms,
each grounded once per reachable value — and reachable ranges widen
with the horizon — so comparison grounding grew with the value-range
SQUARED. The fix landed in
[ASPPlanner](https://github.com/MFaisalZaki/ASPPlanners) (the
`claude/numeric-grounding` commit `pyproject.toml` pins): comparisons
ground as one difference `#sum` per guard and step, and values reify
only for the expression effects that must bind them as terms. Same
optima at every horizon, and the wall simply fell:

| | h5 | h6 | h7 | h10 | ground at h13 |
|---|---|---|---|---|---|
| before | 10.3s | 96.2s | 380.4s | — | 12.49M rules, 54s |
| after | 0.8s | 1.1s | 2.3s | 137s proven | 0.67M rules, 3.6s |

For numeric variables whose scale a topic can vouch for, `scale.lp`
goes one step further: declare `numBound(V, LB, UB)` and constant-delta
effects on V **saturate** at the scale's ends, which also caps the
value range the grounder enumerates at the scale's width instead of
growing it with the horizon. That is a semantic claim, not a hint — a
rule comparing V against another fluent sees the clamp — so it is
opt-in per variable and inert when undeclared (the shipped topics
declare none, and their stories are bit-identical with the module
loaded). On the three-country board the declaration is cost-neutral at
practical horizons — the planner-side fix already removed the numeric
wall there — so its audience is deep horizons and wide-range numeric
worlds (an outbreak's case counts, say), not a tuning step every topic
owes.

Two roads were surveyed and closed, and stay closed on their evidence.
Encoding-side surgery elsewhere did not survive its own benchmark:
linearizing the quadratic step joins (the retold memory, the campaign
and prelude shapes, the standing-mark provenance), a redundant
depth-vs-beats bound, and `#heuristic` orderings each reproduced the
exact optima and none beat the shipped encodings in range — the
auxiliary atoms they add cost the search more than the smaller
grounding saves. (`--opt-strategy=usc,k` via `solver_args`, which
halved solve times against the OLD numeric grounding, loses its case
against the new one — `bb,lin` stays pinned, and `solver_args` now
replaces rather than duplicates a re-specified pinned default, so the
override stays expressible where an evaluation wants it.)

And what the engine deliberately does **not** ship is the classical
planner's symmetry breaking — forbid one interleaving of adjacent
commuting actions, keep a canonical representative per multiset. That
transformation is sound where a plan is judged by its final state; here
the ORDER is judged content. The contact and bad-faith windows, the
stutter adjacency, and every charge that reads the state a beat found
(`capacity`, `tie`, the stance ladder) price the same multiset
differently under reordering, and the pool caps make those prices hard
— pruning an ordering can prune the only admissible representative, or
the only optimal one. The symmetries a sequential telling does have are
already broken by construction: silence is absorbing (told beats form a
prefix), at most one beat a step, and the current compiler leaves no
interchangeable action pair to canonicalize (disjunctive preconditions
ride `orGroup`/`orGroupHolds`, which the state decides — there is no
choice left to break; the old compiler's `name_0`/`name_1` disjunct
variants, which WERE such a pair, no longer exist to prune).

## Extending

Most changes touch one layer.

**A new world** — write a `Topic`: a PDDL domain, a `.lp` file of rules,
`ground()` and `facts()`. Nothing in `src/polyscene/` changes. See
[`topics/cameo/`](topics/cameo/) for one full-size world and
[`topics/winedark/`](topics/winedark/) for a second — which is also the
evidence for the genericity claim, since it was built against the
engine without changing a line of it, and asks a question (the space of
stories, not the story) the engine was not designed around.

**A different standing question** — each objective lives in the module
that owns its concern: `roles.lp` (@4 depth, @3 the spine),
`consequence.lp` (@2 stakes and cast, @1 breadth), `abduction.lp` (@0
parsimony), `budget.lp` (@-1 ordinariness). A topic may add its own
bids at any tier.

**Withdrawing a layer** — drop its file from the load set. The premise
license *is* the presence of `abduction.lp`; topics keep grounding
because every engine read-back is declared `#defined`.

## Current limits

- **A topic must be PDDL-backed.** `ground()` returns a
  `unified_planning` task, so a world authored directly as ASP facts
  cannot be a `Topic` — it can only be run against the encodings with
  plain `clingo` (see `examples/toy/standalone/`). Admitting a
  pre-compiled topic is a small extension, not yet made.
- **A spread costs one solve per story, and every story after the first
  is knowingly sub-optimal.** That is not a bug but it is the price:
  every feature axis measured constant across the strict optimal set, so
  diversity does not live in the optimal set at all. Round 2 onward buys
  its difference by giving up cost, and the budget is spent per round —
  `k` scenarios can take up to `k` budgets.
- **Which axes are worth spreading on is unmeasured.** The engine
  enumerates what the chosen axes distinguish and says nothing about
  whether that reads as a genuinely different future to an analyst. The
  `varying()` read-out is the honest report: what the solver actually
  delivered, as against what was asked.

## The road to maturity

The architecture is complete; the evidence is one week deep. What
remains, in the order it should happen:

- [ ] **Check in the regression suite.** Every story the system was
  ever wrong about, as executable probes: the banned tellings
  (the unexplained blitz, the thaw–demand–concede whipsaw, the
  mediate-then-mobilize) asserted UNSAT; the surviving tellings
  (the counter-mobilization crisis arc) asserted SAT; the
  premise-fire and forced-engagement probes asserted to produce
  their atoms. One script, run in minutes, judging every future
  encoding change against the full case law.
- [ ] **Run the cross-week campaign.** The generator has lived a
  single week (2026-07-21, six countries). Sweep `--as-of` across
  10–20 archive weeks and 2–3 casts — including one without the
  United States, so the elections meet a week with no obvious
  hegemon. Keep every story with its ledger. Triage: new farms,
  wrong-reading elections, storyless weeks, budgets that always or
  never bind.
- [ ] **Backtest as containment, not forecasting.** Generate for
  week T from data through T only; then ask (a) was the realized
  T+1..T+h admissible under the same family gates? (b) does its
  implausibility ledger sit in the same range the generator's
  stories do? Reality failing the gates indicts the families;
  generated stories systematically tamer or wilder than realized
  weeks indicts the budgets. Add one blind ablation study: full
  system vs one-family-off, pairwise human preference — every
  family earns its complexity or loses it.
  **Do this on `outbreak` first, then `macrofin`, and not on
  `cameo`.** The blocker has always been that the realized window
  must exist as typed beats, and for news that means hand-coding
  it. `MacrofinGrounder` builds a vintage-correct board from BIS
  and World Bank series for any quarter (`--bis TR ES US DE GB
  --as-of 2018-Q2`), which is exactly the as-of grounding a
  backtest needs — but its typed action stream is one of the two
  sources that must be vendored by hand (IMF iMaPP; Laeven–Valencia
  for the crisis dating).
  `outbreak` has no such gap, which is why it now goes first:
  **OxCGRT is the realized action stream and it is fetched, not
  vendored.** It records policy levels daily per indicator for ~185
  jurisdictions, so the beats that actually happened after T are
  already typed and dated, and a JHU-style case series supplies the
  state they moved through. Replaying Korea's February 2020, Italy's
  March, or New Zealand's elimination campaign as candidate tellings
  is a script today. The one caveat is scope: the panel covers
  2020–2022 and one pathogen, so it tests the machinery against a
  single pandemic rather than against a century of them.
- [x] **Diversity: from the best story to the space of stories**
  (landed 2026-07-26). The analyst's question is a portfolio of k
  genuinely different plausible futures, not the argmax. 18 axes are
  implemented, 15 of them enrolled — 7 generic (`features.lp`) and 8
  in the cameo topic, five tonal and three analyst-facing
  (`focal_terminal_relation`, `settlement_mode`, `third_party_entry`);
  three more sit parked and commented in `geopolitics.lp`. Each was
  classified FREE / CONTESTED against the objective stack by a
  forbid-and-resolve probe, and the read-out was verified not to
  change which stories are generated. The probe's headline finding
  shaped the consumer: *every* axis was constant across the strict
  optimal set (40 optima on the toy, 9 on the example), so **diversity
  does not live in the optimal set at all** — `outcome(k=…)` therefore
  forbids each telling's `behaviour/2` fingerprint and re-solves,
  accepting `@-1`-suboptimal tellings, and `ScenarioSet` states the
  board once and tabulates what actually varied. *What remains is
  evaluation*: nothing yet says whether a k-story spread reads as k
  genuinely different futures to an analyst, or which axes are worth
  the budget they cost.
- [ ] **Calibrate from the archive, not by hand.** The bids (4 / 2 /
  8), the family budgets, flip-flop's two-beat window, the
  half-max coverage gate — all first guesses. The principled
  version: real recorded weeks must score ordinary under the
  families while shuffled weeks score badly, and the constants
  that best separate them win. The cross-week campaign generates
  exactly this data — and on `macrofin` the same experiment is a
  shuffle of a country's own iMaPP instrument sequence, which needs
  no campaign to produce.
- [x] **Engineering hygiene** (landed 2026-07-22): the `--ledger`
  sidecar (machine-readable cost/roles/drivers/charges — the
  campaign's triage instrument) and question-stamped dump names.
  Incremental horizon deepening landed with them and was **retired**
  on 2026-07-26 when the spread loop arrived: the driver now grounds
  one `check(horizon)` and re-solves per scenario instead, which is
  the simpler protocol and the one the standalone dump reproduces.
  Remaining seam, documented:
  doctrine constant names live in the PDDL, values in
  `GdeltGrounder.DOCTRINE` (upstream aspplanner can't mix two
  fluents on one numeric side).
