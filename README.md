# ASP approach — diverse geopolitical scenario generation

Answer Set Programming port of the
[fbi-approach](../fbi-approach) pipeline: clingo (via
[ASPPlanner](https://github.com/MFaisalZaki/ASPPlanner)) replaces the
SMT-based FBI planner as the diverse-planning engine. The GDELT
grounding, narration, and backtesting layers carry over. The live world
model is **cameo-v8** (`src/cameo-v8`): v7 plus the de-escalation
package — `demobilize`, `recover`, `lift-sanctions` — closing v7's
three ratchets (permanent mobilization, a shrink-only world economy,
immortal sanctions), so resolution futures can finally tell stand-down
/ relief / rebuilding stories. cameo-v7 stays frozen as the
fbi-approach parity reference (problem files parse against both;
`--domain` switches). Portfolio selection is spread-maximizing
(farthest-point on signature distance inside each tier's quota, the BDC
`optimise(k)` idea) instead of enumeration order — on the first
backtest window this alone took realized-move coverage from 1/6 to 4/6.

New to the project? Start with the beginner-friendly tour of the
encodings in [ENCODINGS-101.md](ENCODINGS-101.md).
بالعربية: شرح كامل لفكرة المشروع وكل ملفات التشفير في
[EXPLANATION.ar.md](EXPLANATION.ar.md).

**Status: the behaviour space runs on ASP, enumerated via `#project`.**
Phases 1–3 of [PLAN.md](PLAN.md) are implemented: numeric fluents
(merged into ASPPlanner `main`, multi-shot encoding), the behaviour
signature (`StatesStatus` + `EventArcs`), scenario shape (no-vacuous
steps, causal justification), absolute + delta severity strata, and the
plausibility layer as weak constraints — all self-contained in
`src/encodings/*.lp`. Diversity is solver-native: `#project` on the
signature atoms enumerates one model per behaviour class in a single
solve call per stratum (no forbid loop), and `class_count()` reports the
exact number of possible classes. Plans come back in the original PDDL
vocabulary and are UP-validator-checked. A full 8-future portfolio on the
6-country GDELT-grounded world takes ~9s (SMT stack: ~80s) — see
[benchmarks/RESULTS.md](benchmarks/RESULTS.md).

Realism is priced, not just narrated: `src/encodings/realism.lp` charges
war events for the diplomatic distance covered (cold-start gradient,
discounted when the GDELT signal shows the dyad already in friction),
status-quo initiators, great-power-vs-great-power deterrence, attacks on
targets under a great power's alliance shield, non-majors punching up at
great powers, wars on one's own treaty allies, wars inside a standing
aid relationship, and severed trade ties
— the economic charges probe the story's live pre-state, so mid-scenario
ties count and severed ones don't. GDELT dyad heat arrives as
`gdeltGold/3` facts injected from the grounding's statistics sidecar and
cuts both ways (warm dyads charged, frictional dyads discounted).
`plausibility.lp`'s flip-flop damping covers the domestic strand too:
protest-relapse laps are priced like relation oscillation. Generation defaults to *plausibility
tiers* instead of frontier exclusion: classes are enumerated in widening
hard-bounded cost bands around the stratum optimum (likely / possible /
tail risk — the MaxSMT per-class-optimum semantics), each returned class
is priced exactly and told by its most plausible representative, and the
briefs are stamped with the tier. `-k all` returns the projection-complete
space instead of a selection — EVERY discovered behaviour class within
the tier bands, one validated future per class, priced by its banded
witness (no extra solves). `--frontier` restores the historical optN
semantics; `--no-plausibility` gives unpriced full coverage.

GDELT grounding and narration are ported (`src/gdelt_grounding.py`,
`src/narrate.py`, `src/scenario.py`, copied verbatim from fbi-approach):
`src/generate.py --gdelt <countries>` re-grounds
`cameo-v7/problem-real.pddl` from live event data before planning, and
every run replays its futures through UP's simulator and writes analyst
briefs (headline, setting, per-event prose, landing state, watch lines)
to `src/briefs.md` plus raw records to `src/scenarios.json`.

The backtest harness is ported (`src/backtest.py`): ground at a
historical date, generate the portfolio, reground at +delta days, score
coverage/skill/indicators against what actually happened — plus a
tier-calibration column the SMT stack could not produce (which
plausibility tier was nearest to reality: the feedback loop for the
penalty weights). First sweep (2×14-day windows, June–July 2026): mean
skill +2 vs persistence, realized stratum populated 2/2, nearest future
in the *likely* tier both times. Not yet ported: the BDC parity referee.

The planning encoding is timeless (a step is the next newsworthy beat);
`src/tempo.py` adds the calendar OUTSIDE the solver: curated per-event
latency priors roll up into cumulative day windows, so briefs carry a
span ("spans ≈ week 7, weeks 3–16"), a landing window, and an expected
window on each watch-for indicator — always bands, never dates, and
never part of the behaviour signature. The expectation layer is
switchable: `--no-timeframe` keeps futures timeless everywhere (briefs,
records, watch lines), and `src/timeframe.py` is the separate reasoner
that works on a recorded `scenarios.json` after the fact — annotate
timeless records with windows (`--write`), strip them (`--strip
--write`), or answer calendar-feasibility queries over the recorded
futures (`--deadline war=21 --span-max 60`) with the same lo-bound test
the solver encoding uses, no regeneration needed. The backtest scores the priors:
each fired indicator yields a predicted-vs-realized day pair
(standing event classes that were already firing before the window are
excluded as timing noise), and quiet indicators whose window closed
count as timing misses. Sweep windows accumulate into the empirical fit
that will eventually replace the hand-set table.

Time can also CONSTRAIN generation (`src/encodings/tempo.lp`, loaded
only in temporal mode): `--deadline war=7` demands a war-opening event
within 7 days, `--span-max 30` fits the whole story inside a month, and
classes no calendar can save are pruned from the space. Because every
supported constraint is an upper bound on a prefix of the story,
feasibility is decided on each telling's lo-bound calendar — a
deterministic test, no duration choices in the search — and the most
plausible calendar of each surviving plan (closest to the typicals
under the same caps, `tempo.fit`) is stamped back for the briefs.
Timing never splits behaviour classes and never touches the strategic
cost. The mechanics answer real questions: the cold-start toy board
yields ZERO wars within a week (nobody starts mobilized, and
mobilization's floor is 7 days), while the grounded world — Russia and
Ukraine already mobilized — yields dozens.

## Run

```sh
./setup.sh                                   # venv + ASPPlanner (GitHub main) + pytest
./venv/bin/python -m pytest tests/ -q       # numerics + behaviour space
./venv/bin/python benchmarks/bench_numeric.py
./venv/bin/python src/generate.py --help    # scenario generation CLI
./venv/bin/python src/generate.py --real --portfolio --horizon 10 -k 2
./venv/bin/python src/generate.py --gdelt USA CHN RUS UKR POL BLR --portfolio
./venv/bin/python src/backtest.py --countries USA CHN RUS UKR POL BLR \
    --as-of 2026-06-23 --delta 14 --windows 2 --stride 7   # score history
```

Or from VSCode: **Run and Debug** (F5) has launch configs for the toy
world, the full 6-country portfolio, a live gdelt-grounded run, a fully
prompted custom run, and the test suite (`.vscode/launch.json`).

```python
from asp_diverse import ASPDiversePlanner    # src/ on sys.path
planner = ASPDiversePlanner(task, horizon=10, stratum='new-war')
futures = planner.plans(2)                   # [(plan, signature, cost)]
n = planner.class_count()                    # "2 of n possible futures"
```

