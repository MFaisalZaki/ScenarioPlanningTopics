#!/usr/bin/env python3
"""Re-run the cameo board with the behaviour space the comparison is
measured on — the controlled version of the diversity question.

The first comparison scored polyscene on `coercive_beats` x
`conciliatory_beats` while the shipped run had been asked to spread on
four symbolic axes. That confounds two different things: WHICH space
counts as different (the behaviour space), and WHAT counts as different
within it (non-repetition against maximin separation). This driver
fixes the first so the second can be seen on its own.

    python respread.py --axes coercive_beats,conciliatory_beats --k 4
    python respread.py --axes coercive_beats,conciliatory_beats --k 4 --bins 2

`--bins W` is the second question, and it needs no change to the ban.
polyscene forbids a repeated behaviour vector; epsilon-NSGA-II keeps one
solution per epsilon-box. Those are the same mechanism at different
resolutions — so coarsening the behaviour space into boxes of width W
turns non-repetition INTO separation, declaratively, with two derived
axes and no new constraint:

    featureAxis(coercive_bin).
    feature(coercive_bin, N/W) :- feature(coercive_beats, N).

Banning a bin forbids everything in it, which is exactly what an
epsilon-archive does when it keeps one solution per box.

Reads the shipped v2 dump through `horizon-sweep-2026-v3/rerun.py` and
writes here; it never touches that experiment's own results.
"""

import argparse
import json
import sys
import time
from datetime import date
from pathlib import Path

import clingo
import clingo.script

clingo.script.enable_python()

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(REPO / 'experiments' / 'horizon-sweep-2026-v3'))

from rerun import STAMP, digest, program   # noqa: E402


def binned(text, axes, width):
    """The behaviour space coarsened into boxes of width `width`.

    The axis facts go in ahead of everything, because
    `features.lp` declares `#external spreadAxis(A) : featureAxis(A)` and
    an axis that is not a fact by then is not a raisable external. The
    derived values go in `check(t)`, where every whole-story feature
    lives.
    """
    names = [f'{a}_bin' for a in axes]
    head = '\n'.join(f'featureAxis({n}).' for n in names)
    body = '\n'.join(f'feature({n}, N/{width}) :- feature({a}, N).'
                     for a, n in zip(axes, names))
    return f'{head}\n\n{text}\n\n#program check(t).\n{body}\n', names


def run(horizon, k, budget, axes, width, tag):
    text = program(horizon)
    spread = list(axes)
    if width > 1:
        text, spread = binned(text, axes, width)

    ctl = clingo.Control(['-t', '1', '--opt-strategy=bb,lin'])
    ctl.add('base', [], text)
    parts = ([('base', [])]
             + [('step', [clingo.Number(t)]) for t in range(1, horizon + 1)]
             + [('check', [clingo.Number(horizon)])])
    t0 = time.time()
    ctl.ground(parts)
    print(f'[{tag}] grounded in {time.time() - t0:.1f}s', flush=True)

    declared = {str(sa.symbol.arguments[0])
                for sa in ctl.symbolic_atoms.by_signature('spreadAxis', 1)}
    missing = set(spread) - declared
    assert not missing, f'axes not declared by the program: {missing}'
    for a in spread:
        ctl.assign_external(
            clingo.Function('spreadAxis', [clingo.parse_term(a)]), True)
    ctl.assign_external(clingo.Function('query', [clingo.Number(horizon)]), True)

    found = []
    while len(found) < k:
        best = {}
        t0 = time.time()

        def collect(model):
            best['cost'] = list(model.cost)
            best['syms'] = list(model.symbols(shown=True))

        with ctl.solve(on_model=collect, async_=True) as handle:
            proven = handle.wait(budget)
            if not proven:
                handle.cancel()
        seconds = time.time() - t0
        if not best:
            print(f'[{tag}] round {len(found)+1}: empty after {seconds:.0f}s — '
                  + ('axes exhausted (proof)' if proven
                     else 'budget ran out before a first model'), flush=True)
            break

        rec = digest(best['syms'], best['cost'], proven, seconds, len(found) + 1)
        found.append(rec)
        print(f"[{tag}] scenario {len(found)}/{k}: cost={rec['cost']} "
              f"proven={proven} {seconds:.0f}s behaviour={rec['behaviour']}",
              flush=True)

        ban = [s for s in best['syms'] if s.match('behaviour', 2)]
        if not ban:
            break
        with ctl.backend() as backend:
            backend.add_rule([], [backend.add_atom(s) for s in ban])

    ordered = sorted(found, key=lambda r: r['cost'])
    all_axes = sorted({a for r in ordered for a in r['features']})
    features = {a: [r['features'].get(a) for r in ordered]
                for a in spread + [x for x in all_axes if x not in spread]}
    ledger = {'engine': 'encodings-v3',
              'board': f'horizon-sweep-2026-v2/results/{STAMP}-h{horizon}.lp',
              'run': date.today().isoformat(),
              'budget_per_scenario': budget, 'k': k, 'horizon': horizon,
              'spread': spread, 'bin_width': width,
              'varying': [a for a, vs in features.items()
                          if len({str(v) for v in vs}) > 1],
              'features': features, 'scenarios': ordered}
    out = HERE / f'respread-h{horizon}-{tag}.ledger.json'
    out.write_text(json.dumps(ledger, indent=1))
    print(f'[{tag}] {len(found)} scenario(s) -> {out.name}', flush=True)
    return ledger


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--horizon', type=int, default=7)
    ap.add_argument('--k', type=int, default=4)
    ap.add_argument('--budget', type=float, default=300.0)
    ap.add_argument('--axes', default='coercive_beats,conciliatory_beats')
    ap.add_argument('--bins', type=int, default=1,
                    help='behaviour-box width; 1 is the plain fingerprint')
    ap.add_argument('--tag', default=None)
    args = ap.parse_args(argv)
    axes = tuple(a.strip() for a in args.axes.split(','))
    tag = args.tag or ('-'.join(a[:4] for a in axes)
                       + (f'-bin{args.bins}' if args.bins > 1 else ''))
    run(args.horizon, args.k, args.budget, axes, args.bins, tag)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
