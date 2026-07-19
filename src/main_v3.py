"""Portfolio scenario generation over the encodings-v3 pipeline.

Grounds the live cameo model from GDELT (same grounder and compiler as
main.py), loads the v3 trajectory encodings, and runs the two-stage
portfolio pipeline that used to live in encodings-v3/control.lp's
embedded script block:

  stage 1  generate a pool of trajectories, read desc/2 per member
  stage 2  fresh solver over portfolio.lp + axes.lp with pool facts;
           strict solve, else relaxed solve diagnosing uncovered poles
  top-up   for each uncovered pole, force that descriptor state in the
           trajectory program (guarded by a per-pole external so forces
           never leak between top-ups) and generate directly for it
  report   selected members with descriptor tuples and timelines

No .lp file in encodings-v3 embeds Python: @canon (variant-suffix
stripping in adapter.lp) is supplied by the grounding context below.
"""

import argparse
import os
import re
from datetime import date

import clingo
from clingo import Control, Function, Number

from aspplanner.asp_planner import ASPPlanner, CompilationKind

from gdelt_grounding import GdeltGrounder

HERE = os.path.dirname(os.path.abspath(__file__))
DOMAINFILE = os.path.join(HERE, 'cameo-v15', 'domain.pddl')
V3DIR = os.path.join(HERE, 'encodings-v3')

# stage-1 trajectory program vs stage-2 selection program; axes.lp rides
# in both (predet/2 must gate generation, pole/4 drives selection), and
# portfolio.lp must stay OUT of stage 1 (its portfolio_size cardinality
# constraint would make the trajectory program unsatisfiable)
TRAJECTORY_FILES = ('adapter.lp', 'choice.lp', 'descriptors.lp', 'axes.lp')
SELECTION_FILES = ('portfolio.lp', 'axes.lp')

_SUF = re.compile(r'_(\d+)$')


class GroundingContext:
    """@-functions for the v3 encodings (adapter.lp)."""

    def canon(self, n):
        """@canon: strip compiled _N variant suffixes."""
        return clingo.String(_SUF.sub('', n.string))


def _pretty(s):
    if s.type.name == 'Function':
        if s.name == 'constant':
            return s.arguments[0].string
        if s.arguments:
            return '%s(%s)' % (s.name, ','.join(_pretty(a) for a in s.arguments))
        return s.name
    if s.type.name == 'String':
        return s.string
    return str(s)


def _extract(m):
    occ, desc = [], []
    for s in m.symbols(shown=True):
        if s.name == 'occurs':
            occ.append(s)
        elif s.name == 'desc':
            desc.append(s)
    occ.sort(key=lambda x: x.arguments[1].number)
    return occ, desc


def _one(prg):
    got = []
    prg.configuration.solve.models = '1'
    prg.solve(on_model=lambda m: got.append(_extract(m)))
    return got[0] if got else None


def _trajectory_control(countries, as_of, horizon):
    """Ground the task from GDELT, compile it with ASPPlanner, and build
    the stage-1 control: task facts + base encoding + v3 trajectory
    files. Mirrors CAMEOScenarioGenerator._compile, minus the realism
    machinery v3 does not use (no driver facts, no history walk)."""
    grounder = GdeltGrounder(countries, as_of=as_of)
    task = grounder.ground(DOMAINFILE, include_utilities=False,
                           history_weeks=0)

    compilationlist  = []
    compilationlist += [['up_quantifiers_remover', CompilationKind.QUANTIFIERS_REMOVING]]
    compilationlist += [['up_disjunctive_conditions_remover', CompilationKind.DISJUNCTIVE_CONDITIONS_REMOVING]]
    planner = ASPPlanner(task, 'seq', compilationlist)

    # choice.lp replaces the base encoding's exactly-one-action rule
    # (same filter the v1 pipeline applies for pacing.lp)
    terms = [t for t in planner.encoding_terms()
             if not ('{' in (getattr(t, 'head', None) or '')
                     and 'occurs' in t.head)]

    ctl = Control(['--warn=none'])
    ctl.add('base', [], planner.task_facts)
    ctl.add('base', [], '\n'.join(map(str, terms)))
    for name in TRAJECTORY_FILES:
        ctl.load(os.path.join(V3DIR, name))

    parts  = [('base', [])]
    parts += [('step', [Number(t)]) for t in range(1, horizon + 1)]
    parts += [('check', [Number(horizon)])]
    ctl.ground(parts, context=GroundingContext())
    ctl.assign_external(Function('query', [Number(horizon)]), True)
    return ctl


def _selection(pool):
    sel = Control(['--warn=none'])
    for f in SELECTION_FILES:
        sel.load(os.path.join(V3DIR, f))
    facts = []
    for i, (_occ, ds) in pool.items():
        facts.append('member(%d).' % i)
        for d in ds:
            facts.append('pdesc(%d,%s,%s).'
                         % (i, d.arguments[0], d.arguments[1]))
    sel.add('pool', [], '\n'.join(facts))
    sel.ground([('base', []), ('pool', [])])

    out = {}

    def on(m):
        out['sel'] = sorted(s.arguments[0].number
                            for s in m.symbols(shown=True)
                            if s.name == 'select')
        out['unc'] = [s for s in m.symbols(shown=True)
                      if s.name == 'uncovered']

    sel.assign_external(Function('relax'), False)
    sel.configuration.solve.models = '0'
    res = sel.solve(on_model=on)
    if res.satisfiable:
        return out['sel'], [], sel
    sel.assign_external(Function('relax'), True)
    out.clear()
    sel.solve(on_model=on)
    return out.get('sel', []), out.get('unc', []), sel


def _force_topup(prg, h, poles, tid):
    """Generate one trajectory realizing any of the pole's (D,S) states."""
    name = 'force%d' % tid
    lines = ['#external %s.' % name]
    for (d, s) in poles:
        lines.append('tok%d :- desc(%s,%s).' % (tid, d, s))
    lines.append(':- %s, query(%d), not tok%d.' % (name, h, tid))
    prg.add(name, [], '\n'.join(lines))
    prg.ground([(name, [])])
    prg.assign_external(Function(name), True)
    r = _one(prg)
    prg.assign_external(Function(name), False)
    return r


def _report(pool, chosen, unc):
    bar = '=' * 72
    print(bar)
    print('PORTFOLIO: %d members from a pool of %d '
          '-- model artifacts, not forecasts' % (len(chosen), len(pool)))
    for i in chosen:
        occ, ds = pool[i]
        print('\n## member %d' % i)
        print('   ' + '; '.join(sorted(
            '%s=%s' % (_pretty(d.arguments[0]), _pretty(d.arguments[1]))
            for d in ds)))
        for s in occ:
            tup = s.arguments[0].arguments[0].arguments
            nm = _SUF.sub('', tup[0].string)
            ar = ', '.join(_pretty(a) for a in tup[1:])
            print('   t%-2d %s(%s)' % (s.arguments[1].number, nm, ar))
    if unc:
        print('\nWARNING: poles uncoverable even after targeted top-up')
        for u in unc:
            print('   axis %s, pole %s'
                  % (_pretty(u.arguments[0]), _pretty(u.arguments[1])))
    print(bar)


def main(args):
    prg = _trajectory_control(args.gdelt, args.as_of, args.horizon)

    pool = {}
    for i in range(args.pool):
        r = _one(prg)
        if r is None:
            break
        pool[i] = r
    if not pool:
        print('no trajectories generated -- UNSAT under current constraints')
        return

    chosen, unc, sel = _selection(pool)

    if unc:
        polemap = {}
        for a in sel.symbolic_atoms.by_signature('pole', 4):
            k = (str(a.symbol.arguments[0]), str(a.symbol.arguments[1]))
            polemap.setdefault(k, []).append(
                (a.symbol.arguments[2], a.symbol.arguments[3]))
        for tid, u in enumerate(unc[:8]):
            k = (str(u.arguments[0]), str(u.arguments[1]))
            r = _force_topup(prg, args.horizon, polemap.get(k, []), tid)
            if r is not None:
                pool[max(pool) + 1] = r
        chosen, unc, sel = _selection(pool)

    _report(pool, chosen, unc)


if __name__ == '__main__':
    p = argparse.ArgumentParser(
        description='Portfolio scenario generation (encodings-v3): '
                    'generate trajectories of the grounded cameo model, '
                    'abstract each to Schwartz-style axis descriptors, and '
                    'select an axis-covering portfolio. Model artifacts, '
                    'not forecasts.')
    p.add_argument('--gdelt', nargs='+', metavar='COUNTRY', required=True,
                   help='ground the task from GDELT event data of the past '
                        'week for these countries (ISO-3 codes or full names)')
    p.add_argument('--as-of', metavar='YYYY-MM-DD',
                   help='anchor the GDELT week at this date instead of today '
                        '(reproducible regeneration from the cache)')
    p.add_argument('--horizon', type=int, default=8,
                   help='story length in beats -- each beat is a week '
                        '(default 8)')
    p.add_argument('--pool', type=int, default=1,
                   help='stage-1 trajectories to generate (default 1: a '
                        'single scenario; without a diversity mechanism, '
                        'larger pools repeat the same model)')
    main(p.parse_args())
