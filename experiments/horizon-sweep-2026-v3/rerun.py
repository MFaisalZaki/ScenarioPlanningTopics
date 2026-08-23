#!/usr/bin/env python3
"""Re-run the horizon-sweep experiment on the encodings-v3 engine.

The BOARD is the original experiment's, bit-for-bit: each horizon's
shipped v2 dump (experiments/horizon-sweep-2026-v2/results) carries the
compiled task facts and driver facts of the 2026-01-01 six-power window
with 13 weeks of history behind the data-derived rates, so no GDELT
fetch (and no network) is needed and no re-grounding drift is possible.
Only the engine sections are swapped: the polyscene layer is re-read
from src/polyscene/encodings-v3 — the same section-swap methodology the
v2 README used to verify v2 against the v1 artifacts.

The PROTOCOL is ScenarioEngine.outcome()'s, mirrored: one grounding;
the spread axes raised as spreadAxis externals; then ban-and-re-solve
rounds — each round a full lexicographic solve with `budget` seconds of
wall clock, its anytime incumbent kept (optimality_proven records
whether the round finished inside the budget), its behaviour/2
fingerprint forbidden through the backend, until `k` scenarios stand or
a round comes back empty (axes exhausted if the round finished in time,
budget starvation otherwise).

Artifacts per horizon, in results/, same trio as the original run:
  2026-01-01-hH.lp           the complete re-sectioned program
                             (directly runnable standalone)
  2026-01-01-hH.ledger.json  the machine-readable account, in the
                             ScenarioSet.ledger() shape (+ per-scenario
                             round/seconds/signposts, which v3 adds)
  2026-01-01-hH.md           the scenarios and how they differ, plain
Usage: rerun.py HORIZON [K] [BUDGET_SECONDS]
"""

import json
import re
import sys
import time
from datetime import date
from pathlib import Path

import clingo
import clingo.script

clingo.script.enable_python()

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
V2_RESULTS = REPO / 'experiments/horizon-sweep-2026-v2/results'
ENCODINGS = REPO / 'src/polyscene/encodings-v3'
OUT = HERE / 'results'

STAMP = '2026-01-01'
SPREAD = ('protagonist', 'focal_terminal_relation',
          'antagonist', 'third_party_entry')
ENGINE_MARK = '%% ------- polyscene/'
TOPIC_MARK = '%% ------- cameo/geopolitics.lp -------'


# --- program assembly -----------------------------------------------------

def program(horizon):
    """The shipped dump's board and topic around the v3 engine."""
    text = (V2_RESULTS / f'{STAMP}-h{horizon}.lp').read_text()
    prefix = text[:text.index(ENGINE_MARK)]
    topic = text[text.index(TOPIC_MARK):]
    engine = '\n'.join(
        f'\n%% ------- polyscene/{p.name} -------\n{p.read_text()}'
        for p in sorted(ENCODINGS.glob('*.lp')))
    return '\n'.join((prefix, engine, topic))


# --- reading terms (ports of Scenario._value/_term) -----------------------

def value(sym):
    if sym.type == clingo.SymbolType.Number:
        return sym.number
    if sym.type == clingo.SymbolType.Function and sym.name == 'constant':
        return sym.arguments[0].string.replace('_', '-')
    if sym.type == clingo.SymbolType.Function and sym.arguments:
        return (sym.name.replace('_', '-') + '('
                + ', '.join(str(value(a)) for a in sym.arguments) + ')')
    return str(sym).strip('"').replace('_', '-')


def base_name(name):
    return re.sub(r'_\d+$', '', name).replace('_', '-')


# --- one scenario, digested from a model's shown symbols ------------------

def digest(syms, cost, proven, seconds, rnd):
    beats, driven, charges = {}, {}, []
    rec = {'round': rnd, 'seconds': round(seconds, 1),
           'optimality_proven': proven, 'cost': cost,
           'focal': None, 'antagonists': [], 'supporters': [],
           'assumptions': [], 'beats': [], 'signposts': [],
           'behaviour': {}, 'features': {}, 'implausibility': []}
    for s in syms:
        if s.match('occurs', 2):
            tup = s.arguments[0].arguments[0]
            beats[s.arguments[1].number] = {
                'beat': s.arguments[1].number,
                'action': base_name(tup.arguments[0].string),
                'args': [value(a) for a in tup.arguments[1:]]}
        elif s.match('drivenBy', 2):
            driven.setdefault(s.arguments[0].number, []).append(
                value(s.arguments[1]))
        elif s.match('focalCountry', 1):
            rec['focal'] = value(s.arguments[0])
        elif s.match('antagonistCountry', 1):
            rec['antagonists'].append(value(s.arguments[0]))
        elif s.match('supporterCountry', 1):
            rec['supporters'].append(value(s.arguments[0]))
        elif s.match('assumption', 1):
            rec['assumptions'].append(value(s.arguments[0]))
        elif s.match('signpost', 1):
            rec['signposts'].append(s.arguments[0].number)
        elif s.match('behaviour', 2):
            rec['behaviour'].setdefault(str(s.arguments[0]), []).append(
                value(s.arguments[1]))
        elif s.match('feature', 2):
            rec['features'].setdefault(str(s.arguments[0]), []).append(
                value(s.arguments[1]))
        elif s.match('implausibility', 4):
            charges.append({'family': str(s.arguments[0]),
                            'reason': str(s.arguments[1]),
                            'beat': s.arguments[2].number,
                            'weight': s.arguments[3].number})
    # a multi-valued axis (a telling with two antagonists) keeps every
    # value: scalars stay scalars, plural axes become sorted lists --
    # the ban always used the full atom set, this keeps the LEDGER as
    # honest as the ban (the v1 protocol's dict collapsed them)
    for d in (rec['behaviour'], rec['features']):
        for a, vs in d.items():
            d[a] = vs[0] if len(vs) == 1 else sorted(vs, key=str)
    for t in sorted(beats):
        beats[t]['drivenBy'] = sorted(driven.get(t, []))
        rec['beats'].append(beats[t])
    rec['signposts'].sort()
    rec['antagonists'].sort()
    rec['supporters'].sort()
    rec['implausibility'] = sorted(charges,
                                   key=lambda c: (c['beat'], c['family']))
    return rec


# --- the outcome() protocol, mirrored -------------------------------------

def run(horizon, k, budget):
    OUT.mkdir(exist_ok=True)
    prog = program(horizon)
    (OUT / f'{STAMP}-h{horizon}.lp').write_text(prog)
    print(f'[h{horizon}] program written '
          f'({len(prog.splitlines())} lines); grounding...', flush=True)

    ctl = clingo.Control(['-t', '1', '--opt-strategy=bb,lin'])
    ctl.add('base', [], prog)
    parts = [('base', [])]
    parts += [('step', [clingo.Number(t)]) for t in range(1, horizon + 1)]
    parts += [('check', [clingo.Number(horizon)])]
    t0 = time.time()
    ctl.ground(parts)
    print(f'[h{horizon}] grounded in {time.time()-t0:.1f}s', flush=True)

    axes = {str(sa.symbol.arguments[0])
            for sa in ctl.symbolic_atoms.by_signature('spreadAxis', 1)}
    missing = set(SPREAD) - axes
    assert not missing, f'axes not declared by the program: {missing}'
    for a in SPREAD:
        ctl.assign_external(
            clingo.Function('spreadAxis', [clingo.parse_term(a)]), True)
    ctl.assign_external(
        clingo.Function('query', [clingo.Number(horizon)]), True)

    found = []
    while len(found) < k:
        best = {}
        t0 = time.time()

        def collect(model):
            best['cost'] = list(model.cost)
            best['syms'] = list(model.symbols(shown=True))

        with ctl.solve(on_model=collect, async_=True) as handle:
            in_time = handle.wait(budget)
            if not in_time:
                handle.cancel()
        seconds = time.time() - t0

        if not best:
            print(f'[h{horizon}] round {len(found)+1}: empty after '
                  f'{seconds:.0f}s — '
                  + ('axes exhausted (proof)' if in_time
                     else 'budget ran out before a first model'),
                  flush=True)
            break

        rec = digest(best['syms'], best['cost'], in_time, seconds,
                     len(found) + 1)
        found.append(rec)
        print(f"[h{horizon}] scenario {len(found)}/{k}: cost={rec['cost']} "
              f"proven={in_time} {seconds:.0f}s "
              f"focal={rec['focal']} behaviour={rec['behaviour']}",
              flush=True)

        ban = [s for s in best['syms'] if s.match('behaviour', 2)]
        if not ban:
            break
        with ctl.backend() as backend:
            backend.add_rule([], [backend.add_atom(s) for s in ban])

    # --- the set's account (ScenarioSet.ledger's shape), cost-sorted ------
    ordered = sorted(found, key=lambda r: r['cost'])
    all_axes = sorted({a for r in ordered for a in r['features']})
    features = {a: [r['features'].get(a) for r in ordered]
                for a in list(SPREAD) + [x for x in all_axes
                                         if x not in SPREAD]}
    ledger = {'engine': 'encodings-v3',
              'board': f'horizon-sweep-2026-v2/results/{STAMP}-h{horizon}.lp',
              'run': date.today().isoformat(),
              'budget_per_scenario': budget, 'k': k,
              'spread': list(SPREAD),
              'varying': [a for a, vs in features.items()
                          if len({str(v) for v in vs}) > 1],
              'features': features,
              'scenarios': ordered}
    with open(OUT / f'{STAMP}-h{horizon}.ledger.json', 'w') as f:
        json.dump(ledger, f, indent=1)

    # --- the story file ---------------------------------------------------
    md = [f'# polyscene [topic: cameo] — window {STAMP}-h{horizon}, '
          f'run {date.today().isoformat()} on encodings-v3',
          '',
          f'Board: the shipped v2 dump (task + driver facts, bit-identical '
          f'to the original experiment); engine sections: encodings-v3. '
          f'{len(found)} scenario(s), spread on '
          f'{", ".join(SPREAD)}; {budget:.0f}s/scenario.',
          '', '```text']
    for i, r in enumerate(ordered, 1):
        md += [f'────── scenario {i} of {len(ordered)} '
               f'(round {r["round"]}, cost {r["cost"]}, '
               f'{"proven" if r["optimality_proven"] else "anytime"}, '
               f'{r["seconds"]:.0f}s) ──────',
               f'  focal: {r["focal"]}   antagonists: '
               f'{", ".join(r["antagonists"]) or "—"}   supporters: '
               f'{", ".join(r["supporters"]) or "—"}'
               + (f'   premise: {", ".join(r["assumptions"])}'
                  if r['assumptions'] else '')]
        for b in r['beats']:
            star = '*' if b['beat'] in r['signposts'] else ' '
            why = ('  — ' + '; '.join(b['drivenBy'])) if b['drivenBy'] else ''
            md.append(f'  {b["beat"]:>2}.{star}{b["action"]} '
                      f'({", ".join(map(str, b["args"]))}){why}')
        md.append(f'   signposts (*): beats {r["signposts"]}')
        md.append('')
    md += ['How they differ (spread axes; one row per scenario):', '']
    widths = {a: max(len(a), *(len(str(v)) for v in features[a]))
              for a in SPREAD}
    md.append('  ' + ' │ '.join(['sc'.rjust(2)]
                                + [a.ljust(widths[a]) for a in SPREAD]))
    for i in range(len(ordered)):
        md.append('  ' + ' │ '.join(
            [str(i + 1).rjust(2)]
            + [str(features[a][i]).ljust(widths[a]) for a in SPREAD]))
    md += ['', f'Axes that actually vary: {", ".join(ledger["varying"])}',
           '```', '']
    (OUT / f'{STAMP}-h{horizon}.md').write_text('\n'.join(md))
    print(f'[h{horizon}] done: {len(found)} scenarios; artifacts in '
          f'{OUT}/', flush=True)


if __name__ == '__main__':
    h = int(sys.argv[1])
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    budget = float(sys.argv[3]) if len(sys.argv) > 3 else 300.0
    run(h, k, budget)
