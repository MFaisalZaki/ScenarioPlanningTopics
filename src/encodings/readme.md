# The outcome encoding

One file, one job: `outcome.lp` turns the raw "what could happen next?"
machine into a generator of **the single most plausible story** of the
window.

The wider pipeline:

1. **Read the news.** Real, machine-coded news events are downloaded
   from the GDELT database (see `src/gdelt_grounding.py`).
2. **Set the board.** Those events are distilled into the opening state
   of a simplified world model whose action vocabulary (threaten,
   negotiate, impose sanctions, attack, cease fire, …) is based on
   CAMEO, a standard taxonomy for coding political events.
3. **Solve.** The clingo solver fills the window — exactly one event
   per beat — subject to the rules in `outcome.lp`, and returns the
   optimal model: the most plausible sound story the world model
   admits (`src/asp_scenario_generator.py`, narrated by
   `src/scenario.py`).

`outcome.lp` contains three rule groups:

- **Pacing** — the horizon is a window, not a quota: at most one event
  per beat (the base encoding's exactly-one-action rule is filtered
  out by the driver), and a story may end before the horizon — fewer
  beats multiply fewer probabilities, so the most plausible outcome
  is often one that settles early.
- **Soundness** — the story is one causally connected plot that moves
  forward: every event after the first involves an actor already in
  the cast or reacts to a fact an earlier event created; every beat
  changes the world; no beat erases everything its predecessor did
  (reversals need an intervening beat); no beat repeats its
  predecessor, and no event is told more than twice — repetition is
  padding, not plot.
- **Plausibility** — the observed event record enters as integer
  *surprise* weights per event class per country pair (−100·log10 of
  the smoothed observed share, compiled by
  `Scenario.event_cost_facts`; the same numbers
  `Scenario.probability` multiplies, so the solver and the Python
  view agree). No single beat may be wildly against the record (the
  `surpriseMax` floor), and total surprise is **minimized** — the
  optimum is the most plausible story. An opt-in `quietCost/1` fact
  prices each beat the story leaves quiet, so stopping early is no
  longer free and busy windows extend the story (`main.py`'s
  `--quiet-cost`; the backtest sweeps it).

The file also carries a small embedded Python helper that folds
compiled action-variant names back to the names the weight table is
written against.

A fourth group, **outcome pricing** (inert without `transitionCost/3`
facts), prices every dyad's net weekly outcome — its ladder
transition, persistence included, and each symmetric tie
kept/lost/gained/none — by measured week-over-week transition
frequencies (`src/transition_stats.py`, attached via `--transitions`),
minimized above the beat-level surprise: the solver first picks the
most probable weekly outcome the world model can realize, then the
most plausible telling of it, and the reported probability becomes
the weekly outcome's.

A fifth group, **story shapes** (inert without `shape/1` facts,
main.py's `--shape`, repeatable and composable), carves which stories
are admissible and lets the objectives pick the most plausible telling
within the shape: `escalation` (tension only rises, and somewhere it
actually rose), `crisis_diplomacy` (an escalation is answered on its
own dyad — talks open there later, or the pair steps back down),
`multi_theater` (two beats whose scored pairs share no participant)
and `plot` (the story is one plot: every beat's surviving write is
part of what the week ends up changing, or feeds a later justified
beat through a causal link — the focal justification with the goal
generalized to all net changes).
A shape the encoding does not know admits no story at all rather than
silently unconstraining.

A sixth group, **focal shift**, adds the optional focal-country
question (`--focal`):
when the driver supplies a `focalCountry/1` fact, the story must leave
the focal country's relation to at least one other country changed at
the end — a security-ladder shift, or a tie (partners, talks,
sanctions, aid) gained or lost, net of reversals — and every net
relation change is `#show`n for the end-of-story report. The report
has its own gate (`reportChanges`, implied by the focal fact and also
emitted alone when the driver sets `task.report_changes` — how
`src/backtest.py` reads the end state of open-ended stories,
constraint-free). Focal
stories are also **justified**: every beat must either write part of
the answer (a surviving net focal change) or feed a later justified
beat through a causal link (its write is read as a precondition, or
it moved a resource a later beat leans on). Relevance is structural
rather than priced — a beat the record makes nearly free is still out
if nothing needs it — and the goal defines done: focal stories may
rest on any justified beat (the landmark endings apply only to the
open-ended mode), while the surprise minimum remains underneath as
the tie-breaker picking the most plausible justified telling. A
further `maximizeLadderShifts` fact (`--maximize-shifts`) adds a
higher-priority objective: shift the focal ladder with as many
countries as possible, and let the surprise minimum pick the telling
among the widest stories. Without the facts the group is inert and the
solve is unchanged.

## References

- Schrodt, P. A. (2012). *CAMEO: Conflict and Mediation Event
  Observations — Event and Actor Codebook.* Pennsylvania State
  University. — the event taxonomy the action vocabulary is modelled on.
- Leetaru, K., & Schrodt, P. A. (2013). "GDELT: Global Data on Events,
  Location, and Tone, 1979–2012." ISA Annual Convention. Data at
  <https://www.gdeltproject.org>.
- Goldstein, J. S. (1992). "A Conflict–Cooperation Scale for WEIS Events
  Data." *Journal of Conflict Resolution*, 36(2), 369–385.
- Gebser, M., Kaminski, R., Kaufmann, B., & Schaub, T. (2019).
  "Multi-shot ASP Solving with clingo." *Theory and Practice of Logic
  Programming*, 19(1), 27–82. Tooling at <https://potassco.org>.
- Abdelwahed, M. F., et al. *Behaviour Planning: A Toolkit for Diverse
  Planning.* — the diverse-planning framework this project builds on;
  the multi-scenario machinery (question election, behaviour classes,
  outlook) is parked in `.toremove-later/multi-scenario/`.
