# The v3 re-run against the shipped v2 artifacts

Generated from the two ledgers (results/
vs ../horizon-sweep-2026-v2/results/). Every number below is anytime:
no 300s round proved its optimum on either machine, so ranks below the
top compare solver paths and hardware as much as engines -- the
equal-by-proof claims live in tests/test_foresight.py. What the sweep
replicates:

**Every horizon found its full 20 scenarios, every fingerprint
distinct on the four spread axes, and the depth tier of the best
telling -- the top of the objective stack -- is identical at all six
horizons** (-15 / -21 / -28 / -36 / -45 / -45).

## The best telling, per horizon

| horizon | v2 shipped best | v3 re-run best | verdict |
|---|---|---|---|
| h5 | `[-15, -17, -94, -9, 0, 27]` | `[-15, -17, -94, -9, 0, 27]` | equal, whole vector |
| h6 | `[-21, -17, -94, -13, 0, 28]` | `[-21, -17, -112, -14, 0, 24]` | v3 incumbent ahead |
| h7 | `[-28, -19, -94, -12, 0, 29]` | `[-28, -17, -94, -15, 0, 29]` | v2 incumbent ahead |
| h8 | `[-36, -18, -94, -15, 0, 30]` | `[-36, -11, -94, -15, 0, 29]` | v2 incumbent ahead |
| h9 | `[-45, -2, -109, -17, 0, 41]` | `[-45, -10, -94, -13, 0, 34]` | v3 incumbent ahead |
| h10 | `[-45, -3, -110, -18, 0, 41]` | `[-45, -4, -94, -12, 0, 42]` | v3 incumbent ahead |

At h5 the re-run reproduces the shipped best cost-for-cost. Where the
verdicts differ either way, the gap sits in the engagement/outcome
tiers of unproven incumbents -- anytime variance, not semantics.

## Fingerprint overlap (4-axis scenario identities)

| horizon | v3 scenarios | shared with v2 | distinct across both runs |
|---|---|---|---|
| h5 | 20 | 15 | 24 |
| h6 | 20 | 14 | 26 |
| h7 | 20 | 7 | 33 |
| h8 | 20 | 4 | 36 |
| h9 | 20 | 7 | 33 |
| h10 | 20 | 2 | 38 |

Overlap falls with the horizon: the space of distinct-fingerprint
stories widens, and two anytime enumerations with different ban orders
walk it differently. (h5/h6/h7 identities here read the pre-fix
collapsed ledgers -- see the README's format note.)

## What v3 adds to the same run (read-outs, no behavior change)

| horizon | arc values seen across the 20 | tellings whose every beat is a signpost |
|---|---|---|
| h5 | deescalating, steady | 20/20 |
| h6 | deescalating, steady | 20/20 |
| h7 | churning, deescalating, steady | 16/20 |
| h8 | churning, deescalating, escalating, steady | 13/20 |
| h9 | churning, deescalating, escalating | 9/20 |
| h10 | churning, deescalating, escalating | 7/20 |

The signpost column is a finding in itself: the objective stack's
depth tier makes winning tellings fully causally chained, so in an
UNANCHORED run the whole story tends to be its own watch-list. The
instrument earns its keep under an anchor, where the chain is cut to
the beats the anchored future actually stands on (the backcast probes
in tests/test_foresight.py show the mediation beat falling OFF the
watch-list).
