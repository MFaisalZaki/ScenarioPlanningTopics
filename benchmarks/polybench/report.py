"""Paper-ready tables (text + LaTeX) and figures.

Tables need nothing but the standard library; the figures want
matplotlib (``pip install -e "benchmarks[plots]"``). ``--no-plots``
produces the tables alone.

The figures are meant to go into a paper as they are: a colorblind-safe
categorical set, every series carrying its own marker and dash pattern so
nothing depends on colour alone, no dual axes, and the null models drawn
in a reserved grey that is never used for a system series — because the
comparison a reader must not misread is engine against chance.
"""

from __future__ import annotations

import json
import os
import statistics
from collections import defaultdict
from typing import Any, Dict, List, Optional, Sequence

from .analyzer import (MODES, _rate, _scoreable, add_missing, flatten, load,
                       load_plan)

#: Okabe-Ito, colourblind-safe. The nulls get grey and never a hue.
COLORS = ('#0072B2', '#D55E00', '#009E73', '#CC79A7', '#E69F00', '#56B4E9')
NULL_COLOR = '#8C8C8C'
MARKERS = ('o', 's', '^', 'D', 'v', 'P')
DASHES = ((), (4, 2), (1, 1.5), (6, 2, 1, 2), (3, 1, 1, 1), (8, 3))
NULL_ARMS = ('random', 'base-rate')


def report(args) -> int:
    sandbox = os.path.abspath(os.path.expanduser(args.sandbox_dir))
    results_dir = args.results_dir or os.path.join(sandbox, 'results')
    output_dir = args.output_dir or os.path.join(sandbox, 'report')
    os.makedirs(output_dir, exist_ok=True)

    rows = add_missing(load(results_dir), load_plan(sandbox)[0])
    if not rows:
        print(f'No results under {results_dir}.')
        return 1
    _planned, scoring = load_plan(sandbox)
    mode = args.mode or scoring.get('primary') or 'beat-class'
    threshold = float(args.threshold if args.threshold is not None
                      else scoring.get('primary-threshold', 0.5))

    payload: Dict[str, Any] = {'mode': mode, 'threshold': threshold,
                               'cells': len(rows)}
    text: List[str] = []

    text.append(_accuracy_tex(rows, mode, threshold, output_dir, payload))
    text.append(_curve_tex(rows, mode, threshold, 'horizon', output_dir,
                           payload))
    text.append(_curve_tex(rows, mode, threshold, 'budget', output_dir,
                           payload))

    body = '\n\n'.join(text)
    with open(os.path.join(output_dir, 'results.txt'), 'w') as handle:
        handle.write(body + '\n')
    with open(os.path.join(output_dir, 'report.json'), 'w') as handle:
        json.dump(payload, handle, indent=2, default=str)
    print(body)
    print(f'\nwrote {output_dir}/results.txt, report.json and the .tex tables')

    if not args.no_plots:
        formats = [f.strip() for f in (args.formats or 'pdf,png').split(',')
                   if f.strip()]
        made = _plots(rows, mode, threshold, output_dir, formats)
        for path in made:
            print(f'wrote {path}')
    return 0


# ----------------------------------------------------------------------
# Tables
# ----------------------------------------------------------------------

def _by(rows, key):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row.get(key)].append(row)
    return grouped


def _accuracy_tex(rows, mode, threshold, output_dir, payload) -> str:
    per_arm = _by(rows, 'arm')
    lines = [f'ACCURACY — hit@k, {mode} >= {threshold:g}', '']
    body = []
    for arm in sorted(per_arm):
        rate, hits, total = _rate(per_arm[arm], mode, threshold)
        means = {}
        for m in MODES:
            values = [r.get(f'best-{m}') for r in per_arm[arm]]
            values = [float(v) for v in values if v is not None]
            means[m] = statistics.fmean(values) if values else 0.0
        body.append((arm, rate, hits, total, means))
        lines.append(f'  {arm:<20} {100 * rate:5.1f}%  ({hits}/{total})   '
                     + '  '.join(f'{m}={means[m]:.3f}' for m in MODES))
    payload['accuracy'] = [
        {'arm': a, 'hit-rate': r, 'hits': h, 'cells': n, 'means': m}
        for a, r, h, n, m in body]

    tex = ['\\begin{tabular}{lrrrr}', '\\toprule',
           'Arm & hit@k & $n$ & mean beat-class & mean terminal \\\\',
           '\\midrule']
    for arm, rate, hits, total, means in body:
        label = arm.replace('_', '\\_')
        tex.append(f'{label} & {100 * rate:.1f}\\% & {total} & '
                   f'{means["beat-class"]:.3f} & {means["terminal"]:.3f} \\\\')
    tex += ['\\bottomrule', '\\end{tabular}']
    with open(os.path.join(output_dir, 'accuracy.tex'), 'w') as handle:
        handle.write('\n'.join(tex) + '\n')
    return '\n'.join(lines)


def _curve_tex(rows, mode, threshold, key, output_dir, payload) -> str:
    per_arm = _by(rows, 'arm')
    values = sorted({r.get(key) for r in rows if r.get(key) is not None})
    lines = [f'HIT@K by {key} — {mode} >= {threshold:g}', '',
             '  ' + f'{"arm":<20}' + ''.join(f'{v:>10}' for v in values)]
    curves: Dict[str, Dict[str, float]] = {}
    for arm in sorted(per_arm):
        cells = _by(per_arm[arm], key)
        row = [f'  {arm:<20}']
        curves[arm] = {}
        for value in values:
            subset = cells.get(value) or []
            if not subset:
                row.append(f'{"·":>10}')
                continue
            rate, _hits, total = _rate(subset, mode, threshold)
            row.append(f'{100 * rate:>9.1f}%')
            curves[arm][str(value)] = rate
        lines.append(''.join(row))
    payload[f'by-{key}'] = curves

    tex = ['\\begin{tabular}{l' + 'r' * len(values) + '}', '\\toprule',
           'Arm & ' + ' & '.join(str(v) for v in values) + ' \\\\',
           '\\midrule']
    for arm in sorted(curves):
        cells = [f'{100 * curves[arm][str(v)]:.1f}\\%'
                 if str(v) in curves[arm] else '--' for v in values]
        tex.append(arm.replace('_', '\\_') + ' & ' + ' & '.join(cells) + ' \\\\')
    tex += ['\\bottomrule', '\\end{tabular}']
    with open(os.path.join(output_dir, f'by-{key}.tex'), 'w') as handle:
        handle.write('\n'.join(tex) + '\n')
    return '\n'.join(lines)


# ----------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------

def _style(arm: str, index: int):
    """The nulls are grey and dashed, always. A reader glancing at the
    figure must not have to check the legend to see which lines are the
    system and which are chance."""
    if arm in NULL_ARMS:
        return {'color': NULL_COLOR, 'marker': 'x', 'linestyle': '--',
                'linewidth': 1.4, 'zorder': 1}
    return {'color': COLORS[index % len(COLORS)],
            'marker': MARKERS[index % len(MARKERS)],
            'linestyle': '-', 'linewidth': 2.0, 'zorder': 3,
            'dashes': DASHES[index % len(DASHES)] or None}


def _plots(rows, mode, threshold, output_dir, formats) -> List[str]:
    try:
        import matplotlib
        matplotlib.use('Agg')
        matplotlib.rcParams['pdf.fonttype'] = 42
        import matplotlib.pyplot as plt
    except ImportError:
        print('matplotlib is not installed; skipping the figures '
              '(pip install -e "benchmarks[plots]")')
        return []

    plots_dir = os.path.join(output_dir, 'plots')
    os.makedirs(plots_dir, exist_ok=True)
    written: List[str] = []

    for key, xlabel in (('horizon', 'horizon (beats)'),
                        ('budget', 'solving budget per scenario (s)')):
        figure, axis = plt.subplots(figsize=(6.0, 3.8))
        values = sorted({r.get(key) for r in rows if r.get(key) is not None})
        if not values:
            plt.close(figure)
            continue
        for index, arm in enumerate(sorted(_by(rows, 'arm'))):
            cells = _by([r for r in rows if r['arm'] == arm], key)
            xs, ys = [], []
            for value in values:
                subset = cells.get(value) or []
                if not subset:
                    continue
                rate, _hits, total = _rate(subset, mode, threshold)
                if total:
                    xs.append(value)
                    ys.append(100 * rate)
            if xs:
                style = _style(arm, index)
                dashes = style.pop('dashes', None)
                line, = axis.plot(xs, ys, label=arm, **style)
                if dashes:
                    line.set_dashes(dashes)
        if key == 'budget':
            axis.set_xscale('log')
            axis.set_xticks(values)
            axis.set_xticklabels([f'{v:g}' for v in values])
        else:
            # the swept horizons ARE the x values; a continuous axis
            # invites reading 6.5 beats off a line between two points
            axis.set_xticks(values)
            axis.set_xticklabels([f'{int(v)}' for v in values])
        axis.set_xlabel(xlabel)
        axis.set_ylabel(f'hit@k (%),  {mode} $\\geq$ {threshold:g}')
        axis.set_ylim(0, 100)
        axis.grid(True, alpha=0.25, linewidth=0.6)
        axis.spines['top'].set_visible(False)
        axis.spines['right'].set_visible(False)
        axis.legend(frameon=False, fontsize=8)
        figure.tight_layout()
        for extension in formats:
            path = os.path.join(plots_dir, f'hit-by-{key}.{extension}')
            figure.savefig(path, dpi=200)
            written.append(path)
        plt.close(figure)

    # cost: median seconds against horizon, per arm
    figure, axis = plt.subplots(figsize=(6.0, 3.8))
    horizons = sorted({r.get('horizon') for r in rows
                       if r.get('horizon') is not None})
    for index, arm in enumerate(sorted(_by(rows, 'arm'))):
        xs, ys = [], []
        for horizon in horizons:
            times = [float(r['total-seconds']) for r in rows
                     if r['arm'] == arm and r.get('horizon') == horizon
                     and r.get('total-seconds')]
            if times:
                xs.append(horizon)
                ys.append(statistics.median(times))
        if xs:
            style = _style(arm, index)
            dashes = style.pop('dashes', None)
            line, = axis.plot(xs, ys, label=arm, **style)
            if dashes:
                line.set_dashes(dashes)
    axis.set_yscale('log')
    axis.set_xticks(horizons)
    axis.set_xticklabels([f'{int(h)}' for h in horizons])
    axis.set_xlabel('horizon (beats)')
    axis.set_ylabel('median seconds per cell')
    axis.grid(True, alpha=0.25, linewidth=0.6)
    axis.spines['top'].set_visible(False)
    axis.spines['right'].set_visible(False)
    axis.legend(frameon=False, fontsize=8)
    figure.tight_layout()
    for extension in formats:
        path = os.path.join(plots_dir, f'cost-by-horizon.{extension}')
        figure.savefig(path, dpi=200)
        written.append(path)
    plt.close(figure)
    return written
