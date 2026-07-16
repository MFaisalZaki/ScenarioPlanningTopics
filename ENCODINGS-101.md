# The Encodings, Explained Simply

This is the beginner-friendly tour of the six files in `src/encodings/`.
No ASP experience assumed — if you've written any code and can read an
`if` statement, you're fine. (The technical deep-dives live inside the
`.lp` files themselves, and in Arabic in [EXPLANATION.ar.md](EXPLANATION.ar.md).)

---

## The 30-second version

This project answers: **"what are the genuinely different ways the next
few weeks could go for these countries?"**

Think of it like producing a season of short films about the same cast of
countries. We need six crew members:

| File | Crew role | Job |
|---|---|---|
| `signature.lp` | The **archivist** | Decides when two films are "the same film" |
| `shape.lp` | The **editor** | Cuts films with filler scenes |
| `strata.lp` | The **genre picker** | Makes sure we get war films AND peace films |
| `plausibility.lp` | The **believability judge** | Fines films for silly plot moves |
| `realism.lp` | The **geopolitics fact-checker** | Fines films where the wrong country starts the wrong war |
| `tempo.lp` | The **scheduler** (optional) | Cuts films whose plot can't physically fit the requested calendar |

A solver called **clingo** reads all five files at once and generates the
films. The first three files use *hard rules* ("this is forbidden"), the
last two use *fines* ("this is allowed but costs points") — and the total
fine is how we rank a future as **likely**, **possible**, or **tail risk**.

---

## Two minutes of background

**The planning part.** The world model is a board game written in PDDL:
countries are players, and each turn exactly one action happens —
`threaten`, `attack`, `impose-sanctions`, `mediate`, and so on. Actions
have requirements ("you can only attack someone you're hostile with") and
effects ("now you're at war, both economies drop by 2"). A *plan* is a
legal sequence of, say, 8 turns. That's one possible future.

**The ASP part.** Answer Set Programming is a way to describe a problem
with facts and rules, and let a solver find all the solutions. You only
need to read two shapes of rule:

```prolog
head :- body.        % "head is true whenever body is true"
:- body.             % "body must never be true" (a forbidden combination)
```

So `country(C) :- has(C, type("country")).` reads: *"C is a country
whenever C is typed as a country"*. And `:- time(T), T > 0, not changed(T).`
reads: *"it is forbidden for a turn to change nothing"*.

One more idea and you have everything: `#project` tells the solver
*"only count solutions as different if they differ on THESE facts"*.
That single directive is the engine of the whole project.

---

## signature.lp — when are two futures the same future?

**The problem it solves.** The game allows astronomically many legal
8-turn sequences, but most are the same story shuffled around. If Borvia
threatens Alden on turn 2 versus turn 3, no analyst cares — same future.
We need a *fingerprint* such that two plans with the same fingerprint
count as one.

**The fingerprint has two parts:**

1. **Where the world ends up** (`sigStatus`): which pairs of countries end
   the story tense / hostile / at war / trading partners.
2. **What big things happened along the way** (`sigArc`): who ever attacked
   whom, who backed an ally, who cracked down on protests — the events a
   news reader would remember.

That's it. Two futures with the same ending and the same memorable events
are the same future.

**A rule, read aloud:**

```prolog
arcFired((B, X0, X1)) :- occurs(action((N, X0, X1)), _), baseOf(N, B), dyadicArc(B).
```

*"A memorable arc (event B, from X0, against X1) fired if that action
occurred at ANY time"* — note the `_` where the time goes. Throwing the
timestamp away is deliberate: **when** the war started is storytelling,
not behaviour. That underscore is what stops the portfolio being eight
copies of the same war starting on different days.

**The punchline:**

```prolog
#project sigStatus/3.
#project sigArc/1.
```

*"Solver: enumerate one solution per distinct fingerprint."* No loops, no
duplicate-checking code — the solver itself guarantees one plan per
distinct future, and can even count exactly how many distinct futures
exist.

**One quirk worth knowing:** the compiler sometimes splits one action
into variants named `attack_0`, `attack_1`... A tiny embedded Python
function (`@basename`) strips the suffix so they all count as `attack`.

---

## shape.lp — no filler scenes

**The problem it solves.** Nothing in the game rules stops a plan from
padding its 8 turns with pointless moves — flip something, flip it back,
done. Legal, but not a story. This file is the editor with two red pens:

**Red pen #1 — every scene must change something:**

```prolog
:- time(T), T > 0, not changed(T).
```

*"Forbidden: a turn after which the world looks exactly like it did
before."*

**Red pen #2 — Chekhov's gun.** In theatre, if a gun appears in act one,
it must fire by act three. Same rule here: every change a turn makes must
*matter* — either

- some **later action uses it** (you threatened them, and that hostility
  is what your turn-5 attack required), or
- it **survives to the end** of the story (you severed a trade tie and it
  stayed severed — that's part of where the world lands).

A change that gets quietly undone and never used was a filler scene:
forbidden. The bookkeeping predicate `heldTrue(V, T, T2)` just tracks
"the thing you changed at turn T was still in place at turn T2" — if
someone undoes it in between, the chain breaks and it no longer counts.

**Why fines aren't enough here:** a padded story and its unpadded core
have the *same fingerprint*. If padding were merely fined, the solver
could still hand you the padded version as the representative. Filler
isn't "less believable" — it's *not a scenario* — so it's banned outright.

---

## strata.lp — order one film per genre

**The problem it solves.** Even with fingerprints, one big enumeration
returns whatever the solver finds first — probably 300 small variations
of one kind of ending. Analysts want spread: what does a *war* future
look like, a *crisis* future, a *calm-down* future?

**The trick:** run the generator several times, each time with a hard
constraint on the ENDING, and pick which constraint via a command-line
switch (`-c stratum=war`). Read the constraints like a bouncer's list:

```prolog
:- stratum = war,  not conflictFinal.   % war genre: forbidden that nobody ends at war
:- stratum = calm, conflictFinal.       % calm genre: forbidden that anyone ends at war
:- stratum = calm, hostileFinal.        % ...or even openly hostile
```

For worlds grounded in real data (which may already contain a war — you
can't ask Russia–Ukraine to be "calm" in 10 steps), the genres are about
**what changed**: `new_war` (a fresh war breaks out), `escalation`
(things get worse, but no new war), `resolution` (a standing war ends),
`frozen` (everything stays as tense as it was).

**The clever property:** the genres are designed so every possible ending
belongs to *exactly one* of them. So running the four genres and merging
the results can never produce a duplicate — no cross-checking needed.

(There's one gnarly rule computing each pair's *starting* severity level
with a `#min` aggregate and a sentinel value `4` — all it means is:
"look up where this pair started on the ladder; if nothing is recorded,
they started neutral.")

---

## plausibility.lp — the weirdness fee

**The problem it solves.** Hard rules decide what futures *exist*. But
plenty of legal moves are strategically silly, and we don't want silly
tellings presented as the default. Solution: attach a **fine** to each
silly move. The solver then naturally prefers the cheapest (most
believable) telling of every story, and the total fine tells us how
believable a story can possibly be.

**The fine list** (bigger = sillier):

| Fine | Move | Why it's weird |
|---|---|---|
| 4 | Giving aid to a country **richer than you** | Patronage flows downhill, not uphill |
| 3 | Gifting aid to a **non-ally while you're at war** | Your own war chest needs the money |
| 3 | Picking a diversionary quarrel **with your own ally** | Torching an alliance for a news cycle |
| 2 | Imposing sanctions **while nearly broke** | Sanctions project economic power you don't have |
| 1 | A relationship **flip-flopping** back to a state it already had | Oscillation is the planner gaming the rules, not geopolitics |
| 1 | Protests **relapsing** after being pacified once | Same flip-flop logic for the domestic strand: protest → crackdown → protest laps are the planner mining a restive population for plot |

Each fine is written as a `penalty(...)` fact plus one shared objective:

```prolog
penalty((brokeSanctions, S, R, T), 2) :- sanctionEvent(S, R, T), economyAt(S, ES, T-1), ES <= 2.
#minimize { W, T : penalty(T, W) }.
```

Read: *"a 2-point penalty whenever S sanctions R while S's economy is at
most 2"*, and *"solver, keep the total penalty small."*

**Why fines are separate facts** (instead of a built-in solver feature):
the driver needs to say "show me every story whose fine is at most X" as
a *hard* cutoff, and that only works if the fines are ordinary facts a
rule can sum over. (We tried the built-in way; it breaks subtly when
combined with `#project`. The comment block in the file tells that war
story.)

---

## realism.lp — who starts wars against whom?

**The problem it solves.** The fines above price *kinds* of moves but
ignore *who* is doing *what to whom*. Before this file existed, the
system happily presented "Russia launches long-range strikes on the
United States" as a top future — legal in the game, zero fines, absurd
as a headline prediction. This file prices the war itself:

| Fine | War event | Intuition |
|---|---|---|
| +3 per skipped rung | War between countries that started **tense** (+3) or **neutral** (+6) | Wars between last week's friends are rarer than flare-ups of old feuds. If live GDELT data shows the pair's news signal already confrontational, the neutral rate drops to the tense one — the confrontation is observably underway |
| +2 | War **started by a status-quo country** | The game marks some powers as revisionist — war-starting is *their* move. Joining an ally's defence is exempt |
| +8 | **Two major powers** fighting directly | Nuclear-age deterrence. The heaviest fine on the board — it alone pushes a future into "tail risk" |
| +5 | Starting a war on a country **allied to a major power** | Extended deterrence: the guarantor might come in. Joining a war already underway is exempt — at that point the shield has already failed |
| +3 | A non-major **starting a war on a major power** | Punching up is deterred by sheer weight — rare (Georgia 2008, the Falklands) but not never, hence a moderate fine. The reverse, major-on-minor, is the default war shape and stays free |
| +8 | Attacking your **own treaty ally** | The sharpest against-type move there is; stacked with the cold-start fine it lands in the deepest tail |
| +4 | War inside a standing **aid relationship** (either direction) | You armed them, or they fund you — "Borvia aids Cedra, then invades Cedra" used to enumerate as a *likely* future |
| +2 | Attacking your own **trading partner** | You're burning your own money. Checked against the story's *live* state: a partnership forged mid-story counts, a tie already severed does not |
| +2 | War on a pair whose **real-world news signal looks friendly** | Fed by live GDELT data: two pairs can both look "neutral" on the game board while the event stream shows one drifting cooperative |

The fines **stack**. A status-quo superpower cold-starting a war against
a fellow superpower it trades with collects 6+2+8+2 = 18 points — deep
tail-risk territory. Meanwhile "Belarus joins Russia's existing war"
costs 0 (hot pair, joining is exempt) — and indeed, on the real grounded
world, that's exactly the future the system now ranks most likely for
the *new-war* genre. The fines encode common sense, and the output reads
like it.

**Important:** expensive futures are **not deleted**. Tail risks are the
whole point of scenario planning — they're enumerated, narrated, and
*labelled* as tail risks instead of being presented as the default story.

---

## tempo.lp — can the plot fit the calendar? (optional)

**The problem it solves.** The game has no clock — a "turn" is just the
next newsworthy event. But analysts ask clock questions: *"show me the
futures where a war starts within a week."* Each event type carries a
curated pace estimate (in `src/tempo.py`): a demand lands in 1–5 days, a
mobilization takes 7–30, an invasion follows in 2–14. This file loads
only when you ask a clock question (`--deadline war=7`,
`--span-max 30`) and throws out every future whose plot **cannot
physically fit** the calendar even at top speed.

**The trick that keeps it fast:** all clock questions are "…by day N"
questions, so a future can make the date if and only if its *fastest*
telling makes the date. The solver just sums each turn's minimum days —
no new choices to search through:

```prolog
minDay(T, S) :- time(T), T > 0, S = #sum { Lo, T2 : stepLo(T2, Lo), T2 <= T }.
:- deadlineBy(Id, _), not deadlineMet(Id).
```

The plausible calendar itself (how many days each scene *probably*
took) is computed afterwards in Python and printed in the briefs
("spans ≈ week 6", "Expected ≈ day 4").

**A result worth savoring:** ask the toy world for a war within 7 days
and you get **zero futures** — nobody starts mobilized, and mobilizing
takes at least a week, so no invasion can credibly happen that fast.
Ask the real grounded world — where Russia and Ukraine are already
mobilized — and you get dozens. The clock constraint understands
readiness.

**Two things the scheduler never does:** it never *splits* futures (two
tellings of one story on different calendars are the same future), and
it never affects the fines (the cost of a story is about its moves, not
its pace).

---

## How it all comes together

One run per genre does this:

1. **Cheapest possible fine?** Solve once, get the genre's minimum total
   fine (say 0).
2. **Enumerate in price bands.** All fingerprints achievable at the
   minimum → **likely**. Within minimum+4 → **possible**. Within
   minimum+12 → **tail risk**. (Each band is a hard cutoff using those
   `penalty` facts.)
3. **Pick and polish.** Choose k futures across the bands (or `-k all`
   for every single one), re-solve each chosen fingerprint for its
   *cheapest* telling, and hand the plans to the narrator.

The narrator replays each plan through a simulator and writes the prose
brief — headline, one sentence per event, where the world lands, and a
"watch for" line naming the earliest real-world observable event that
would tell you *this* future is unfolding.

```
$ ./venv/bin/python src/generate.py --strata war --horizon 8 -k 3
== stratum war | horizon 8 | plausibility tiers ==
3 future(s) from 600 classes within cost 8+12 (likely 131 / possible 368 / tail risk 101)
-- future 1 | likely | cost [8] --
   1. demand(borvia, alden)
   2. threaten(alden, borvia)
   ...
```

600 genuinely different war-futures exist for the toy world (v8's
stand-down and sanctions-relief events are memorable, so they split
stories v7 collapsed); the cheapest ones cost 8 — a war *requires* one
cold start (+6) in a world that begins at peace, and on this board every
opening war is either a status-quo power acting against type (+2), a
minnow punching up at the major (+3), or an attack on the major's
protected ally (+5). The fine system is telling you the cheapest war is
the provoked one: the revisionist pressures its neighbours until the
status-quo major hits back. The solver proved all of it in a few
seconds.

---

## Mini-glossary

| Term | Plain meaning |
|---|---|
| **plan / future** | One legal sequence of turns — one way the story could go |
| **behaviour class** | A group of plans with the same fingerprint; we show one representative |
| **signature / fingerprint** | Final relations + memorable events; identity of a class |
| **stratum / genre** | A hard constraint on the ending (war, calm, new-war, ...) |
| **horizon** | Number of turns in the story |
| **penalty / fine (`penalty`)** | Points charged for a legal-but-odd move |
| **tier** | Price band of a class: likely / possible / tail risk |
| **`#project`** | Solver directive: "one solution per distinct fingerprint" |
| **grounding (ASP)** | The solver expanding rules-with-variables into concrete rules |
| **grounding (GDELT)** | Building the starting world state from real news-event data |
