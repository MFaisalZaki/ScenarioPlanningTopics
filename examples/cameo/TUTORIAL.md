# Tutorial — the CAMEO topic

### How a week of news becomes a story, and what it took to build

This walks through one real run end to end: the window of **2026-07-26**,
six countries, seven beats, five scenarios. Every number, table and
sentence quoted below comes from that run's artifacts —
[`sandbox/2026-07-26-h7.md`](sandbox/2026-07-26-h7.md) (the story),
`sandbox/2026-07-26-h7.ledger.json` (the account) and
`sandbox/2026-07-26-h7.lp` (the program). Nothing here is illustrative.

```sh
venv/bin/python examples/cameo/main.py \
    --gdelt USA CHN RUS UKR IRN ISR \
    --as-of 2026-07-26 --horizon 7 --scenarios 5 --ledger \
    --spread focal_terminal_relation settlement_mode third_party_entry
```

---

## 0. The thing itself

The whole run, verbatim — the board it opened on, the five stories it
told about that board, and the table saying how they differ. Everything
after this section is an answer to *where did that come from*, so it is
worth reading once before the machinery:

```text
The world today:
  Between countries (row → column):
  ┌───────────────────┬───────────────────────────────┬───────────────────────────┬──────────────────────────────┬──────────────────────┬───────────────────────────────┬──────────────────────────────┐
  │                   │ China                         │ Iran                      │ Israel                       │ Russia               │ Ukraine                       │ the United States            │
  ├───────────────────┼───────────────────────────────┼───────────────────────────┼──────────────────────────────┼──────────────────────┼───────────────────────────────┼──────────────────────────────┤
  │ China             │ ·                             │ trading partners          │ tense                        │ trading partners     │ openly hostile, open channels │ trading partners             │
  │ Iran              │ trading partners              │ ·                         │ at war                       │                      │ openly hostile                │ openly hostile               │
  │ Israel            │ tense                         │ at war                    │ ·                            │ tense, open channels │ tense, open channels          │ tense, allies, open channels │
  │ Russia            │ trading partners              │                           │ tense, open channels         │ ·                    │ at war, sanctions             │                              │
  │ Ukraine           │ openly hostile, open channels │ openly hostile            │ tense, open channels         │ at war, sanctions    │ ·                             │ trading partners             │
  │ the United States │ trading partners              │ openly hostile, sanctions │ tense, allies, open channels │ sanctions            │ trading partners              │ ·                            │
  └───────────────────┴───────────────────────────────┴───────────────────────────┴──────────────────────────────┴──────────────────────┴───────────────────────────────┴──────────────────────────────┘
  Within countries:
  ┌───────────────────┬───────────────────────────────┐
  │ Country           │ Condition                     │
  ├───────────────────┼───────────────────────────────┤
  │ Iran              │ forces massed against Israel  │
  │ Israel            │ forces massed against Iran    │
  │ Russia            │ forces massed against Ukraine │
  │ Ukraine           │ forces massed against Russia  │
  │ Ukraine           │ popular discontent            │
  │ China             │ strong economy (9)            │
  │ Iran              │ steady economy (4)            │
  │ Israel            │ steady economy (6)            │
  │ Russia            │ strong economy (7)            │
  │ Ukraine           │ steady economy (5)            │
  │ the United States │ strong economy (10)           │
  └───────────────────┴───────────────────────────────┘

────── scenario 1 of 5 ──────
The story:
   1. Standing with China, Iran imposes sanctions on Ukraine, biting into its economy and stoking popular discontent.
   2. Answering Iran's pressure on the record, Ukraine imposes sanctions of its own on Tehran.
   3. With the United States' sanctions biting, Iran masses forces against Washington.
   4. With interests of its own at stake in Iran, China steps in to mediate between the United States and Tehran, reopening channels.
   5. Through the channel China reopened, Iran steps back from confrontation with the United States.
   6. Answering Iran's outstretched hand, the United States and Tehran talk their dispute back down to normal relations.
   7. With interests of its own at stake in Ukraine, this time the United States steps in between Kyiv and Iran, reopening channels.
The month's story centers on the United States. Opposite it: Iran. Beside it: China, Ukraine.

────── scenario 2 of 5 ──────
The story:
   1. Pressing its declared quarrel with Iran, the United States masses forces against Tehran.
   2. Answering the United States' pressure on the record, Iran answers with counter-sanctions on Washington — reciprocity on the record, little material bite.
   3. Answering Iran's pressure on the record, the United States launches long-range strikes against Tehran: open war.
   4. China condemns the United States' war on Iran, and relations with Washington sour.
   5. With interests of its own at stake in Iran, China brokers wartime talks between the United States and Tehran.
   6. On the strength of what the story has opened, China and the United States open direct talks.
The month's story centers on the United States. Opposite it: Iran. Beside it: China.

────── scenario 3 of 5 ──────
The story:
   1. With the United States' sanctions biting, Iran lays its demands before Washington — an ultimatum on the record.
   2. With interests of its own at stake in Iran, China steps in to mediate between Tehran and the United States, reopening channels.
   3. Through the channel China reopened, Iran steps back from confrontation with the United States.
   4. With Iran's demands standing on the record, the United States concedes to Tehran's demands, buying peace at a price.
   5. Its own street restive, Ukraine imposes sanctions on Iran, biting into its economy and stoking popular discontent.
   6. With interests of its own at stake in Ukraine, this time the United States steps in between Kyiv and Iran, reopening channels.
The month's story centers on the United States. Opposite it: Iran. Beside it: China, Ukraine.

────── scenario 4 of 5 ──────
The story:
   1. With the United States' sanctions biting, Russia presses demands on Washington, souring relations.
   2. With Russia's demands standing on the record, Moscow issues open threats against the United States — relations turn hostile and channels close.
   3. With interests of its own at stake in Russia, China steps in to mediate between Moscow and the United States, reopening channels.
   4. Through the channel China reopened, the United States steps back from confrontation with Russia and lifts its sanctions.
   5. Answering the United States' outstretched hand, Russia and Washington talk their dispute back down to normal relations.
   6. Pressing its declared quarrel with the United States, Iran answers with counter-sanctions on Washington — reciprocity on the record, little material bite.
The month's story centers on the United States. Opposite it: Iran.

────── scenario 5 of 5 ──────
The story:
   1. With the United States' sanctions biting, Iran lays its demands before Washington — an ultimatum on the record.
   2. With interests of its own at stake in Iran, China steps in to mediate between Tehran and the United States, reopening channels.
   3. Through the channel China reopened, Iran steps back from confrontation with the United States.
   4. With Iran's demands standing on the record, the United States concedes to Tehran's demands, buying peace at a price.
   5. The United States condemns Iran's war on Israel, and relations with Tehran sour.
The month's story centers on the United States. Opposite it: Iran. Beside it: China.

How they differ:
  ┌──────────┬──────────────────────────────────┬──────────────────────────────────────┬────────────────────────────────────────┐
  │ Scenario │ focal_terminal_relation          │ settlement_mode                      │ third_party_entry                      │
  ├──────────┼──────────────────────────────────┼──────────────────────────────────────┼────────────────────────────────────────┤
  │ 1        │ talks(united-states, iran)       │ mediated(china, united-states, iran) │ diplomatic(china, united-states, iran) │
  │ 2        │ in-conflict(united-states, iran) │ none                                 │ diplomatic(china, united-states, iran) │
  │ 3        │ talks(united-states, iran)       │ capitulation(united-states)          │ diplomatic(china, united-states, iran) │
  │ 4        │ hostile(united-states, iran)     │ none                                 │ none                                   │
  │ 5        │ tense(united-states, iran)       │ capitulation(united-states)          │ diplomatic(china, united-states, iran) │
  └──────────┴──────────────────────────────────┴──────────────────────────────────────┴────────────────────────────────────────┘
```

Take scenario 3, six sentences long. Every one of them is a claim about
the world:

- that the **United States sanctions Iran** — a curated table says so;
- that **Iran and the US are hostile with no open channel** — 6,348 GDELT
  codings that week, mean Goldstein tone −1.83, say so;
- that **China can broker between them and nobody else can** — a PDDL
  precondition and the week's partnership verdicts say so, jointly;
- that an **ultimatum followed by a climb-down costs the ultimatum-giver
  something** — Fearon says so, and the doctrine family charges it;
- that the beat about Ukraine's restive street belongs in a story about
  Washington and Tehran — 134 protest events say so;
- and that the whole thing is worth telling *at all* — the objective
  stack says so, having compared it against everything else the window
  admits.

The rest of this tutorial is where each of those claims lives, who owns
it, and which of them the generic engine could already make before
geopolitics existed.

---

## 1. What we wanted

The brief, in one line: **turn last week's news into a realistic story of
the window — not a forecast.**

Unpacked, that is five demands:

| We wanted | Which means |
|---|---|
| News-shaped beats | One reportable event per beat, of a kind the CAMEO coders would have a number for. A beat is a week; the default five-beat window reads as a month of headlines |
| A world, not a state machine | Actions must be *possible*, but also *the kind of thing that happens*. A legal move nobody would report is not a beat |
| Causal connection | Beat 4 happens **because** of beat 1. A plot, not an anthology |
| Grounded in the record | The opening board is what the news actually reported, and how ordinary a move is comes from how often the archive reports its kind |
| No probability, ever | A scenario is *admissible* — sound against the record and the rules — and deliberately carries no likelihood. Realism is a gate; structure picks the story among the admissible |

And one constraint that shaped everything: **the engine must not know
any of this.** `polyscene` had to stay a generic scenario machine that
happens to have geopolitics as its first customer, not a geopolitics
program with a plugin API bolted on. The test is mechanical — nothing in
[`src/polyscene/`](../../src/polyscene/) may name a country, a fluent or
an action class, and the toy topic ([`examples/toy/`](../toy/) — three
firms, seven market moves) must run against the same engine unchanged.

---

## 2. The contract we had to fill

A `Topic` answers four questions, and CAMEO answers them in five files:

| Question | `Topic` member | CAMEO's answer |
|---|---|---|
| What CAN happen | `domain` | [`domain.pddl`](domain.pddl) — 60 actions abstracting the CAMEO taxonomy |
| What SHOULD happen | `encodings` | [`geopolitics.lp`](geopolitics.lp) — ~965 lines: the ladder, the driver menu, four topical charge families, the elections, the budget pools |
| What IS the case | `ground()` | [`grounder.py`](grounder.py) — GDELT in, a finished board out |
| What was OBSERVED | `facts()` | [`topic.py`](topic.py) — six families of raw integer facts |
| *(optional)* what it SOUNDS like | `scenario_class` | [`narration.py`](narration.py) — the voice |

Underneath sits a second, sharper contract: the predicate seam in
[`interface.lp`](../../src/polyscene/encodings/interface.lp). It runs in
both directions — what a topic **supplies** the engine, and what
engine-derived predicates the topic may **read back** — and it is the
real interface, the one you have to satisfy rather than the one you can
satisfy by subclassing.

```
topic → engine     agent · actionIntensity · actionSign · tie · directed ·
                   motive · capacity · stanceAt · pressureStanding ·
                   driftRate · resourceOf · gateWeight · driven · chainEdge ·
                   sustainedClass · symmetricClass · brokerSymClass · rarity ·
                   candidatePremise · premiseDriver · protagonist ·
                   antagonist · dismissedClash · inPool · poolCap

engine → topic     holds1 · holds2 · event1..4 · interacted · campaign ·
                   motiveDriven · posit · roleClash   (+ implausibility, the
                                                       shared charge bus)
```

Every one of those is declared `#defined`, which is what makes the
coupling survivable in practice: drop an engine layer and the topic's
rules that cite it go *quiet* instead of failing to ground. You can
delete `abduction.lp` from the package and CAMEO still runs — it simply
stops being allowed to assume things.

---

## 3. What CAN happen — the PDDL domain

60 actions, each tagged with the CAMEO root it abstracts. The state
space is small enough to state in full:

- **the escalation ladder**, per country pair, exactly one rung holding
  at any time: `neutral → tense → hostile → in-conflict`;
- **ties** running alongside it: symmetric `partners`, `talks`, `allied`;
  directed `sanctions`, `aid`, `mobilized`, `occupies`, `demanded`,
  `initiated`;
- **a domestic ladder** per country: `discontent → protesting (→
  repressed) → uprising → reformed`;
- **one number per country**, `economy` — a war-capability pool that
  sanctions drain, war burns, and rebuilding refills.

Three idioms carry most of the weight, and each one is a scar:

**Relations are symmetric by invariant.** Every action writes both
directions of a dyad; preconditions read one. War, thaw and tension are
mutual, and the parameter order records only who moved first.

**Action-split instead of conditional effects.** The fragment has no
conditional effects, so discrimination lives in sibling actions:
`mediate` / `mediate-conflict`, `deescalate` / `deescalate-relief`,
`lift-sanctions` / `reward-reform`, the four sanction variants. This is
why the story can say "steps back **and lifts its sanctions**; the public
mood settles" as one beat.

**Mechanics versus pricing.** What the domain cannot say, or should not
forbid, the ASP layer prices instead. `concede-demand` is not forbidden
to a country under no pressure — it costs 8 in the `coher` family. This
split is the single most important design decision in the topic: the
PDDL says what is *possible*, the encoding says what is *ordinary*, and
the difference between them is where scenarios live.

### The precondition that generated this whole run

```lisp
(:action mediate
  :parameters (?m ?s ?t - country)
  :precondition (and (hostile ?s ?t) (not (= ?s ?t))
                     (or (neutral ?m ?s) (partners ?m ?s))
                     (not (hostile ?m ?s)) (not (in-conflict ?m ?s))
                     (or (neutral ?m ?t) (partners ?m ?t))
                     (not (hostile ?m ?t)) (not (in-conflict ?m ?t))
                     (or (partners ?m ?s) (partners ?m ?t)))
  :effect (and (talks ?s ?t) (talks ?t ?s)))
```

Read it against this window's board and something falls out. The US and
Iran open **hostile with no `talks`**. Every de-escalation step in the
domain requires open channels. So *nothing* can calm the central quarrel
until somebody opens a channel — and the only way to open one under
hostility is third-party mediation. Then ask who qualifies among the six:

| Broker | With the US | With Iran | Qualifies? |
|---|---|---|---|
| China | neutral + partners | neutral + partners | **yes** |
| Russia | neutral, no partnership | neutral, no partnership | no — brokers need skin in the game |
| Ukraine | partners | *hostile* | no |
| Israel | tense | *at war* | no |

**China is the only country on the board that can broker between
Washington and Tehran** — and China duly brokers that quarrel in four of
the five scenarios (in the fifth it brokers Moscow's instead). Nobody
wrote that. It falls out of one precondition meeting one week's data.

And it works the other way too: in scenario 1 the US brokers between Kyiv
and Tehran at beat 7 — a move it was *ineligible* for at beat 1, and
became eligible for only because beat 6 negotiated its own quarrel with
Iran down to neutral. **The story unlocks its own moves.**

### One seam worth knowing about

The domain declares its numeric thresholds as named zero-arity functions
— `(war-chest)`, `(heavy-toll)`, `(sanctions-reach)` — and the grounder
substitutes their values textually before compilation
(`GdeltGrounder.DOCTRINE`). Not elegance: the upstream compiler cannot
mix two fluents on one side of a numeric comparison, so
`(>= (economy ?s) (war-chest))` will not compile while `(>= (economy ?s)
3)` will. Names live in the PDDL where they are read; values live in
Python where they are tuned. It is documented as a seam rather than hidden.

---

## 4. What IS the case — the grounder

Every cell of the board at the top of §0 — *at war*, *openly hostile*,
*trading partners*, *popular discontent*, *strong economy (10)* — was
computed here, from the week's raw event counts and a handful of curated
tables. Nothing about the opening state is authored by hand per run.

`GdeltGrounder` downloads GDELT's daily event exports for the window
(cached, so reruns are network-free), aggregates them per country pair,
and classifies each dyad with pure integer comparisons on the raw
aggregates. Here is this window, recomputed from the cache — read it
against the board above:

| dyad | events | mean tone | q4 (material conflict) | consult (04) | verdict |
|---|---:|---:|---:|---:|---|
| IRN–USA | 6,348 | −1.83 | 1,725 | 1,065 | **hostile** |
| RUS–UKR | 3,804 | −3.51 | 1,568 | 465 | **in-conflict** |
| ISR–USA | 3,561 | +0.42 | 510 | 856 | tense |
| CHN–USA | 2,245 | +0.87 | 240 | 586 | neutral |
| IRN–ISR | 1,562 | −2.61 | 489 | 246 | **in-conflict** |
| UKR–USA | 902 | +1.75 | 54 | 385 | cooperative → neutral + **partners** |
| RUS–USA | 906 | +0.96 | 91 | 282 | neutral |
| CHN–IRN | 520 | +2.31 | 27 | 150 | cooperative → neutral + **partners** |
| CHN–UKR | 55 | −2.03 | 16 | 11 | **hostile** |
| CHN–ISR | 20 | — | — | — | thin → re-read over 28 days → tense |
| IRN–UKR | 212 | +0.44 | 30 | 22 | tense → **hostile** *(floor)* |

Four judgments in that table are worth pulling out, because each is a
lesson the classifier learned the hard way:

**War needs volume, not just tone and share.** `Q4_WAR_FLOOR = 50`. A
quiet dyad can read grim and conflict-heavy purely from coverage *about
somebody else's* war — CHN–UKR at 16 material-conflict codings once
crowned two non-belligerents as being at war. Real wars run to the
hundreds: RUS–UKR shows 1,568.

**Thin dyads keep their standing.** CHN–ISR has 20 events, below
`MIN_DYAD_EVENTS = 25`, so it gets one longer look (4× the window)
before defaulting to neutral. A pair that merely went quiet this week
does not flap to neutral and back.

**"Cooperative" is not a security level.** UKR–USA and CHN–IRN both read
cooperative; that verdict folds to `neutral` on the ladder and mints a
`partners` tie instead. Friendship is an economic fact, not a security one
— and it is *earned from data*, not curated.

**Some enmity does not show up in a week's headlines.** IRN–UKR reads
`tense` on tone alone (+0.44). It is not tense: Tehran arms Russia's war
on Ukraine and Kyiv severed relations over it. That enmity lives in arms
flows and closed embassies, not in weekly coverage. `RIVAL_FLOORS` is the
editorial override — a *floor* the window verdict may never read better
than — and it is there because without it the generator once crowned
**Ukraine the honest broker of a US–Iran mediation**, which every human
reader tripped over in the first sentence.

On top of the data-derived relations, curated tables supply what the
event stream structurally cannot see: borders, alliances, standing
sanctions regimes, top-tier trade ties, dependence asymmetries, the
aggressor of record for wars that predate the window, and one number per
country:

```python
economy = max(2, round((log2(GDP$B) + 2 * log2(milex$B)) / 3.5))
# USA 10 · CHN 9 · RUS 7 · ISR 6 · UKR 5 · IRN 4
```

A 2:1 military-to-GDP log blend, so a point means "one more costly move
affordable" rather than dollars.

The domestic strand comes from the same pass. Protest events (root 14)
must reach 8 per 1,000 of the country's own event volume, and never fewer
than 10 in absolute terms:

| | protest events | total volume | per 1,000 | discontent? |
|---|---:|---:|---:|---|
| Ukraine | 134 | 7,187 | 18.6 | **yes** |
| United States | 534 | 113,723 | 4.7 | no |
| Israel | 64 | 13,327 | 4.8 | no |

The US has four times Ukraine's protest events and does not qualify —
a share test, not a count test, and the reason the board reads
"Ukraine: popular discontent" and nothing else. That single fact is what
licenses scenario 3's beat 5, where Ukraine's restive street drives a
sanctions move (`drivenBy(diversion(ukraine))` → *"Its own street
restive, …"*).

All of this is written **straight into the task's `:init`** before
compilation. The solver starts from a finished board, and solving,
validation and narration see the same world by construction.

---

## 5. What was OBSERVED — `facts()`

Beyond the board, the encodings read six families of facts, all of them
**raw integer counts**. Every piece of smoothing, blending and weighting
is the encoding's business, which keeps the Python↔ASP boundary
honest and thin:

| fact | what it carries | in this run |
|---|---|---|
| `observable/3` | which CAMEO root each action reads as in the feed | 60 facts, from `tables.py` |
| `escalationLevel/2`, `severity/2` | the ladder rung and within-root severity of each class | topic knowledge the root data cannot see |
| `observed/4` | how often each (actor, target, root) was reported | 556 facts |
| `rootRate/2` | per-root rarity, priced from the record | 15 facts |
| `driftRate/2` | the archive's net weekly ladder churn | *absent here* — no history walk |
| `motive/3` | who plays for what, at what worth | 19 facts |

### Rarity is where "ordinary" comes from

`rootRate` prices each CAMEO root against the commonest root in the
record: the top root costs 1, and every halving of observed volume costs
one more, capped at 8. This week:

```
consult (04)     1        threats of force (13f)  6
attack (19)      2        protest (14)            6
negotiate (05)   2        expel/sever (16)        6
sanctions (17)   3        force display (15)      7
```

Read that column again, because it is counter-intuitive and it is the
data talking. **Consultations are the commonest thing in the news;
massing forces is the rarest.** So in scenario 1, beat 3 — *"With the
United States' sanctions biting, Iran masses forces against
Washington"* — is charged **7** by the novelty family, the single most
expensive beat in the run, while China's mediation two beats later costs
**1**. Not because anyone graded mobilization as dramatic, but because
the archive reports it rarely.

### Motives are the stakes the closing state is judged against

19 facts, from three sources with curated winning on collision — the
board (standing wars and sanctions regimes derive their own), the
window's GKG themes (economy-heavy coverage mints a mutual partnership
stake), and a curated table for what neither can see:

```prolog
motive(russia,        occupies(russia, ukraine),        30).   % board: aggressor of record
motive(ukraine,       occupies(russia, ukraine),       -40).   % board: the defender
motive(iran,          sanctions(united-states, iran),  -15).   % board: relief
motive(united-states, reformed(iran),                   10).   % board: the regime's stated objective
motive(china,         partners(china, iran),            10).   % GKG: the week's economy coverage
motive(russia,        allied(ukraine, united-states),  -20).   % curated: keep Kyiv out of the west
```

That fourth line is why the US cannot simply hand Iran relief for
nothing: `leverage_for_nothing` charges 5 when a country lifts a
package while a stake it plays for is still unmet. The line above it is
the mirror — at −15, American sanctions are the largest single thing
Iran plays *against* this window, which is a good part of why four of
the five tellings end with Tehran at a table of some kind.

---

## 6. What SHOULD happen — `geopolitics.lp`

The engine's families are shape-shaped: *a serious move between
strangers*, *a top-rung move with no prelude*, *conciliation with no
driver*, *the same beat retold*. They are stated over the interface and
know nothing about war. What they cannot supply is **content** — and
content is what this file is.

### The interface fills (~90 lines)

The mechanical half. `agent` is `country`; `capacity` is the `economy`
fluent; `tie` is any of twelve standing relations; `stanceAt` is the
ladder rung as a number; `directed` is the (actor, target) projection of
2- and 3-argument beats; `actionIntensity`/`actionSign` come straight
from the driver's `LADDER_LEVEL` table. Two of these repay a closer look:

```prolog
% mediation and diversion are NOT actor-on-actor: the first two
% arguments are a broker and a disputant, not a source and a target
dyadExempt("mediate"). dyadExempt("mediate_conflict"). dyadExempt("divert").

% a country's economy is ITS OWN resource, so the causal chain refuses to
% let a country ground a beat on itself by spending and then re-reading it
resourceOf(variable(("economy",C)), C) :- country(C).
```

Both exist because the *generic* convention (first parameter is the
actor; a numeric read grounds a beat on whoever moved that number) is
right nine times in ten, and the tenth time it silently produces
nonsense — a mediation counted as an attack on the party you are
mediating, a beat "caused by" nothing but its own actor's spending.

### The conciliation driver menu (~120 lines, ~30 drivers)

The engine's `thaw_from_nowhere` charges any conciliatory beat with no
`driven(S,T,t)` behind it. **What counts as a reason to make peace is
irreducibly topical**, so the whole menu lives here: standing pressure,
a broker's channel, mutual exhaustion, a common foe, a trade lifeline, a
government that fell, an ally already at the table, the story's own
thread. Each driver also writes a `drivenBy` ledger entry — the same
fact that later becomes the sentence's opening clause.

Scenario 1's beat 5 fired **nine** of them at once:

```
brokered_channel(china) · under_sanctions(united-states, iran) ·
thread(iran, united-states) · strain(iran) · second_front(iran, israel) ·
told_losses(iran) · encircled(iran) · mutual_friend(china) ·
own_campaign(iran, united-states)
```

Nine reasons, one sentence: the narrator speaks the highest-ranked
*fresh* clause only, which is how the prose stays prose.

Some of those drivers carry hard-won guards. `embattled` — *"T is
fighting a war, so S can afford to warm to it"* — additionally requires
that T's enemy is not S's own friend. Unguarded, it licensed *"with
Israel's war raging, the United States extends aid to Iran"*: the driver
read the war and never asked whose side the US is on.

### Four charge families the engine cannot own

| family | pool / cap | example charge |
|---|---|---|
| `coher` | p_coher / 6 | `capitulation` (8) — conceding under no pressure; `prop_mediation` (4) — brokering between a party that never acts |
| `dynam` | p_dynam / 8 | `flip_flop` (4), `truce_broken` (6), `dangling` (5) — a coercive move nobody answers, `loaded_gun` (3) — peace made with forces still massed |
| `rational` | p_rational / 6 | `wrong_side` (6) — warming to your friend's live enemy; `upstream_aid` (7) — the minnow bankrolling the superpower |
| `doctrine` | p_doctrine / 8 | `unripe_peace` (3, Zartman), `audience_cost` (5, Fearon), `abandonment` (4, Leeds), `gunboat` (4) |

The `doctrine` family is deliberately unhoisted. Zartman's ripeness and
Fearon's audience costs are *named theories about states*; there is no
domain-independent analogue, and pretending otherwise would be false
generality. So they stay topical, entire, with the citation in the
comment.

The engine sums charges **per pool** and caps each — families never trade
off across pools, so a story cannot buy an implausible thaw with slack
left over in its repetition budget.

---

## 7. Who the story is about

Nobody named the protagonist. `geopolitics.lp` holds elections, gated by
the record:

**Protagonist** — sum every event a country appears in, either end;
nominate anyone within half of the maximum:

```
united-states  196,759  ← nominated
iran            24,490
israel          17,781
china           14,888
russia          13,037
ukraine         12,391
```

One nominee. All five scenarios center on Washington not because the
solver preferred it but because on a panel containing the United States,
the half-max gate leaves nothing to choose. Domestic events — a country
acting on itself — land on both sides of that sum, and they are 93% of
the American total against 63% of Iran's: what actually elected the
protagonist here is how much America reports on itself. (An honest
limitation, and exactly why the roadmap wants a cross-week campaign with
a cast that has no obvious hegemon in it.)

**Antagonist** — a dyad is `contested` when both ends together carry ≥40
events and *less than two-thirds* of them are cooperative:

| dyad with the US | events | cooperative | contested? |
|---|---:|---:|---|
| Iran | 6,283 | 50% | **yes** |
| Israel | 3,432 | 65.9% | **yes**, by 28 codings |
| China | 2,205 | 72% | no — momentum |
| Russia | 906 | 76% | no — momentum |
| Ukraine | 863 | 87% | no — momentum |

Israel cleared the contested bar by 28 cooperative codings out of 3,432
(it needed 2,288 and had 2,260) — the record nominated it, and the solver
still elected Iran, because the objective stack found more story there.
That is the division of labour working as designed: **the record decides
who is eligible, the story tiers decide who is cast.**

**Supporting cast** — countries with cooperative *momentum* toward the
protagonist: China, Russia, Ukraine. `geopolitics.lp` then makes every
elected supporter earn the role: a supporter that never helps, or that
moves seriously against the protagonist, makes the whole telling
infeasible. Scenario 1 elected China and Ukraine; scenario 4 elected
nobody, and its `@3` tier reads 0 — no engaged supporter, and no
answered exchange either.

---

## 8. One sentence, end to end

Scenario 1, beat 5. Five subsystems, one line of prose.

```
① PDDL         deescalate(iran, united-states) needs (hostile IRN USA)
               and (talks IRN USA). The board supplies the hostility;
               beat 4's mediation supplied the channel.

② engine       reification.lp turns occurs/2 into event2("deescalate",
               iran, united-states, 5); shapes.lp records the pair
               contact; chain.lp sees the beat read the `talks` mark
               beat 4 wrote and emits supports(4,5) → grounded, so no
               episodic charge.

③ topic        thawBeat fires. Nine thawDrivers match, so driven/3 holds
               and the engine's thaw_from_nowhere stays silent. Each
               driver also writes drivenBy(5, ·), and brokered(china,·,·,4)
               is not yet spent, so brokered_channel(china) is among them.

④ engine       realism.lp charges novelty: base_rate("deescalate") = 3,
               from rootRate("08", 3). budget.lp sums it into p_freq.

⑤ narration    TEMPLATES["deescalate"] → "{0} steps back from confrontation
               with {1}". REASON_ORDER ranks brokered-channel first and it
               has not been spoken yet, so that clause leads. The polish
               pass runs last (a no-op here; two beats later it is what
               turns the sentence's second "Ukraine" into "Kyiv").
```

Result:

> *5. Through the channel China reopened, Iran steps back from
> confrontation with the United States.*

The clause ordering is itself a scar. `told-pressure` used to rank first,
so this sentence read *"Answering the United States' pressure…"* and
**China's mediation two beats earlier went unthanked** — the story opened
a channel and then never mentioned it again. `brokered-channel` was
promoted to the top of the docket, and `brokerSpent` bookkeeping added
alongside it, so the clause can never credit a broker whose channel was
slammed shut in the meantime.

---

## 9. What the budget actually bought

The ledger prices every telling. Scenario 1's account:

| pool | spent | cap | |
|---|---:|---:|---|
| p_coher | 4 | 6 | `episodic(4)` — the mediation leans only on the opening board, not on the story |
| p_dynam | 8 | 8 | **full** — `dangling` (5): Ukraine's counter-sanction is never answered; `loaded_gun` (3): Iran's forces still massed at the close |
| p_rational | 6 | 6 | **full** — `wrong_side` (6): the US talks to Iran while Iran is at war with Israel, a US ally |
| p_freq | 20 | 20 | **full** — the mobilization alone is 7 of it |
| p_motive | 0 | 6 | every conciliatory beat found a driver |
| p_doctrine | 0 | 8 | no ultimatum evaporated, no ally abandoned |

Three of six pools saturated. This story is at the edge of what the
window admits — one more implausible beat anywhere in `dynam`,
`rational` or `novelty` and it is not tellable at all. Note also that
`p_freq` scales with the horizon (`b_freq + 2t` = 6 + 14): at horizon 5,
beat 3's rare mobilization would not have fit in the same story as
everything else. **Longer windows can afford rarer events**, which is a
statement about news, and it is one line of encoding.

And the cost vector, which is the whole objective stack in six numbers:

```
[-24, -13, -164, -13, 0, 38]
  @4   @3    @2   @1  @0  @-1
depth spine stakes+cast breadth premises implausibility
```

`@0 = 0` is the interesting one: **no premise was posited.** The
abduction layer offered four (a quiet understanding, a domestic turn, a
hidden grievance, a hardening), and parsimony rejected all of them,
because a premise-free story matched the tiers above. The machinery is
loaded and stays silent — which is what you want from an assumption
license.

---

## 10. Five stories, not one

`--spread` names the axes on which tellings must differ. Diversity is
subjective, so the axes are the analyst's to choose; this run picked the
three that map onto named questions in the literature:

| axis | the question it asks |
|---|---|
| `focal_terminal_relation` | where the central quarrel *stands* at the close — war termination's first question |
| `settlement_mode` | *how* it closed: capitulation, mediated, mutual, or not at all |
| `third_party_entry` | does it stay bilateral or internationalize, and how deep: none < diplomatic < material < combat |

What came back is the "How they differ" table at the end of §0. Here it
is again with the objective stack's own verdict on each telling added:

| # | terminal relation | settlement | third party | `@4` depth |
|---|---|---|---|---|
| 1 | `talks(us, iran)` | `mediated(china, us, iran)` | `diplomatic(china, …)` | −24 |
| 2 | `in-conflict(us, iran)` | `none` | `diplomatic(china, …)` | −21 |
| 3 | `talks(us, iran)` | `capitulation(us)` | `diplomatic(china, …)` | −16 |
| 4 | `hostile(us, iran)` | `none` | `none` | −16 |
| 5 | `tense(us, iran)` | `capitulation(us)` | `diplomatic(china, …)` | −15 |

Five genuinely different futures for the same week: a brokered
settlement, a war, two purchased peaces at different depths, and a
bilateral standoff nobody else enters. The values *name their
participants* — `mediated(china, united-states, iran)`, not `mediated` —
so the table stays readable even when the roles themselves vary between
tellings.

**How the engine gets them, and what it costs.** Each round is a full
lexicographic solve; the engine then reads the round's `behaviour/2`
fingerprint off the model, adds a constraint forbidding *exactly that
fingerprint*, and solves again. The objectives never stand down — so
every scenario is *the best story left on unseen axis values*. Which is
also why the depth column decays monotonically (−24, −21, −16, −16, −15):
diversity is bought with optimality, one round at a time, and it is paid
for in budget too, since each round gets its own allowance.

That decay is not a defect; it is the finding that shaped the design.
Every feature axis measured **constant across the strict optimal set** —
the optimum is a single point in feature space. A driver that only
enumerated optima would find no diversity at all. Difference has to be
bought.

---

## 11. What was free, and what we had to build

The point of the exercise, in one table.

**Free — the engine already had it, and geopolitics never mentions it:**

| | |
|---|---|
| the causal chain | which beat leans on which, how deep the chains run, and the `episodic` charge for starting a fresh thread |
| the contact family | `bolt` — a serious move between strangers, off any relation whatsoever |
| pacing | `ladder_jump`, `bad_faith`, `see_saw`, `drift_glut` — all stated over `stanceAt`, none knowing what a rung means |
| repetition | `stutter`, `retold`, including the direction-blind and broker-symmetric variants |
| self-interest | `kick_when_down`, `own_goal` — moving the world against your own declared stake |
| the objective stack | depth, the contest spine, stakes and cast, breadth, premise parsimony, ordinariness |
| the abduction mechanism | at-most-one posit, necessity via `@0`, the coverage floor |
| the budget schema | per-pool sums, caps, the `@-1` tiebreak |
| the whole spread loop | fingerprints, banning, `ScenarioSet`, the difference table |

**Built — because it is irreducibly about states:**

| | |
|---|---|
| the domain | 60 CAMEO-tagged actions, the ladder, the ties, the domestic strand, the doctrine constants |
| the grounder | GDELT fetch, aggregation, the verdict rules and their calibration, the curated tables, the motive layer |
| the driver menu | ~30 reasons a country might make peace |
| four charge families | `coher`, `dynam`, `rational`, `doctrine` — everything that reads a named class or a named theory |
| the elections | protagonist, antagonist and supporting cast, gated by the record |
| the premise menu | four unobservables and their rebuttals (the *mechanism* was free) |
| eight feature axes | five tonal, three analyst-facing |
| the voice | ~50 templates, ~40 reason clauses, repeat variants, metonyms, the board tables |

**Negotiated — where the generic design had to bend, or CAMEO had to:**

| friction | resolution |
|---|---|
| Beats carry up to 4 arguments (`join-war` has four) | The engine reifies `event1..event4` and keeps an **arity canary**: an action outside that schema fails loudly rather than escaping every family's judgment. Widening a domain past arity 4 means widening the schema first |
| `mediate`'s first two parameters are not (actor, target) | The topic declares `dyadExempt`, since only the topic knows which schemas break the convention |
| The planner forces exactly one action per step | The engine strips that rule at compile time and substitutes an at-most-one pacing choice, so a telling can stop early. The strip fails loudly if the upstream encoding changes shape — a silent miss would produce plausible-looking stories with the pacing layer off |
| The task vocabulary spells names with dashes; the encodings use underscores | `@q` / `@pddl` spelling bridges in `runtime.lp`, and the topic dumps every task value wrapped |
| Charges are written by the engine *and* the topic, read only by the budget | `implausibility/4` is declared on the seam itself, not in any writer |
| Numeric self-grounding: a country "caused" its own next beat by spending then re-reading its economy | The topic supplies `resourceOf/2` and the chain excludes self-inflicted numeric edges — cross-actor ones stay |
| The compiler cannot mix two fluents in one numeric comparison | Doctrine constants are named in the PDDL, valued in Python, inlined at grounding |

The score, roughly: everything about *narrative soundness* was reusable;
everything about *what states do* was not. That line held for the toy
topic too — three firms and seven market moves, filling the same four
members, judged by the same engine with nothing in `polyscene` changed.

---

## 12. Where it leaks

Told plainly, because a tutorial that only shows the good runs is an
advertisement:

- **The elections are hegemon-shaped.** On any panel containing the
  United States, the half-max news gate leaves exactly one protagonist
  nominee. The rule is defensible; its behaviour on a US-inclusive cast
  is degenerate.
- **The constants are first guesses.** The bids, the pool caps,
  flip-flop's two-beat window, the 8-per-1,000 protest floor — all hand-set.
  The principled version is calibration against the archive: recorded
  weeks must score ordinary while shuffled weeks score badly.
- **The editorial tables are load-bearing.** `RIVAL_FLOORS`,
  `WAR_AGGRESSORS` and `MOTIVES` encode judgments the event stream cannot
  make, and a wrong entry propagates straight into the prose. They are
  small, in one place, and commented as editorial — which is
  containment, not a fix.
- **One week of evidence.** The generator has lived a handful of windows.
  Cross-week behaviour — storyless weeks, budgets that always or never
  bind, elections that read wrong — is unmeasured.
- **No probability, by design.** Worth restating as a limit and not only
  as a principle: nothing here tells you which of the five scenarios is
  likelier, and nothing here could.

---

## 13. Try it, then change it

```sh
./setup.sh
venv/bin/python examples/cameo/main.py --gdelt USA CHN RUS UKR IRN ISR \
    --as-of 2026-07-26 --horizon 5 --ledger \
    --spread settlement_mode --scenarios 3
```

Three artifacts land in `sandbox/`: the story (`.md`), the account
(`.ledger.json`) and the complete logic program (`.lp`) — which is
directly runnable under `clingo` and reproduces the driver's first
telling exactly. When a story reads wrong, the ledger says what it cost
and the dump says why it was legal. (Artifacts are named
`<window>-h<horizon>`, so re-running the command at the top of this file
overwrites the very files it quotes — change the horizon, or copy them
aside first.)

Adding an action is a five-step change, and only the first of them
touches logic:

1. `domain.pddl` — the action, its CAMEO tag, preconditions and effects;
2. `tables.OBSERVABLE` — the root it reads as in the feed;
3. `tables.LADDER_LEVEL` + `tables.SEVERITY` — its rung and severity;
4. `narration.TEMPLATES` — its sentence;
5. regenerate on a real window and check the `implausibility/4` ledger
   prices it the way you meant.

Nothing in [`src/polyscene/`](../../src/polyscene/) changes. That is the
whole claim of the architecture, and the CAMEO topic is what tests it.

---

**See also** — [`README.md`](README.md) for the topic's reference
documentation and every flag; [the root `README.md`](../../README.md) for
the engine, its 13 rule groups and the objective stack;
[`examples/toy/`](../toy/) for the same contract filled by a world with
no politics in it at all.
