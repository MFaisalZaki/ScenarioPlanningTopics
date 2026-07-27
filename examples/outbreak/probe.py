"""Can every charge this topic declares actually fire?

The dangerous failure mode in this architecture is not an error, it is
SILENCE — and `Topic.check()` only catches one kind of it, the citation
that names a fluent or an action wrongly. There is a second kind it
cannot see: a charge whose weight exceeds its pool's cap is not priced,
it is PROHIBITED, and a prohibition that calls itself a price is
indistinguishable from a rule that never fires. Nothing in a run reports
it, because the solver is right to find models that avoid the charge and
the ledger has nothing to say about a family that never appears.

So: for each `implausibility(Family, Reason(...), ...)` head declared in
`outbreak.lp`, force a model in which that charge appears, and ask
whether one exists.

    venv/bin/python examples/outbreak/probe.py
    venv/bin/python examples/outbreak/probe.py --horizon 12 --limit 90

UNSAT means the charge cannot fire on this board at this horizon under
these caps. That is not automatically a bug — `unforced_relief` is meant
to be near-prohibitive, and a charge may simply need a board this one
does not provide — but every UNSAT should be a decision somebody made
rather than a number nobody checked. The caps in `outbreak.lp` are
derived from this probe's findings, and the derivation is written down
beside them.

What this does NOT check: that a charge fires on the RIGHT stories. It
checks reachability, which is the property that silently disappears.
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

CLINGO = ('from clingo.script import enable_python; enable_python();'
          'from clingo.application import Application, clingo_main;'
          'import sys; clingo_main(Application(), sys.argv[1:])')


def charges(encoding):
    """Every (family, reason) this topic declares, in source order."""
    heads = re.findall(r'^\s*implausibility\((\w+),\s*(\w+)[(,]',
                       open(encoding).read(), flags=re.M)
    return list(dict.fromkeys(heads))


def program(horizon):
    """The topic's complete logic program, via the engine — the same
    text `main.py --horizon N` dumps."""
    from polyscene import ScenarioEngine
    from outbreak import OutbreakTopic
    return ScenarioEngine(OutbreakTopic(), horizon=horizon).lp_program


def probe(base, family, reason, limit):
    """SAT if some admissible story pays this charge, UNSAT if none can.

    The three `fired` rules cover reason terms of arity 1 to 3; a term of
    the wrong arity simply never matches, so the union is safe."""
    text = base + f'''
#program check(t).
fired_probe :- implausibility({family}, {reason}(_,_,_), _, _).
fired_probe :- implausibility({family}, {reason}(_,_), _, _).
fired_probe :- implausibility({family}, {reason}(_), _, _).
:- query(t), not fired_probe.
'''
    with tempfile.NamedTemporaryFile('w', suffix='.lp', delete=False) as f:
        f.write(text)
        path = f.name
    # --opt-mode=ignore, because the question is REACHABILITY: is there
    # any admissible story that pays this charge? With the objective
    # stack live the solver spends its whole allowance proving a
    # forced-rare model optimal and most probes come back undecided; with
    # it off the same probes answer in under a second. The gates still
    # apply -- the pool caps and every integrity constraint are what make
    # the answer mean something -- only the ranking is switched off.
    try:
        out = subprocess.run(
            [sys.executable, '-c', CLINGO, path, '-t', '1',
             '--opt-mode=ignore', f'--time-limit={limit}', '--quiet=2,2,2'],
            capture_output=True, text=True, timeout=limit + 90).stdout
    except subprocess.TimeoutExpired:
        return 'TIMEOUT'
    finally:
        os.unlink(path)
    if 'UNSATISFIABLE' in out:
        return 'UNSAT'
    if 'SATISFIABLE' in out:
        return 'SAT'
    return 'UNKNOWN'


def main(args):
    declared = charges(os.path.join(HERE, 'outbreak.lp'))
    print(f'{len(declared)} charges declared in outbreak.lp; '
          f'probing at horizon {args.horizon}\n')
    base = program(args.horizon)

    results = []
    for family, reason in declared:
        verdict = probe(base, family, reason, args.limit)
        results.append((family, reason, verdict))
        print(f'  {verdict:<8} {family}/{reason}', flush=True)

    reachable = [r for r in results if r[2] == 'SAT']
    unreached = [r for r in results if r[2] == 'UNSAT']
    unknown = [r for r in results if r[2] in ('TIMEOUT', 'UNKNOWN')]
    print(f'\n{len(reachable)}/{len(results)} shown reachable')
    if unknown:
        print(f'{len(unknown)} undecided in {args.limit}s '
              f'(raise --limit): ' + ', '.join(f'{f}/{r}' for f, r, _ in unknown))
    if unreached:
        print('CANNOT FIRE: ' + ', '.join(f'{f}/{r}' for f, r, _ in unreached))
    return 1 if unreached else 0


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--horizon', type=int, default=10,
                   help='beats to probe at (default 10). A charge that '
                        'needs a long prelude may only be reachable at a '
                        'longer horizon')
    p.add_argument('--limit', type=int, default=70,
                   help='seconds per charge before the answer is recorded '
                        'as undecided (default 70)')
    sys.exit(main(p.parse_args()))
