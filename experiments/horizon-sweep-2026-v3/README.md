# horizon-sweep-2026, re-run on encodings-v3

The `../horizon-sweep-2026-v2` experiment repeated with the engine
layer swapped for **encodings-v3** (v2 plus the foresight instruments
borrowed from CSF's *Thinking About Tomorrow* — see
`src/polyscene/encodings-v3/README.md`). Everything else is the
original experiment: the 2026-01-01 six-power board with 13 weeks of
GDELT history behind the data-derived rates, up to **20 scenarios per
horizon** distinct on the four paper axes (`protagonist`,
`focal_terminal_relation`, `antagonist`, `third_party_entry`), 300
seconds of solving per scenario, `bb,lin`, one thread.

Two deliberate methodology choices:

1. **The board is the shipped dump's, not a re-grounding.** Each
   horizon's compiled task facts and driver facts are read out of
   `../horizon-sweep-2026-v2/results/2026-01-01-hH.lp`, so the world is
   bit-identical to the one the original artifacts were produced from —
   no network, no GDELT-revision drift, and any difference between the
   two runs is attributable to the engine layer (or to hardware, see
   below), never to the data. This is the same section-swap methodology
   the v2 README used to verify v2 against the v1 artifacts.

2. **Nothing from the foresight layer is declared.** No anchors, no
   pins, knobs at their defaults — this is the default-behavior arm, on
   v3's standing claim that with nothing declared it tells the same
   stories v2 does. What v3 adds anyway, for free, is read-out: every
   scenario's ledger and story now carry its **signposts** (the beats
   the close depends on) and the **arc** axis rides in the feature
   vector.

`rerun.py` mirrors `ScenarioEngine.outcome()`'s protocol exactly: one
grounding, the spread axes raised as externals, then ban-and-re-solve
rounds — each round a full lexicographic solve with its own budget, its
anytime incumbent kept (`optimality_proven` records whether the round
finished in time), its `behaviour/2` fingerprint forbidden through the
backend.

Per horizon H, `results/` holds the original trio plus the log:

    2026-01-01-hH.lp           the complete re-sectioned program,
                               directly runnable standalone
    2026-01-01-hH.ledger.json  the machine-readable account
                               (ScenarioSet.ledger()'s shape, plus
                               round / seconds / signposts per scenario)
    2026-01-01-hH.md           the scenarios and how they differ
    hH.rerun.log               the run's own progress log

Reading a comparison against the v2 artifacts, keep the one caveat in
mind: **budgets are wall-clock**, so on a slower machine an expired
round keeps a weaker anytime incumbent than the same round kept on the
original hardware. Cost vectors therefore compare across runs only
loosely; what compares exactly is the distinctness contract (every
fingerprint distinct on the spread axes) and everything the proofs
settle.

    sh run.sh                       # all horizons, serial
    HORIZONS="5" sh run.sh          # one horizon
    BUDGET=900 sh run.sh            # a bigger machine

One format note: the h5–h7 ledgers were produced before a reporting
fix — a multi-valued spread axis (a telling with two antagonists)
collapses to one value in their `behaviour`/`features` maps, though the
full set is in each scenario's `antagonists` field and the ban always
used the full atom set (h5's rank-3/rank-19 pair, distinct only in the
second antagonist, is the one place it shows). From h8 on, plural axes
are kept as sorted lists.
