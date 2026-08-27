#!/usr/bin/env python3
"""Generate ONE scenario on the cameo six-power board with the v4
encodings, driving-forces instruments enabled.

The BOARD is the shipped horizon-sweep-2026-v2 dump's, bit-for-bit:
its compiled task facts and driver facts carry the 2026-01-01
six-power window, so no GDELT fetch (and no network) is needed and no
re-grounding drift is possible. Only the engine sections are swapped:
the polyscene layer is re-read from src/polyscene/encodings-v4 -- the
same section-swap methodology the v3 rerun used.

Two rounds, so the run itself proves the instruments bind:

  control  the v4 stack, no instruments declared
  forces   the same program plus the analyst's driving-forces facts:
             endState(in_conflict(russia, ukraine), true)  the feared
                 future / the critical uncertainty resolved
             trend(economy(russia), down)   the predetermined element
             inevitable("mobilize")         the event in the pipeline

Artifacts in results/: the complete program per round (directly
runnable standalone: `clingo <file>.lp`) and one JSON report.

Usage: run.py [HORIZON] [BUDGET_SECONDS] [-c NAME=VAL ...]
"""

import json
import re
import sys
import time
from pathlib import Path

import clingo
import clingo.script

clingo.script.enable_python()

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
V2_RESULTS = REPO / 'experiments/horizon-sweep-2026-v2/results'
ENCODINGS = REPO / 'src/polyscene/encodings-v4'
OUT = HERE / 'results'

STAMP = '2026-01-01'
HORIZON = 5   # overridden by argv[1]
ENGINE_MARK = '%% ------- polyscene/'
TOPIC_MARK = '%% ------- cameo/geopolitics.lp -------'

# both rounds run with the generic driver menu ON (the shipped v1-era
# cameo topic writes its own topical drivers directly; this adds the
# engine's interface-vocabulary menu on top) and with the exogenous
# world model: war attrition (each belligerent's economy decays every
# 2 weeks while the war stands, either direction of the fluent) and a
# scheduled domestic shock (protests in russia at week 3 -- the
# topic's diversion/strain drivers read the protesting fluent)
ENABLE = '''
%% ------- run facts -------
enable(drivers).

%% ------- exogenous world model -------
driftWhile(variable(("economy", constant("russia"))),  -1, 2,
           variable(("in_conflict", constant("russia"), constant("ukraine")))).
driftWhile(variable(("economy", constant("ukraine"))), -1, 2,
           variable(("in_conflict", constant("russia"), constant("ukraine")))).
driftWhile(variable(("economy", constant("russia"))),  -1, 2,
           variable(("in_conflict", constant("ukraine"), constant("russia")))).
driftWhile(variable(("economy", constant("ukraine"))), -1, 2,
           variable(("in_conflict", constant("ukraine"), constant("russia")))).
scheduledEvent(russia_protests, 3).
eventSets(russia_protests,
          variable(("protesting", constant("russia_pop"), constant("russia"))),
          true).

%% ------- perception world model -------
%% covert operations are hidden: only the initiating power sees them
covertClass("covert_op").
'''

FORCES = '''
%% ------- driving-forces instruments (per-run analyst facts) -------
%% the critical uncertainty, resolved to the feared end state
endState(variable(("in_conflict", constant("russia"), constant("ukraine"))), true).
%% the predetermined element: the locked numeric trend
trend(variable(("economy", constant("russia"))), down).
%% the predetermined element: the event in the pipeline
inevitable("mobilize").
%% the perception probe: the telling must contain a covert operation
inevitable("covert_op").
%% the strategy under test (wind tunnel): if russia attacks ukraine,
%% the united states sanctions russia within two weeks
redLine(us_deterrence, "attack", constant("russia"), constant("ukraine")).
response(us_deterrence, "impose_sanctions",
         constant("united_states"), constant("russia"), 2).

%% read-backs so the report can SHOW each instrument was met (SAT
%% already implies it -- these make it visible)
#program check(t).
forcesCheck(end_state_met(V))     :- query(t), endState(V,true),
                                  holds(V, value(V,true), t).
forcesCheck(trend_met(V,D))    :- query(t), trendMet(V,D).
forcesCheck(inevitable_met(C)) :- query(t), inevitable(C), classTold(C).
#show forcesCheck/1.
'''


def program(with_forces):
    """The shipped dump's board and topic around the v4 engine."""
    text = (V2_RESULTS / f'{STAMP}-h{HORIZON}.lp').read_text()
    prefix = text[:text.index(ENGINE_MARK)]
    topic = text[text.index(TOPIC_MARK):]
    engine = '\n'.join(
        f'\n%% ------- polyscene/{p.name} -------\n{p.read_text()}'
        for p in sorted(ENCODINGS.glob('*.lp')))
    return '\n'.join((prefix, engine, topic, ENABLE,
                      FORCES if with_forces else ''))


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


def digest(syms, cost, proven, seconds):
    beats, charges, driven = {}, [], {}
    rec = {'seconds': round(seconds, 1), 'optimality_proven': proven,
           'cost': cost, 'focal': None, 'antagonists': [],
           'beats': [], 'implausibility': [], 'unpooled': [],
           'forces_check': []}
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
        elif s.match('implausibility', 4):
            charges.append({'family': str(s.arguments[0]),
                            'reason': str(s.arguments[1]),
                            'beat': s.arguments[2].number,
                            'weight': s.arguments[3].number})
        elif s.match('unpooledFamily', 1):
            rec['unpooled'].append(str(s.arguments[0]))
        elif s.match('forcesCheck', 1):
            rec['forces_check'].append(value(s.arguments[0]))
        elif s.match('crossed', 2):
            rec.setdefault('crossed', []).append(
                [value(s.arguments[0]), s.arguments[1].number])
        elif s.match('surprised', 2):
            rec.setdefault('surprised', []).append(
                [value(s.arguments[0]), s.arguments[1].number])
        elif s.match('misperception', 4):
            rec['misperceptions'] = rec.get('misperceptions', 0) + 1
    for t in beats:
        beats[t]['drivenBy'] = sorted(driven.get(t, []))
    rec['beats'] = [beats[t] for t in sorted(beats)]
    rec['implausibility'] = sorted(
        charges, key=lambda c: (c['beat'], c['family']))
    rec['antagonists'].sort()
    rec['forces_check'].sort()
    return rec


def solve(name, prog, budget, consts):
    OUT.mkdir(exist_ok=True)
    (OUT / f'{STAMP}-h{HORIZON}-{name}.lp').write_text(prog)
    flags = ['-t', '1', '--opt-strategy=bb,lin']
    flags += [a for c in consts for a in ('-c', c)]
    ctl = clingo.Control(flags)
    ctl.add('base', [], prog)
    t0 = time.time()
    ctl.ground([('base', [])]
               + [('step', [clingo.Number(t)])
                  for t in range(1, HORIZON + 1)]
               + [('check', [clingo.Number(HORIZON)])])
    print(f'[{name}] grounded in {time.time()-t0:.1f}s', flush=True)
    ctl.assign_external(
        clingo.Function('query', [clingo.Number(HORIZON)]), True)

    best = {}
    t0 = time.time()

    def collect(model):
        best['cost'] = list(model.cost)
        best['syms'] = list(model.symbols(shown=True))

    with ctl.solve(on_model=collect, async_=True) as handle:
        in_time = handle.wait(budget)
        if not in_time:
            handle.cancel()
        result = handle.get()
    seconds = time.time() - t0

    if not best:
        verdict = ('UNSATISFIABLE' if in_time and result.unsatisfiable
                   else 'no model within budget')
        print(f'[{name}] {verdict} ({seconds:.0f}s)', flush=True)
        return {'verdict': verdict, 'seconds': round(seconds, 1)}
    rec = digest(best['syms'], best['cost'], in_time, seconds)
    rec['verdict'] = 'OPTIMUM' if in_time else 'incumbent (budget hit)'
    print(f"[{name}] {rec['verdict']} cost={rec['cost']} "
          f"({seconds:.0f}s)", flush=True)
    return rec


def main():
    global HORIZON
    args = sys.argv[1:]
    consts = []
    while '-c' in args:
        i = args.index('-c')
        consts.append(args[i + 1])
        del args[i:i + 2]
    if args:
        HORIZON = int(args[0])
    budget = float(args[1]) if len(args) > 1 else 300.0

    report = {'board': f'{STAMP}-h{HORIZON} (shipped v2 dump, sectioned)',
              'encodings': 'encodings-v4', 'consts': consts,
              'control': solve('control', program(False), budget, consts),
              'forces': solve('forces', program(True), budget, consts)}
    path = OUT / f'{STAMP}-h{HORIZON}.report.json'
    path.write_text(json.dumps(report, indent=1))
    print(f'report: {path}')

    for name in ('control', 'forces'):
        rec = report[name]
        print(f'\n--- {name} ---')
        if 'beats' not in rec:
            print(f'  {rec["verdict"]}')
            continue
        for b in rec['beats']:
            why = ('  <- ' + '; '.join(b['drivenBy'])
                   if b.get('drivenBy') else '')
            print(f'  beat {b["beat"]}: {b["action"]}'
                  f'({", ".join(map(str, b["args"]))}){why}')
        spend = sum(c['weight'] for c in rec['implausibility'])
        print(f'  implausibility spend: {spend} over '
              f'{len(rec["implausibility"])} charges')
        if rec['forces_check']:
            print('  forces met: ' + '; '.join(rec['forces_check']))
        if rec.get('crossed'):
            print('  red lines crossed: ' + '; '.join(
                f'{p_} at beat {tt}' for p_, tt in sorted(rec['crossed'],
                                                          key=lambda x: x[1])))
        if rec.get('surprised'):
            print('  surprised: ' + '; '.join(
                f'{a} at beat {tt}' for a, tt in sorted(rec['surprised'],
                                                        key=lambda x: x[1])))
        if rec.get('misperceptions'):
            print(f'  standing misperception atoms: {rec["misperceptions"]}')
        if rec['unpooled']:
            print('  UNPOOLED families: ' + ', '.join(rec['unpooled']))


if __name__ == '__main__':
    main()
