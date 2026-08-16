# enumeration — every admissible scenario, projected on war and alliance

The correctness question, asked exhaustively: from one fixed board, what
is the **complete set** of futures the machinery admits, when a future
is read as *who the focal country got into war with and who newly
allied with it*? One solve per class, no cherry-picking, no objective
stack — the realism families gate what may be told and nothing picks —
so the output is the engine's whole admissible space at the chosen
grain, inspectable class by class against judgment.

```sh
venv/bin/python experiments/enumeration/build.py   # board + engine -> all-scenarios.lp
venv/bin/python experiments/enumeration/run.py     # enumerate to UNSAT -> results.md
```

## The instance

Six countries — the United States, the United Kingdom, Israel, Russia,
China, Iran — on a board stated **as of 2025-12-01**, horizon 10 (a
beat is a week; a telling runs 3..10 beats under the engine's
`min_len`). The full cameo machinery runs unmodified: `domain.pddl`,
`geopolitics.lp`, and the engine's fourteen modules, compiled and
assembled by `ScenarioEngine` itself (`build.py` dumps
`engine.lp_program` verbatim as `all-scenarios.lp`).

The board comes from the cameo grounder's own validity-dated curated
tables, filtered to the as-of date — the same editorial data a
GDELT-grounded run would carry:

| layer | source | in-cast content as of 2025-12-01 |
|---|---|---|
| great powers | `MAJOR_POWERS` | USA, UK, Russia, China |
| strike reach | majors + `STRIKE_REACH` | all six (Israel and Iran are curated regional strike forces) |
| revisionist | `REVISIONIST` | Russia, Iran |
| adjacency | `ADJACENT` | Russia–China |
| alliances | `ALLIED` | USA–UK, USA–Israel |
| trade partners | `TRADE_PARTNERS` | USA–China, USA–UK, China–Russia |
| dependence | `DEPENDENT` | Russia → China (sanctions-era tilt) |
| standing sanctions | `SANCTIONS` | USA→Russia, UK→Russia, USA→Iran, UK→Iran |
| economy ladder | `GdeltGrounder.economy()` | the GDP/milex log blend, per country |

The one layer the event record normally supplies — where each pair
stands on the security ladder — is stated by hand in `build.py`
(`RUNGS`), era-correct and editorial like the tables themselves:
Israel–Iran and USA–Iran **hostile** (the June-2025 war's ceasefire),
UK–Russia **hostile**, USA–Russia, USA–China and UK–Iran **tense**,
every other pair neutral.

## "Dump the event selection"

The run supplies **no event record**: no `observed/4`, no
`focalCountry`, no `antagonistCountry`, no `driftRate`, and a flat
per-root base rate (`rootRate(R, 2)` — the frequency family then prices
a beat by the domain's severity table over an uninformed prior). The
record-gated machinery degrades by its own rules, nothing is patched:

- the **focal election** finds every country at `newsWeight` 0, so all
  six are nominees and the election picks **exactly one focal per
  scenario** — the solver's choice (`enumeration.lp` also states the
  exactly-one contract as a constraint);
- the **antagonist and supporter elections** find no nominees in an
  empty record and stay silent, so no scenario owes an opposition
  ticket or a helper's obligations;
- the record-driven thaw driver (`record_momentum`) and the drift gate
  are quiet; the premise license stays live, so a conciliatory class
  may be admissible *under a posited premise* (the projection does not
  distinguish which — enumeration asks what is tellable, not what is
  parsimonious).

## The classes

Two scenarios are the same class when they agree on the fingerprint
(`enumeration.lp`):

- `focal(C)` — the elected focal country;
- `warWith(C)` — C and the focal stood in open war (`in_conflict`,
  either direction) at some beat of the telling. No pair opens at war
  on this board, so this reads "got into war during the scenario";
- `allyOf(C)` — C **became** the focal's ally: `allied` held at some
  beat and did not hold on the opening board.

`run.py` decides the space as a **candidate matrix**: over six
countries the fingerprint has 6 × 2⁵ × 2⁵ = 6144 candidates, and each
is decided by one assumption-pinned solve — the 18 fingerprint atoms
fixed as solver assumptions, the answer SAT (with a witness telling)
or UNSAT, under `--opt-mode=ignore`. The per-candidate UNSAT verdicts
are the absence proofs, candidate by candidate. Worker processes sweep
round-robin shards on their own incremental controls; a fast
per-candidate budget plus one long retry keeps a pathological
refutation from stalling the sweep, and a candidate that outlives both
is reported **UNDECIDED** — the result is three-valued and says so,
which is the honest shape of a bounded decision procedure.

Two protocols were tried first and retired on the evidence. clasp's
native projective enumeration (`--project`) did not return within
minutes on this 2.6M-rule program. The engine's own ban-and-re-solve
loop (features.lp documents it for spreads) streamed 125 classes in an
hour and then spent three more inside the search for a 126th without
deciding it: with nothing pinned, each next class is a needle-search
over the whole story space against every accumulated ban, so the loop
is fast exactly until the space nears exhaustion — the opposite of
what a completeness claim needs. The matrix pins the needle instead:
the easy verdicts land in fractions of a second (the extremes refute
by propagation — five wars do not fit ten beats), and the hard middle
is bounded per candidate rather than unbounded at the end.

## Reading the result

`results.md` opens with the class count and a per-focal summary — which
wars and which new alignments the admissible space contains at all —
then lists every class with its witness. What the paper's correctness
argument checks against this: wars appear only along the doctrine's
reach (adjacency, strike reach, war chests), alliances only along its
alignment moves, quiet classes exist (a focal the story leaves alone is
admissible), and nothing outside the gates' reach ever shows up. The
witness beats are the receipts — every class is one concrete telling
the full family stack admitted.

Pinned versions: the engine at this commit, `aspplanners` at the
numeric-grounding commit `pyproject.toml` pins (the enumeration grounds
in seconds at horizon 10 because of it).
