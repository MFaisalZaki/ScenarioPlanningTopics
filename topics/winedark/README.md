# The Wine-Dark topic — Homer's Odyssey as a space of stories

A second full-size topic, and the one that asked the engine a question
`cameo` never does. Where the CAMEO topic wants **the** story of a
window, this one wants *what else could have happened* — the same past,
a different future, cut as deep as a genuinely different story allows.

The world is the *Iliad* and *Odyssey* merged into one continuous,
fully editable timeline: sixty-odd schemas, twelve episodes from Troy to
Ithaca, four meters (crew, divine, ithaca, kleos), and terminal lines a
telling must actually **close** on. Nothing is pre-scripted. Storylines
are computed by the engine; prose is rendered from them by a template
narrator; the story graph is rendered as ink. Planner, narrator and
script are three readings of one artefact, and there is no language
model anywhere in the loop.

It is the topic half of a narrative deduction game (Wine-Dark), which
is why it wants the shape it wants: the player is dropped into the
middle of a life that has gone wrong, works out which earlier decision
caused it, and either accepts that life or rewinds and changes the
decision. The **library of futures that rewind draws on** is what this
topic generates.

> The game's own design — the evidence model, the accusation grader,
> the montage — lives with the game. What is here is everything the
> engine needs to grow the futures it plays: the world, the rules, the
> voice, and the driver that walks the fork tree.

## What this topic demonstrates

Everything a `Topic` has to supply, at full size — and one thing the
CAMEO topic does not exercise at all:

| `Topic` member | here |
|---|---|
| `domain` | `wine-dark.pddl` — the world model, domain and game layer in one file (~1,600 lines). The game layer lives entirely in `;; @` comment directives, which `unified_planning` ignores |
| | `wine-dark-init.pddl` — the instance, opened where the poem opens: Troy fallen and sacked, the fleet leaving, the first choice on the water |
| `encodings` | `winedark.lp` — the closing constraint, no-repeated-states, the diversity axes, the retell seam; and `winedark-facts.lp`, the vocabulary tables those rules read |
| `ground()` | `topic.py` — the domain and instance parsed through UP's `PDDLReader`. No pipeline: this world is authored, not observed |
| `facts()` | nothing to compute — this topic's facts are the static tables in `winedark-facts.lp`, loaded with the encodings |
| `scenario_class` | `narration.py` — the voice, and the state-description engine `describe()` |
| — | `ink.py` — the run's story graph rendered as an ink script, every word the narration class's own |

The thing `cameo` does not exercise is **forking**:
`ScenarioEngine.forks()` and `polyscene.weave` were both grown here
before being folded into the engine, and this topic is what keeps them
honest.

## The two halves, again

The split the engine's README argues for holds here exactly. What is
generic went into `src/polyscene/`:

- **`ScenarioEngine.forks(seed, ...)`** — enumerate the tellings that
  fork one already told. It reads nothing but engine vocabulary
  (`occurs/2`, `acted/1`, `behaviour/2`, the `query` external), so it
  is as available to a geopolitical window as to a rewind game.
- **`polyscene.weave`** — `shared_prefixes` and `graph`, which read a
  run's tellings as plans against a task and nothing else.

What needs a *world* stayed here: the retell block in `winedark.lp`
that reads the seed and bids the cut depth, and `ink.py`, which cannot
write a word without this topic's narration class.

## Every telling must close

The design presents complete storylines only, so the topic encoding
rejects any telling that reaches its horizon short of every terminal
line. Terminal states are declared as directives —

```
;; @done (home) (reunited)
;; @done (took-immortality)
;; @fail (ithaca-hold lost)
```

— each line a conjunction, the lines disjoining. A fate is **modelled,
not named**: its identifying term is the tuple of its own atoms, and
the line set derives from the `fateNeed/2` facts, so a fate with no
authored reading still closes a story and still reads (its atoms'
words). The constraint is guarded on `fateLine`, so a world declaring
no terminal lines keeps solving — which is what lets `winedark.lp` be
loaded over the test fixture worlds at all.

Two consequences worth knowing before choosing a horizon:

- Measured, nothing closes by beat 4; the shortest closed telling is
  **five beats**, to `took-immortality`. The shortest homecoming needs
  about 21.
- Exhaustion keeps its meaning under the constraint: a cut is exhausted
  when no untold future **closes** from it.

A telling also never revisits a state — a hard constraint, not a
charge, since loop-freedom prunes the search as well as the stories. It
is written on the planner's raw `holds/3` so it covers every arity, and
it names nothing of this world: it could move into the engine unchanged.

## The diversity axes

**Declared wide, raised narrow.** Declaring an axis is cheap
(`featureAxis` plus a table row); every *raised* axis is another
dimension the enumeration can differ on cheaply, and axes dilute — so
the raised set is curated per call, not per topic.

The declared families:

| axis | what it separates |
|---|---|
| `did_X` per schema at `@intensity >= 3` | the deeds — the only kind that can ask for an EARLY fork |
| `fate` | which terminal line closed the telling |
| `arc` | the dramatic shape, summarised as the climax: the highest weight any beat carries and the first beat that carries it — so one fate reached two ways is two stories |
| `crew_left` / `ithaca_left` / `kleos_left` | the rung each ladder stands on at the close: what it cost |
| `ports_called`, `port_X` | the road |
| `protagonist`, `story_length`, `cast_size`, … | the engine's own free axes (`features.lp`) |

The suggested raise-set — seven, spread across the whole arc, and the
default `main.py` ships with:

    fate, did_enter_the_horse, did_blind_the_cyclops, did_shout_your_name,
    did_slaughter_the_cattle, did_kill_the_suitors, crew_left

One relation to keep distinct: fingerprint distinctness is the
**engine's** diversity tool and is stricter than the game's own novelty
key (the causal skeleton) — a different road to the same fingerprint is
novel to the design but banned under a spread. The finer gate waits on
causal-link extraction.

## Running it

```sh
./setup.sh                                        # from the repo root
venv/bin/python topics/winedark/main.py --horizon 6 --forks 3
```

The driver seeds one telling with `outcome(k=1)`, then asks
`engine.forks` for up to `--forks` forks of every telling in the
frontier — the solver picks each cut, deepest first — until the pool
runs dry, which the solver proves. Then it prints the run read three
ways: the opening board once, every telling in the narration class's
prose, the weave (deepest agreements first), and the graph's re-joins
where different pasts meet on one board with one future.

| flag | |
|---|---|
| `--horizon` | story length in beats (default 12; the shortest close is 5, the shortest homecoming ~21) |
| `--budget` | seconds of solving per round (default 300) |
| `--forks` | forks to ask of each telling (default 3) |
| `--spread` | comma-separated axes tellings must differ on; empty falls back to exact-telling distinctness |
| `--ink` | also write the fork tree as an ink script to FILE |

Progress goes to stderr — the tellings own stdout — one line per phase
and per solve round, with the dry-pool proofs called out as proofs.

Verified at horizon 6 with the closing constraint on: the world has one
reachable basin (Ogygia, `took_immortality`) and two roads into it — the
Laestrygonian harbour and the whirlpool — so the fork tree is exactly
those two tellings sharing beat 1, every other cut honestly exhausted.
Reaching the other fates needs story-sized horizons.

## The narration class, and why it is deterministic

`WineDarkScenario` is where every word this topic speaks lives: one
passage per schema (`TEMPLATES`), one choice label (`GLOSSES`), the
event/actor attribution (`EVENTS`, `ACTOR`, `HERO` — whose act a beat
is), display spellings (`NAMES`), terminal readings (`ENDINGS`), and
the board vocabulary (`WHERE`, `READS`, `CREW`). Its `__init__` digests
the topic's own read of the model — `self.fate`, the terminal
conjunction the telling closed on, off the shown `fateClosed/2` — so no
caller ever parses a model.

It is also the **state-description engine**: `describe(atoms)` takes any
iterable of true ground atoms and returns the player's context. That is
deliberately template-per-fluent and deterministic, because a deduction
game reasons *from* the description: every sentence must trace to one
atom, and an invented detail is a false clue. A generative model can sit
behind the same one-line contract later — writing more templates at
authoring time, never prose at run time.

The `;; @` narrative directives in the PDDL (`@tell`, `@gloss`,
`@name`, `@ending`, `@where`, `@reads`, `@hero`, `@kind`, `@directed`)
are read by **no code**: this class is the prose authority, and the
directive text stands as authoring-side documentation.

## Hand-maintained seams

Two, and both fail loudly enough to find:

- **`winedark-facts.lp`** is the topic's vocabulary as static data:
  `agent`, `focalHero`, `motive`, `tieFluent`, `directedPos`,
  `intensity` (each schema's dramatic weight, read by the `arc` axis)
  and the axis tables. A schema added, renamed or reweighted — or a
  port or terminal line added — means editing this file to match.
  `Topic.check()` catches a citation that names nothing (the topic
  declares `tieFluent`/`ladderAxis` and `directedPos`/`deedAxis` as
  its own vocabulary tables for exactly that reason); it cannot catch a
  schema you forgot to weigh.
- **`ground(state)`** is a TODO that asserts. The task opened at an
  arbitrary rewound state is not needed for solver-chosen forks — the
  seed travels as externals — and becomes relevant when the offline
  library grows a replan-from-cut-state form.

## Open ends, in rough order of leverage

1. **The causal consumers.** The lifted, order-free causal-skeleton
   signature (the game's novelty key, WL-hashed), the
   relevant-projection refinement of the weave's merge, and in time the
   accusation grader and the montage. All read causal links; the
   extraction itself was removed as code without a consumer and returns
   from git (`9d7acf6` in the Wine-Dark repo) when the first consumer
   is built. The measured case the projection exists for: at horizon 5
   the whirlpool and moor-inside roads reach Ogygia with identical
   futures but boards apart by exactly three trail atoms.
2. **`ground(state)`** — reopening the task at a rewound state.
3. **The player's rewind** — `engine.continuations(seed, cut, ...)`,
   the caller-names-the-cut form with the prefix pinned by clingo
   assumptions, removed with the causal extraction and returning with
   the live rewind mechanic.
