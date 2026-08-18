# Notes for the paper — horizon sweep, 1 Jan 2026 board

Everything below is verified against the artefacts in `results/` or by a
probe you can re-run. Each claim carries the command that produced it.
Section references are to `experiments-section.tex` in this directory.

**Status of the three tasks:** the correction and the code change are
done and verified; the ablation run (§6) was still running when these
notes were written and its table is marked PENDING.

---

## 1. What the record actually did

Ten realised weeks after the board (1 Jan – 11 Mar 2026), classified with
the generator's *own* verdict rules, by re-running `window_relations`
forward. This is containment, not accuracy: it asks whether a told future
is one the record went on to occupy.

| pair | what the record read |
|---|---|
| Russia–Ukraine | `hostile` on the board, then **`in-conflict` in each of weeks 1–3** (root-19 codings 930, 992, 644), back to `hostile` from week 4 |
| Iran–Israel | `hostile` through week 5, `tense` weeks 6–7, then **`in-conflict` in weeks 9 and 10** (root-19 rising 107 → 1867 → 2699) |
| Israel–Russia | neutral on the board, `hostile` by week 2 and again in weeks 7, 9, 10 |

Containment of each scenario's terminal focal relation:

| h | scored | realised at week h | realised by week h |
|---|---|---|---|
| 5 | 10 | 9 | 10 |
| 6 | 10 | 5 | 9 |
| 7 | 10 | 2 | 7 |
| 8 | 9 | 4 | 7 |
| 9 | 9 | 2 | 3 |
| 10 | 10 | 3 | 8 |

(h8 and h9 score 9 because one scenario each closes with no focal
relation — the protagonist is the United States.)

**The scenario that happened:** h10, scenario 10. Russia mobilises then
strikes Ukraine into open war; Israel opens an investigation and
relations with Moscow sour; mediation collapses and a second broker picks
it up. It is the only telling in all 60 with Russia as the initiating
party (the other war ending, h8 s9, reverses the roles), and it carries
the **lowest implausibility charge at its horizon, 30 against a mean of
37.1**.

---

## 2. The wars the sweep does not tell

Across all 60 scenarios there are **8 war-class beats and every one is
Russia–Ukraine**. Iran–Israel is the most worked pair in the sweep (45
coercive beats) and never reaches war; the ceiling is a covert operation,
one rung below, in 4 of 60 tellings. Iran–US gets 4 coercive beats total
and never passes `threaten` / `expel-diplomats`.

Two explanations were tested and **rejected**:

1. *The archive never taught it that Iran–Israel travels.* False — the
   13-week walk reads that pair `in-conflict` in **3 of 13** windows.
2. *The board denies the action.* False — Israel and Iran both hold
   `strike-reach`; only Russia–Ukraine and China–Russia hold the
   `adjacent` that `attack`/`skirmish` need, but `strike` was available
   on the pair at every horizon.

Probe results (each takes the dumped `.lp` as-is and forces one action):

| forced beat | h5 | h7 |
|---|---|---|
| Israel strikes Iran | **optimum, 8.0 s** | — |
| Iran strikes Israel | **optimum, 7.0 s** | — |
| US strikes Iran | **UNSAT** | **UNSAT** |
| Iran strikes US | **UNSAT** | **UNSAT** |
| Iran–US `threaten` | optimum, 8.1 s | — |
| US mobilises vs Iran | optimum, 1.8 s | — |
| Iran–US covert op | optimum, 11.6 s | — |

So the two pairs fail for **different reasons**, and the paper should keep
them apart:

- **Iran–Israel war is admissible** and merely unreached. It costs 32
  against 18–28 for the ten returned at h5, so the ordinariness tiebreak
  plus the ten-round cap never got to it. Running the enumeration to
  exhaustion would reach it.
- **Iran–US war is inadmissible.** No budget or ordering reaches it. The
  pair can reach `hostile`, either side can mobilise, either can run a
  covert op; only the war beat is refused.

---

## 3. The binding constraint: the frequency pool

Raising each pool cap in turn on the US-strikes-Iran probe isolates it —
only `b_freq` unblocks:

| raised alone to 100 | result |
|---|---|
| `b_coher`, `b_dynam`, `b_rational`, `b_motive`, `b_doctrine` | still UNSAT |
| **`b_freq`** | **optimum, 5.2 s** |

The pool is capped at `b_freq + 2h` (`geopolitics.lp`), i.e. 16 at h5,
20 at h7, 26 at h10. What the sweep actually spent against it:

| h | cap | frequency-pool spend per scenario |
|---|---|---|
| 5 | 16 | 14, 15, 16, 16, 16, 16, 16, 16, 16, 16 |
| 6 | 18 | 17, 17, 17, 17, 17, 17, 18, 18, 18, 18 |
| 7 | 20 | 19, 19, 20, 20, 20, 20, 20, 20, 20, 20 |
| 8 | 22 | 20, 21, 21, 22, 22, 22, 22, 22, 22, 22 |
| 9 | 24 | 23, 23, 23, 24, 24, 24, 24, 24, 24, 24 |
| 10 | 26 | 23, 25, 25, 26, 26, 26, 26, 26, 26, 26 |

**Not one telling has headroom; 51 of 60 sit exactly at the cap.** The
frequency pool did not merely constrain the sweep, it selected it.

### 3a. THIS IS A CORRECTION TO THE DRAFT

The earlier draft attributed the coercive → conciliatory drift with
horizon (Table 2: coercive 4.0 → 2.3, conciliatory 0.3 → 3.6, drift −0.6
→ −3.6) to the **objective stack**. That was wrong. It is the frequency
cap. Novelty charges on this board:

- coercive: `mobilize` 6, `strike` 6, `join-war` 7, `threaten` 7,
  `surrender` 8
- conciliatory: `mediate` 1, `consult` 1, `negotiate` 2

The cap grows by 2 per beat — less than the cheapest coercive beat costs.
A telling can afford roughly one coercive beat per three beats of length,
and the fraction shrinks as the horizon grows. **Conciliation at long
horizons is what the budget still buys, not what the objectives prefer.**
§"The Generated Scenarios" has been rewritten accordingly and now carries
the spend table above as `tbl:freqpool`.

### 3b. Why Iran–US specifically

The pair opens at `tense`, one rung below Iran–Israel. The only action
that climbs that rung is `threaten`, priced **7** because threats of
force (CAMEO 138x/139) are among the archive's rarest roots. Adding
`mobilize` 6 and `strike` 6 gives **19 before any other beat**, against a
ceiling of 16 at h5. Iran–Israel escapes this because it opens at
`hostile` and needs no climb: both admissible war tellings spend exactly
16, precisely at the cap.

---

## 4. The fix: price rarity on the pair, not the board

### The defect

`geopolitics.lp` priced a class purely by `rootRate`, which
`grounder._estimate` pools across every dyad (`counts[root] += n`,
discarding the pair). A threat of force between Iran and Israel was
charged the same 7 as one between China and Ukraine. The per-dyad counts
were **already** computed and already dumped as `observed/4` — the
novelty family simply never read them.

### The change

A second, more specific price. Where a topic can say how rare a class is
*on a pair*, it supplies `rarityOn(Class, A, B, W)` and the engine
charges a beat at the pair's own rate instead of the class-wide one.

| file | change |
|---|---|
| `src/polyscene/encodings/realism.lp` | `beatPair/4` (reads the acting pair off event2/3/4), `dyadPriced/2`, and the novelty charge split into dyad-priced and fallback arms |
| `src/polyscene/encodings/interface.lp` | `#defined rarityOn/4` + contract docs |
| `topics/cameo/geopolitics.lp` | `#const dyad_rarity = 0` and the `rarityOn` rules, skipping `dyadExempt` classes |
| `topics/cameo/grounder.py` | `_estimate` now also pools per-dyad counts; `ground()` prices them into `task.dyad_freq_record` |
| `topics/cameo/topic.py` | dumps `rootRateOn/4` |
| `topics/cameo/main.py` | new `--const NAME=VALUE` (repeatable) so ablations are a flag, not an edit |

**Backwards compatibility, verified.** `dyad_rarity=0` is the default,
`rarityOn` is then empty, `dyadPriced` is empty, and the novelty rules
reduce exactly to the originals. Checked empirically by pinning the
shipped h5 scenario 1 (mobilise, three sanctions packages, Russia
mediating) in both programs and comparing the full cost vector:

| program | cost vector |
|---|---|
| shipped `results/2026-01-01-h5.lp` | `-15 -17 -94 -9 0 27` |
| new program, default | `-15 -17 -94 -9 0 27` ← identical |
| new program, `-c dyad_rarity=1` | `-15 -17 -94 -9 0 20` |

The first matches the shipped ledger's recorded cost for that scenario.
Under the new pricing only the last component (the ordinariness
tiebreak) moves, from 27 to 20, and the five story tiers above it are
untouched — which is what "a cheaper price for the same story" should
look like. Every number in §1–3 therefore still holds. The mechanism is
generic: a topic that defines no `rarityOn` is charged exactly as before.

### Two things that had to be right

Both were found by getting them wrong first, and both are worth a
sentence in the paper because they are the non-obvious part:

1. **Arity.** Keying only on 2-arg beats changes nothing, because the
   classes that carry a story into war — `strike`, `impose-sanctions`,
   `covert-op`, `back-ally`, `arm-ally`, `join-war` — are 3- and 4-arg
   and all fell back to board-wide pricing. The engine now reads the
   acting pair off the front of a beat of any arity.
2. **Normalisation.** Normalising against the pair's own busiest class
   makes things *worse*: Iran–Israel's record is dominated by
   consultation, so every other class reads as rare and `mobilize` went
   from 6 to 8. Measured on the same query, that version cost **46**
   versus 42 under the shipped pricing. The shipped fix normalises
   against **what the board's own split of classes predicts for a dyad
   of that size**: a class the pair runs at or above its expected share
   costs 1, every halving below costs one more, capped at 8.

Resulting weights (13-week walk, board-wide → per pair):

| root | board | Iran–Israel | Iran–US | Russia–Ukraine | China–Israel |
|---|---|---|---|---|---|
| 19 war | 3 | 1 | 1 | 1 | 3 |
| 15 mobilise | 7 | 2 | 3 | 1 | 1 |
| 13f threat | 6 | 1 | 1 | 1 | — |

### The result

Requiring the US to enter an Iran–Israel war:

| pricing | h7, shipped caps |
|---|---|
| board-wide (default) | **UNSAT** |
| dyad-relative (`-c dyad_rarity=1`) | **proven optimum, 42 s** |

The telling, spending exactly 20 against the cap of 20, with every other
family at zero:

```
1. Israel mobilises against Iran            (2)
2. Iran imposes sanctions on Israel         (2)
3. Israel strikes Iran — open war           (4)
4. The United States backs Israel           (3)
5. The United States mobilises against Iran (3)
6. Iran mounts a covert op on the US        (1)
7. The United States joins the war          (5)
```

That is the escalation the record produced, generated with **no budget
relaxed**. For contrast, the same query under board-wide pricing needs
`b_freq` raised from 6 to ≥ 28 (the telling it then finds spends 42).

Note it is UNSAT at h5 under *any* budget — the chain needs seven beats.
So this needs `--horizon 7` or longer regardless of pricing.

---

## 5. Reproducing

```sh
# the sweep as published (unchanged, default pricing)
sh experiments/horizon-sweep-2026/run.sh

# the dyad-relative arm
./venv/bin/python topics/cameo/main.py --gdelt USA ISR IRN RUS CHN UKR \
    --as-of 2026-01-01 --history-weeks 13 --horizon 7 \
    --spread protagonist focal_terminal_relation antagonist third_party_entry \
    --scenarios 10 --budget 300 --ledger --const dyad_rarity=1

# any probe: take the dumped program, append a forcing constraint
#   #program step(t).
#   probeHit(t) :- occurs(action(("join_war",constant("united_states"),
#                    constant("iran"),constant("israel"),constant("iran_pop"))),t).
#   #program check(t).
#   :- query(t), #count{ TT : probeHit(TT) } = 0.
# then: clingo <file>.lp   (add -c dyad_rarity=1 for the new pricing)
```

Two gotchas that cost time and are worth knowing:

- `--opt-mode=ignore` **breaks** the encoding's own solve loop (the
  `#script main`); every probe must run with the full objective stack.
- macOS has no `timeout(1)`; use a background `kill` wrapper or install
  coreutils. Several probes silently reported nothing because of this.

---

## 6. Ablation: does the fix flatten the conciliatory drift? — PENDING

Control (board-wide) vs `dyad_rarity=1`, same spread, same budget (60 s,
smaller than the paper sweep's 300 s, so read the arms against each other
and **not** against Table 2), horizons 5, 7, 10.

Script: `experiments/horizon-sweep-2026/ablation.sh`, results land in
`results/ablation/`. Re-run with `sh experiments/horizon-sweep-2026/ablation.sh`
(or `BUDGET=300 sh …` to match the paper sweep). Expect roughly 12
minutes per arm-horizon at the default 60 s budget, so about 75 minutes
for the six runs.

| h | arm | coercive | conciliatory | drift | in-conflict endings |
|---|---|---|---|---|---|
| | | _to be filled_ | | | |

**Prediction to test:** if the diagnosis in §3a is right, the
dyad-relative arm should hold more coercive beats at h10 and should be
able to end `in-conflict` on pairs other than Russia–Ukraine.

---

## 7. Still open

- **Iran–US at h8–h10.** Shown UNSAT at h5 and h7 only. The cap rises to
  22–26 there, so the claim should either be qualified to those horizons
  or the probes extended.
- **Hardware.** The setup paragraph carries a bracketed placeholder; the
  logs only show a server path (`/home/ma342/exp-run`).
- **The `\horizon` macro** is used ~30 times in the section and needs
  defining, or replacing with `h`.
- **Whether the new pricing is right, not merely enabling.** It admits
  the future the record produced, which is evidence but not validation.
  The honest framing is that it removes a *known* distortion (a class's
  rarity being read off the wrong denominator), not that it is calibrated.
