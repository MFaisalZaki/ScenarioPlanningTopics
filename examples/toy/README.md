# The toy topic — competitive product launches

Three firms, seven market moves, one intensity ladder. A world with
nothing whatever to do with geopolitics, which is the entire point: the
same engine that judges a war judges a price war, with nothing in
`polyscene` changed.

Runs in seconds, needs no network and no cache.

```sh
python examples/toy/main.py
python examples/toy/main.py --horizon 8 --protagonist hooli
```

## The world

| | |
|---|---|
| principals | three firms — `acme` (share 6), `globex` (5), `hooli` (2) |
| ladder | `feud → pricewar`, mutually exclusive rungs |
| coercive moves | `poach` (L1) · `undercut`, `smear` (L2) · `price_war` (L3) · `takeover` (L4) |
| conciliatory moves | `co_market`, `partner` |
| resource | market share — the engine's `capacity`, what `kick_when_down` reads |
| opening board | `acme` and `globex` are established rivals; `hooli` is a newcomer, a stranger to both |

## The files, against the `Topic` contract

| `Topic` member | here |
|---|---|
| `domain` | `domain.pddl` — the seven moves, their preconditions and effects |
| `encodings` | `toy-launch.lp` — the interface fills, the budget pools, and a three-clause conciliation driver menu |
| `ground()` | `topic.py` — the board, written by hand into the task's init state |
| `facts()` | `topic.py` — the stake table and the role questions |
| `scenario_class` | `narration.py` — seven sentences and a share table |

`toy-launch.lp` is 96 lines and `narration.py` is 90. Compare
[`examples/cameo/`](../cameo/), which fills the *same* four members with
a 1000-line PDDL domain, a 1000-line topic encoding, a GDELT grounder
and 50-odd narration templates. Both are topics; the engine cannot tell
them apart.

## What it is built to provoke

Two of the moves exist to make the engine's families fire, so you can
watch them work:

- **`takeover` has no relational precondition**, so it can be launched
  cold from a standing peace — the engine's `ladder_jump` must price it.
- **`undercut` and `smear` are repeatable and non-vacuous**, so the same
  move twice running is a genuine beat — the engine's `stutter` must
  price it.

And the conciliation gate: `hooli` is a stranger to both incumbents, so a
`co_market` between `hooli` and either one rests on no standing relation.
Unless the mover is small enough to need the alliance (the driver menu's
second clause), the engine's `thaw_from_nowhere` fires.

Run with `--ledger` and read `sandbox/toy-h5.ledger.json` to see exactly
which families were charged and what each cost.

## `standalone/` — the same world, without Python

`standalone/toy-task.lp` hand-writes the reification the PDDL compiler
would otherwise emit (`action`, `precondition`, `postcondition`,
`numEffect`, `initialState`), and `standalone/toy-roles.lp` names the
roles. Together with `toy-launch.lp`, the engine's `encodings/*.lp` and
the planner's own `sequential-horizon.lp` (from `aspplanners`, which
supplies `holds/3` and the precondition checks) they solve under plain
`clingo` — no Python, no PDDL parse, no planner process — which is
useful for reading the engine's ground program directly.

```sh
clingo src/polyscene/encodings/*.lp \
       venv/lib/python*/site-packages/aspplanners/plasp/encodings/sequential-horizon.lp \
       examples/toy/toy-launch.lp examples/toy/standalone/*.lp
```

They are **not** loaded by `ToyTopic`, which builds the same world from
`domain.pddl` instead. The two paths agree: both reach the optimum
`[-7, -9, -19, -3, 21]`. (The standalone keeps the planner's
exactly-one-action rule, which the driver strips in favour of the
engine's at-most-one pacing choice; here the winning telling fills all
five beats either way, so the two paths land on the same story.)
