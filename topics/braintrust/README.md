# The Braintrust topic — the craft of story as a generic program

The winedark topic asks the engine for a **space** of stories. This
topic asks the question that comes next: what makes any of them a
*good* one — and answers it the way `encodings-v3/foresight.lp`
answered the foresight handbook: by going to the practice literature,
finding the rules with exact logic-program counterparts, and encoding
them **once, generically**, so that no world ever authors dramaturgy
again. It is named for Pixar's Braintrust — the room where craft rules
are applied to whatever film is on the table — because that is what
the pack is: a story editor that will sit in judgment over any world
that hands it a vocabulary.

Two things live here, and the split is the point:

- **`craft/`** — the pack: five `.lp` files that name **no fluent, no
  action class and no constant** of any world. Everything world-shaped
  arrives as data through a declared *story bible* (want, need, flaw,
  comfort zone, routine, weights, terminal lines — the contract in
  `craft-interface.lp`), and every rule goes quiet when its vocabulary
  is absent, so the pack loads over the bare test fixtures unchanged.
- **the fable** — the demonstration world: Scrap the harbour tug, the
  regatta cup she wants, the old ferry she does not know she needs.
  Purpose-built so every craft rule has something to bite, and small
  enough that a 27-telling fork tree grows in seconds.

## The literature map

Each instrument cites its source, and each is one of four kinds: a
**law** (integrity constraint), a **charge** (an `implausibility/4`
tuple in a craft family, priced against the pack's own budget pools),
an **axis** (a `feature/2` the diversity machinery can spread on), or
a **read-out** (shown atoms, free to derive, consumed by narration).

| rule | source | encoding | kind |
|---|---|---|---|
| "Once upon a time… Every day…" | Adams' story spine; Coats 4 | `routine/1` classes maintain the equilibrium; `beatRole/2` phases every beat | read-out |
| "One day…" | same | `incidentAt/1`: the first non-routine beat; charged `cold_open` when it is the telling's first beat, `late_incident` past the first third, and `slow_open` per every-day beat loitering past that window | charges |
| "Simplify. Focus. Hop over detours." | Coats 5; Poetics VIII | the detour cap: routine beats may not outnumber the story, charged per excess beat (`filler`) — the counterweight to the engine's depth objective, which will otherwise pad a telling with routine beats that chain on each other's marks | charge |
| "Because of that…" | same; Poetics IX | **already the engine's**: `chain.lp` grounds it and charges `episodic`, `roles.lp` pays for depth at @4. The pack only *names* it: `and_then` in the beat roles is exactly the beat the engine charged | read-out |
| "Until finally…" | same; Coats 7; Poetics VII | the closing law: a telling must close on a declared `endingNeed/2` line — winedark's fateNeed design, lifted — **and close freshly**: the last beat is the one that completes the line (Poetics VIII: a part whose absence changes nothing is no part) | laws |
| want vs need | Movshovitz, *Pixar Storytelling* | `resolution/1`: sweet (both), bittersweet (need, not want — the house ending), hollow (want, not need), tragic (neither); `askResolution/1` pins a quadrant — rule 7 as backcasting | axis + law |
| stakes, and odds stacked against | Coats 16 | the stakes themselves are **already the engine's** @2 objective; the pack adds the odds: `charmed_life` when nothing ever goes wrong | charge |
| reversal | Poetics X–XI (peripeteia) | the fortune track — rise/fall derived from the hero's own `motive/3` stakes, no new vocabulary — with `turns` counted as an axis and `flatline` charged | axis + charge |
| the climax placed | Field's three acts; Freytag | `climaxAt/1` off the `intensity/2` weight table (winedark's `@intensity` vocabulary, same spelling on purpose; the `arc` axis is derived identically, atom for atom); `early_climax` when the peak lands outside the final act | charge |
| an active protagonist | Coats 13, 1 | `passive_hero` when the hero acts fewer than half the beats; `stolen_climax` when the climax is not the hero's own beat; `effortless` when the want is won without one hero beat ever costing them | charges |
| out of the comfort zone | Coats 6 | `comfortZone/1` lists what the hero is good at; `unchallenged` when no hero beat leaves it | charge |
| the flaw | Poetics XIII (hamartia) | `flaw/1` classes; `flaw_never_shown` when declared and untold; `flaw_bites` — is any fall causally downstream of a flaw beat, read along `chainEdge` — as an axis, because a flaw that costs nothing *this* telling is a legitimate story | charge + axis |
| **"Coincidences to get characters into trouble are great; coincidences to get them out of it are cheating"** | Coats 19; Poetics XV (deus ex machina) | the pack's one law with teeth, and it is *signed*: an exogenous fall is free, but a rise must be **earned** — the hero acts it, or it leans on a standing mark the hero's own earlier beat wrote, or a stated premise carries it (abduction: a confessed setup is a setup). Unearned rises land in the `luck` pool, whose default cap is **zero** | law-by-budget |

## What the engine already owned

Half the craft turned out to be in the engine before this topic asked
— which is the strongest evidence the pack belongs beside it:

- *"and then" vs "because of that"* — `chain.lp`'s episodic charge
  cites Poetics IX in its own comments; @4 pays for the deepest chain.
- *a contest, not a monologue* — `roles.lp`'s protagonist/antagonist
  spine and the @3 exchange objective.
- *what are the stakes* — `consequence.lp`'s @2 motive scoring.
- *surprising yet inevitable* — the realism families and budgets.
- *set up your coincidences* — `abduction.lp`: a premise stated up
  front and shown `premise_floor` times is rule 19's legal loophole,
  and the luck law honours it (`carried/2` exempts the beat).

The pack adds only what was missing: the spine's shape, fortune,
placement, the hero's discipline, want against need, and the luck law.

## What was NOT encodable, and why

Of Coats' 22 rules, most are advice to the *writer's process*, not
properties of the *artifact*: rule 2 (audience vs writer), 8 ("finish,
and let go"), 11 ("put it on paper"), 12 ("discard the first thing
that comes to mind" — though the spread enumeration is its cousin), 21
("identify with your characters"). A logic program judges tellings; it
cannot judge the telling's author. The map above is every rule whose
violation is *visible in the finished plan*, which is the honest
boundary of the method.

## The fable, and what a run looks like

```sh
venv/bin/python topics/braintrust/main.py --horizon 12 --forks 2
venv/bin/python topics/braintrust/main.py --resolution bittersweet   # rule 7 as backcasting
venv/bin/python topics/braintrust/main.py --luck 6                   # buy back one coincidence
venv/bin/python topics/braintrust/main.py --ink out/fable.ink        # the tree, playable
```

Measured (horizon 12, default spread `resolution,arc`, 2 forks per
telling): grounding 0.5s, a **27-telling fork tree** in under a
minute, every dry pool proven UNSAT, closing 5 sweet / 8 bittersweet /
13 hollow / 1 tragic. Tellings print with their spine phases as
section marks — and the phases are honest: a beat labelled *And
then —* is exactly a beat the engine's episodic family charged.

The two load-bearing schemas to watch:

- **`mend-the-mooring`** (an "every day" kindness) writes `favour`,
  the standing mark that later makes `pull-him-free` an *earned*
  rescue off the sands.
- **`the-tide-lifts-you`** is the same rescue *unearned* — it exists
  in the domain and is never told, because the luck budget is zero.
  `tests/test_craft.py` pins all three faces: requiring the tide's
  rescue is UNSAT, `-c luck_budget=6` buys it back (and the ledger
  shows the `cheated_rescue` charge), and the ferry's earned version
  passes at luck zero.

## The genericity claim, measured twice

1. **Over the bare fixture**: the pack loads on the hops world with no
   story bible at all — every instrument quiet, every telling
   admissible (`tests/test_craft.py`).
2. **Over winedark, unchanged**: give the Odyssey a five-line bible —

   ```prolog
   want(variable((@q("kleos"), constant(@q("renowned"))))).
   need(variable(@q("home"))).
   flaw(@q("shout-your-name")).
   routine(@q("sail-on")).  routine(@q("sacrifice-to")).
   ```

   — and the pack judges Homer at horizon 6 without a line changed on
   either side (grounded 1.9s, solved 0.2s). The telling that takes
   Calypso's immortality classifies **tragic** (neither the glory he
   wanted nor the home he needed), and the braintrust's notes read
   like a story editor's: `charmed_life` (nothing goes wrong for your
   hero), `early_climax` (your peak is at beat 3 of 6),
   `flaw_never_shown` (where is the shout at the cyclops?). The
   critique is *correct*: the six-beat Odyssey is a bad short, and
   the pack can say exactly why.

## The story bible: what a new world owes

The whole contract, from `craft-interface.lp`: `want/1`, `need/1`,
`flaw/1`, `comfortZone/1`, `routine/1`, `intensity/2`, `endingNeed/2`,
and optionally `askResolution/1` — plus the `protagonist/1` and
`motive/3` every polyscene topic already supplies. A dozen lines of
tables and one weight per schema (`fable-facts.lp` is the worked
example, its engine half and its bible half labelled). Everything is
`#defined`: answer none of it and the pack is inert; answer part and
exactly those instruments wake.

## Hand-maintained seams

- **`fable-facts.lp`** is the fable's vocabulary as static data, like
  every topic's: a schema added or reweighed means editing it to
  match. `Topic.check()` covers the literal citations.
- **The craft budget is taste.** `craft-tuning.lp`'s weights and the
  two placement fractions were tuned on the fable and offered, not
  calibrated. The calibration experiment that would earn them — score
  real beat-sheets (published Pixar outlines are exactly this shape)
  as ordinary and shuffled ones as expensive — is the same experiment
  the engine's own families are waiting on.

## Open ends, in rough order of leverage

1. **Move the pack engine-ward.** It is written engine-shaped (own
   interface block, all `#defined`, no world vocabulary) so it can
   land in `src/polyscene/` as an opt-in layer the way forks() and
   the weave left winedark. The bar: one more world's bible, authored
   cold, waking every instrument without an edit to `craft/`.
2. **Chekhov economy.** "No beat whose marks nothing later reads" —
   the whole-telling setup/payoff charge. The fresh-close law removed
   the worst of the flab (beats outliving the ending); the general
   form wants care around routine beats, which legitimately pay off
   nothing.
3. **The B-story.** The companion relationship as a second tracked
   arc (Snyder's beat sheet; Barnacle already carries it in the
   fable) — probably a second `motive`-like table and a woven-arcs
   read-out.
4. **A numeric fortune track** for worlds with declared scales
   (`numBound`/`scale.lp`): rise and fall today read boolean stake
   flips only, which is the right first cut and the wrong last one.
