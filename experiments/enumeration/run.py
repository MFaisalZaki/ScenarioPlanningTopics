"""Decide every candidate scenario class of all-scenarios.lp and write
results.md.

A class is a fingerprint: which country is focal, the exact set that
got into war with it, the exact set that newly allied with it. Over six
countries that is 6 x 2^5 x 2^5 = 6144 candidates, and each one is
decided by ONE assumption-pinned solve: the 18 fingerprint atoms are
fixed as solver assumptions (focal true for the candidate's country and
false for the rest, warWith/allyOf true on the candidate's sets and
false off them), and the solver answers SAT -- with a witness telling
-- or UNSAT, under --opt-mode=ignore semantics (the realism families
gate, nothing picks). The per-candidate UNSAT answers ARE the
completeness proof, candidate by candidate. Worker processes each
ground their own copy of the program and sweep a round-robin shard on
one incremental control (learnts carry across a shard's solves); a
fast per-candidate budget keeps a pathological refutation from
stalling the sweep, the fast pass's leftovers are retried once at a
long budget, and anything still open is reported UNDECIDED rather
than guessed.

(The first protocol here was the engine's ban-and-re-solve loop run to
exhaustion. It found 125 classes in an hour and then spent three hours
inside the search for a 126th without deciding it: with nothing pinned,
each new class is a needle-search over the whole story space against
every accumulated ban. The candidate matrix replaces it: the same
question, decided one pinned fingerprint at a time.)

    venv/bin/python experiments/enumeration/run.py                # full matrix
    venv/bin/python experiments/enumeration/run.py --budget 60    # per-candidate seconds
    venv/bin/python experiments/enumeration/run.py --limit 40     # probe: first N candidates
"""

import argparse
import itertools
import json
import multiprocessing as mp
import os
import re
import time
from datetime import date

from clingo.script import enable_python
enable_python()
from clingo import Control, Function, Number, String  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAM = os.path.join(HERE, 'all-scenarios.lp')
HORIZON = 10

#: task-vocabulary spellings, as the compiled facts carry them
CAST = ['united_states', 'united_kingdom', 'israel', 'russia', 'china', 'iran']


def const(name):
    return Function('constant', [String(name)])


def pretty(name_or_sym):
    s = str(name_or_sym)
    m = re.match(r'constant\("([^"]+)"\)', s)
    return (m.group(1) if m else s).replace('_', '-')


def beats(model_syms):
    """occurs atoms -> numbered, readable beats."""
    rows = []
    for s in model_syms:
        if s.name == 'occurs' and len(s.arguments) == 2:
            action, t = s.arguments
            inner = action.arguments[0]
            name = inner.arguments[0].string
            args = [pretty(a) for a in inner.arguments[1:]]
            rows.append((t.number, f"{name.replace('_', '-')}({', '.join(args)})"))
    return [f"{t}. {b}" for t, b in sorted(rows)]


def all_candidates():
    """Every candidate fingerprint, easy shapes first (small war/ally
    sets), so each worker's learnts build up on cheap solves."""
    cs = []
    for focal in CAST:
        others = [c for c in CAST if c != focal]
        for w in range(len(others) + 1):
            for wars in itertools.combinations(others, w):
                for a in range(len(others) + 1):
                    for allies in itertools.combinations(others, a):
                        cs.append((focal, wars, allies))
    cs.sort(key=lambda c: (len(c[1]) + len(c[2]), c))
    return cs


def decide(ctl, focal, wars, allies, budget):
    """One assumption-pinned solve: 'sat' + witness / 'unsat' / None."""
    assumptions = []
    for c in CAST:
        assumptions.append((Function('focal', [const(c)]), c == focal))
        assumptions.append((Function('warWith', [const(c)]), c in wars))
        assumptions.append((Function('allyOf', [const(c)]), c in allies))
    found = None

    def collect(model):
        nonlocal found
        found = list(model.symbols(shown=True))

    with ctl.solve(assumptions=assumptions, on_model=collect,
                   async_=True) as handle:
        if not handle.wait(budget):
            handle.cancel()
            return None, None
        result = handle.get()
    return ('sat', found) if result.satisfiable else ('unsat', None)


def worker(idx, shard, budget, budget2, out):
    """Ground one control, decide a shard: a fast pass at `budget`
    seconds per candidate, then the shard's undecided retried once at
    `budget2`. Results land in `out` as one JSON file per worker."""
    t0 = time.time()
    ctl = Control(['-t', '1', '--opt-mode=ignore'])
    ctl.load(PROGRAM)
    parts = [('base', []), ('check', [Number(HORIZON)])] + \
            [('step', [Number(t)]) for t in range(1, HORIZON + 1)]
    ctl.ground(parts)
    ctl.assign_external(Function('query', [Number(HORIZON)]), True)
    print(f'[w{idx}] grounded in {time.time() - t0:.0f}s', flush=True)

    sat, unsat, undecided = [], [], []
    for i, cand in enumerate(shard, 1):
        verdict, witness = decide(ctl, *cand, budget)
        if verdict == 'sat':
            sat.append((cand, beats(witness)))
        elif verdict == 'unsat':
            unsat.append(cand)
        else:
            undecided.append(cand)
        if i % 100 == 0:
            print(f'[w{idx}] {i}/{len(shard)}: {len(sat)} classes, '
                  f'{len(unsat)} refuted, {len(undecided)} pending, '
                  f'{time.time() - t0:.0f}s', flush=True)
            with open(out, 'w') as fh:   # checkpoint: a killed run keeps its progress
                json.dump({'sat': sat, 'unsat': unsat,
                           'undecided': undecided + shard[i:]}, fh)
    retry, undecided = undecided, []
    for cand in retry:
        verdict, witness = decide(ctl, *cand, budget2)
        if verdict == 'sat':
            sat.append((cand, beats(witness)))
        elif verdict == 'unsat':
            unsat.append(cand)
        else:
            undecided.append(cand)
    with open(out, 'w') as fh:
        json.dump({'sat': sat, 'unsat': unsat, 'undecided': undecided}, fh)
    print(f'[w{idx}] done: {len(sat)} classes, {len(unsat)} refuted, '
          f'{len(undecided)} undecided, {time.time() - t0:.0f}s', flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--budget', type=float, default=5.0,
                    help='fast-pass seconds per candidate')
    ap.add_argument('--budget2', type=float, default=300.0,
                    help='retry seconds for the fast pass\'s undecided')
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--limit', type=int, default=0,
                    help='decide only the first N candidates (0 = all)')
    args = ap.parse_args()

    t0 = time.time()
    candidates = all_candidates()
    if args.limit:
        candidates = candidates[:args.limit]

    # round-robin shards, so every worker sees the easy-first profile
    shards = [candidates[i::args.workers] for i in range(args.workers)]
    outs = [os.path.join(HERE, f'.worker-{i}.json') for i in range(args.workers)]
    procs = [mp.Process(target=worker, args=(i, shards[i], args.budget,
                                             args.budget2, outs[i]))
             for i in range(args.workers)]
    for p in procs:
        p.start()
    for p in procs:
        p.join()

    sat, unsat, undecided = [], [], []
    for out in outs:
        with open(out) as fh:
            part = json.load(fh)
        for (focal, wars, allies), witness_beats in part['sat']:
            sat.append({'focal': pretty(focal),
                        'war': sorted(map(pretty, wars)),
                        'ally': sorted(map(pretty, allies)),
                        'beats': witness_beats})
        unsat += [tuple(c) for c in part['unsat']]
        undecided += [tuple(c) for c in part['undecided']]
        os.remove(out)

    elapsed = time.time() - t0
    write_md(sat, unsat, undecided, len(candidates), elapsed, args)
    with open(os.path.join(HERE, 'classes.json'), 'w') as fh:
        json.dump({'as_of': '2025-12-01', 'horizon': HORIZON,
                   'candidates': len(candidates), 'budget_s': args.budget,
                   'classes': sat,
                   'undecided': [{'focal': pretty(f),
                                  'war': sorted(map(pretty, w)),
                                  'ally': sorted(map(pretty, a))}
                                 for f, w, a in undecided]}, fh, indent=1)
    print(f'{len(sat)} classes, {len(unsat)} refuted, '
          f'{len(undecided)} undecided, {elapsed:.0f}s')


def write_md(sat, unsat, undecided, n_candidates, elapsed, args):
    by_focal = {}
    for c in sat:
        by_focal.setdefault(c['focal'], []).append(c)

    L = []
    L.append('# All admissible scenario classes — cameo, 2025-12-01, horizon 10\n')
    verdict = ('every one of the remaining candidates is REFUTED — the class '
               'list is complete' if not undecided and not args.limit else
               f'{len(undecided)} candidates UNDECIDED at the '
               f'{args.budget:.0f}s budget' +
               (' — PROBE RUN, not the full matrix' if args.limit else ''))
    L.append(f'Generated by `run.py` on {date.today().isoformat()}: '
             f'{n_candidates} candidate fingerprints decided one '
             f'assumption-pinned solve each (single thread, objectives '
             f'ignored) in {elapsed:.0f}s — **{len(sat)} admissible '
             f'classes**, {len(unsat)} refuted, and {verdict}. '
             'A class is (focal country, who it got into war with during '
             'the telling, who newly allied with it); the realism families '
             'gate what may be told, nothing picks among the admissible; '
             'each admissible class shows one witness telling (beat = '
             'week, stories run 3..10 beats).\n')
    L.append('| focal | classes | war partners across classes | new allies across classes |')
    L.append('|---|---|---|---|')
    for f in sorted(by_focal):
        cs = by_focal[f]
        wars = sorted({w for c in cs for w in c['war']})
        allies = sorted({a for c in cs for a in c['ally']})
        L.append(f"| {f} | {len(cs)} | {', '.join(wars) or '—'} | {', '.join(allies) or '—'} |")
    L.append('')

    if undecided:
        L.append('\n## Undecided candidates\n')
        for f, w, a in undecided:
            L.append(f"- focal {pretty(f)} — war: "
                     f"{', '.join(map(pretty, w)) or 'nobody'}; allies: "
                     f"{', '.join(map(pretty, a)) or 'nobody'}")
        L.append('')

    for f in sorted(by_focal):
        L.append(f'\n## focal: {f} ({len(by_focal[f])} classes)\n')
        for i, c in enumerate(sorted(by_focal[f],
                                     key=lambda c: (len(c['war']), c['war'],
                                                    len(c['ally']), c['ally'])), 1):
            war = ', '.join(c['war']) or 'nobody'
            ally = ', '.join(c['ally']) or 'nobody'
            L.append(f'**{f} #{i}** — war with: {war}; new allies: {ally}')
            L.append('')
            L.append('```text')
            L.extend(c['beats'])
            L.append('```')
            L.append('')

    with open(os.path.join(HERE, 'results.md'), 'w') as fh:
        fh.write('\n'.join(L))


if __name__ == '__main__':
    main()
