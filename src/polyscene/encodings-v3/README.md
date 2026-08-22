# The Polyscene Encodings, v3

The third generation of the scenario engine: **v2, verbatim, plus the
foresight instruments**. Where v2's organizing idea was that the engine
owns every rule whose *shape* is domain-independent, v3 adds one idea
on top:

> **The analyst's standing questions — the future to reach, the
> strategy to test, the beats to watch for, the appetite for the
> outlandish — are data too.**

Eleven of the sixteen files are v2's bit-for-bit (their headers still
say v2, deliberately: `diff -r ../encodings-v2 .` is the honest view of
what this generation actually changes). The engine reads its layer from
`ScenarioEngine.ENCODINGS_DIR`, so selecting v3 is a one-line subclass,
no engine edits:

```python
class V3Engine(ScenarioEngine):
    ENCODINGS_DIR = os.path.join(ScenarioEngine.HERE, 'encodings-v3')
```

## The delta

| file | what changed vs v2 |
|---|---|
| `foresight.lp` | **NEW** — backcasting anchors, wind-tunnel pins, the signpost read-out |
| `interface.lp` | the instruments declared on the seam; `signpost/1` among the read-backs |
| `tuning.lp` | the `stress` / `polish_sign` knobs |
| `budget.lp` | reads the knobs: pool caps at `stress` percent, the ordinariness tiebreak times `polish_sign` |
| `features.lp` | the `arc` axis (escalating / deescalating / churning / steady) |

Everything else — the world tables, the driver bus, the packs, the
sequence templates, the roles, the chain, the multi-shot conventions —
is v2 unchanged; see `../encodings-v2/README.md` for that story, and
`../encodings/README.md` for the long-form v1 tour.

## The foresight borrowings

The Centre for Strategic Futures' handbook *Thinking About Tomorrow: A
Handbook for Strategic Foresight*
(csf.gov.sg/thinking-about-tomorrow) describes the instruments a
foresight exercise runs around its scenarios. Four of them have exact
counterparts in this machinery, and v3 implements each **as data**: an
analyst's standing question, declared per run through the facts channel
(`Topic.facts()`, `task.extra_facts`), inert when absent. The engine's
own stance — a scenario is a realistic telling, not a forecast; realism
is a gate, not a score — is already the handbook's ("foresight is not
prediction"), which is what makes the instruments compose instead of
fight:

- **Backcasting** — the handbook's "defining a desired or feared
  future, and then working backwards to identify the policies or
  programmes that will connect the present to the future". `anchor(V,
  true|false)` (and `anchorAtLeast/2`, `anchorAtMost/2` for numerics)
  names the future as a hard condition on the closing state; the
  realism families still gate the path and the objective stack still
  picks, so the answer is *the soundest story that reaches the named
  tomorrow*. UNSAT is an answer, not an error: the world as modeled
  admits no sound path there.

  ```prolog
  % the feared future: the standoff goes to war by the close
  anchor(variable(("in_conflict", constant("russia"), constant("ukraine"))), true).
  ```

- **Wind-tunnelling / war-gaming** — strategies "explored within a
  fictional scenario game". Pin the moves a strategy commits to
  (`enact(A, TT)` for an exact compiled action, `enactOn(C, S, T, TT)`
  on the directed normal form), bar the moves it forswears
  (`refrain(C)`, `refrainOn(C, S, T)`), bench an actor entirely
  (`mute(A)`) — then generate. Under a spread the run returns k
  distinct futures *around* the pinned strategy, which is the tunnel: a
  strategy tested against a set of contrasting futures, not against one
  forecast. A pin the world cannot execute is UNSAT — the strategy does
  not survive contact.

- **Signposts** (early-warning indicators) — foresight work ends with
  monitoring: which observable events would tell an analyst that *this*
  scenario is unfolding. The causal chain already knows: `signpost/1`
  marks the beats the story's close depends on — the anchored future's
  standing writes (the closing beat when nothing is anchored), closed
  backwards over `chainEdge`. A pure read-out: loading it cannot change
  which stories are told. On the six-power board, backcasting the
  Russia–Ukraine war yields `signpost(1) signpost(2)` — the
  mobilization and the attack, not the mediation that follows them:
  watch for those.

- **Wild cards and black swans** — Scenario Planning Plus keeps
  scenario planning at the core "but taps on a broader suite of tools
  … for thinking about black swans and wild cards". Here that is
  tuning, not rules: `-c stress=P` reads every declared pool cap at P
  percent (0 = the most conventional telling the world admits, or
  UNSAT — itself a finding; 300 = the wild-card sweep's triple leash),
  and `-c polish_sign=-1` flips the ordinariness tiebreak so that,
  *among the stories the story tiers already tied*, the most
  implausible admissible variant is told instead of the least. The
  tiers above stand untouched: a black swan still has to earn its
  drama.

The `arc` feature axis (features.lp) rounds the set out: the
scenario-set craft of contrasting story shapes — escalating /
deescalating / churning / steady — as one categorical axis a spread
can ask for. A boiling-frog hunt is then a spread on `(arc,
peak_intensity)`: deterioration with no dramatic beat.

## Compatibility

Any topic that runs on v2 runs on v3 unchanged, and with nothing
declared the two generations tell the same stories: at the defaults the
knob rewrites are bit-identical (`W*1 = W`; `(B*100)/100 = B`) and
foresight.lp derives read-outs only. `tests/test_foresight.py` holds
that claim against the shipped horizon-sweep-2026-v2 dump: the v3
working tree, sectioned around the dump's own board and topic,
reproduces the shipped v2 optimum cost-for-cost, and one probe per
instrument exercises the opt-in behavior — no network, no grounding
pipeline, clingo only. On the six-power board at horizon 3
(bb,lin, single thread):

```
defaults        [-6,-10,-94,-5, 0, 16]   = the shipped v2 encodings exactly
polish_sign=-1  [-6,-10,-94,-5, 0,-21]   same story tiers, spend 16 -> 21
stress=300      [-6,-10,-94,-11,0, 25]   the longer leash buys breadth
stress=0        UNSAT                    every sound story must spend
```

One deliberate asymmetry, documented on the seam: the instruments are
CONSTRAINTS, so a mis-spelled anchor or pin fails LOUD (UNSAT), where
a mis-spelled read-back goes quiet — a hard constraint owes its author
the loud failure.
