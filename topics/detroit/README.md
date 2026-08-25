# The Detroit topic — *Detroit: Become Human*'s narrative machine, recreated

Can this engine recreate *Detroit: Become Human*? Not the game — the
thirty chapters, the performances, the QTE cinematography stay in the
game. But the game's celebrated NARRATIVE MACHINE turns out to be,
piece by piece, things this engine already is — and one thing no topic
had exercised yet. This topic is that argument made runnable: the
three storylines' load-bearing beats over one shared November, judged
by the braintrust craft pack (its third world, unchanged), rendered as
prose, weave and ink.

## The mapping, feature by feature

| the game's signature | the engine's own machinery |
|---|---|
| the post-chapter **flowchart** | the fork walk and the weave: `engine.forks()` retells a telling as deep as a genuinely different story allows, and `shared_prefixes`/`graph` of the results IS the chapter graph — `--ink` renders it playable |
| **three playable characters** | protagonist ELECTION — the seam `roles.lp` always declared ("the domain elects or is told them") and no topic had used: `detroit.lp` elects one hero per telling from the `playable/1` menu (`1 { protagonist(P) : playable(P) } 1`), the antagonist follows through the `foil/2` table (Connor's story is opposed by Markus, Markus's by Connor, Kara's by Todd), and a spread on the engine's own `protagonist` axis retells the same month three ways |
| **cross-character consequences** (your Connor choices haunt your Kara chapter) | one shared state. There is nothing to build: the storylines interleave in one timeline, so Markus's conduct is simply *standing in the world* when Kara's chapter reads it |
| the **public opinion** meter | a winedark-style ladder (`opinion`: hostile → uneasy → sympathetic), climbed by the broadcast and the silent march, dropped by fire and the storm, spread on as `public_opinion` |
| **deaths that do not end the story** | fluents doing what fluents do: `draw-on-markus` deletes `(alive markus)`, and the world keeps telling — `leaderless-collapse` is what the movement does next |
| **deviancy** (the wall coming down) | `deviant/1`, per android, each break gated its own way: Kara breaks against an order, Markus against an accusation, Connor only at the Crossroads and only if his mercies have made him `wavered` |
| multiple **endings**, graded | the craft pack's terminal lines and want/need quadrant: want = `freedom-won`, need = a sympathetic city — sweet is the song, hollow is the storm, tragic is the crackdown |

## The two couplings that make it Detroit

Both are in `tests/test_detroit.py` as UNSAT proofs, because both are
the game's most-loved structural facts:

- **Kara's border reads Markus's revolution.** `cross-the-border`
  requires the opinion ladder off its bottom rung, and only the
  movement's beats move that ladder — so demanding her crossing while
  forbidding `seize-the-airwaves` and `march-in-silence` is UNSAT.
  Whether she carries Alice across depends on how someone else ran a
  revolution she never sees.
- **The violent win needs Connor.** `storm-the-camp` requires
  `army-awakened`, which only a *deviant* Connor at the CyberLife
  tower can supply — and Connor can only turn if his own mercies
  (`let-them-run`, `save-your-partner`) cracked the mission first.
  Storm-without-the-army is UNSAT.

And the endgame fork is exactly the game's: sweet is provably the
song (the storm always sours the city on its way in, so freedom with
a sympathetic close has one route), verified by the `ask='sweet'`
backcast.

## Running it

```sh
venv/bin/python topics/detroit/main.py --horizon 12 --forks 2
venv/bin/python topics/detroit/main.py --hero kara --ink out/kara.ink   # one character's flowchart, playable
venv/bin/python topics/detroit/main.py --resolution sweet               # demand the song
venv/bin/python topics/detroit/main.py --resolution hollow              # demand the storm (Connor must cooperate)
```

Measured at horizon 12 (grounding 0.6s): the default fork walk grows
a **23-telling tree** — 8 Connor tellings, 8 Markus, 7 Kara; all four
endings (6 across the line, 5 freedom, 6 taken, 6 the recall) and all
four quadrants (3 sweet, 9 bittersweet, 2 hollow, 9 tragic), with
every dry pool proven UNSAT. Pinning `--hero kara` grows her own
59-telling flowchart and renders it as ink. The sweet backcast solves
in ~6s (proven); the hollow one keeps its budget busy and stands on
an unproven incumbent — the anytime design working as sold. The
first solve the engine ever ran on this world elected Kara unasked
and told her dark route: taken at a hostile checkpoint, graded
*tragic — neither*. The braintrust's grades read like the game's own
post-chapter screens: the hollow storm ending arrives charged
`stolen_climax` and `effortless` — freedom won by someone else's army
at the last beat — which is a fair review of that ending.

## What the election exercises for the first time

- `protagonist/1` as a **choice rule** over a per-run menu (the
  `--hero` flag narrows `playable/1` through the facts channel), with
  the objectives electing whose story the telling optimally is.
- `antagonist/1` **following the election** (`foil/2`), so the same
  two characters swap roles between tellings: the Crossroads scene is
  mandatory in both Connor's and Markus's tellings, from opposite
  sides — `roles.lp`'s opposition ticket enforces it.
- The braintrust pack **per-elected-hero**: the fortune track, the
  agency charges and the luck law all read `protagonist(H)`, so they
  follow whoever was elected — while the want/need quadrant stays the
  city's, which is the honest reading of an ensemble piece: a Kara
  telling that closes `(safe alice)` under a crushed revolution is
  graded tragic in the large, because she got out of *that* Detroit.

## Hand-maintained seams

The same two as every authored topic: `detroit-facts.lp` must track
the domain by hand, and `Topic.check()` covers the literal citations.
One seam is new: `playable/1` arrives through `facts()` per run, so
the static facts file deliberately does not declare it — a second
declaration there would widen every pinned run's menu back to three.

## Open ends, in rough order of leverage

1. **Amanda and the garden.** Connor's handler — the pressure on the
   machine side of the Crossroads — is cut; with her, the machine
   route gets its own fortune track instead of reading as pure loss.
2. **A Kara companion arc.** Luther, and the game's `Alice trust`
   meter as a second ladder — the braintrust's B-story open end and
   this topic want the same extension.
3. **Chapter markers.** The game's flowchart is per chapter; the
   weave is per run. A `chapter/2` table over beat windows would let
   the ink renderer emit one knot-group per chapter, which is the
   last cosmetic step to the game's own presentation.
4. **Public opinion as a numeric meter** under `scale.lp`, once the
   pack's numeric fortune track exists: the game's meter has more
   than three rungs, and saturating deltas are exactly its behavior.
