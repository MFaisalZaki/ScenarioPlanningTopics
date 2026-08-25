"""The three criteria a scenario set is judged on, and the comparison
that reads them together.

The paper's claim is not that scenario search maximises any one of
these — a set can be made perfectly diverse by including futures the
model cannot produce, and perfectly plausible by picking four points
that sit on top of each other. The claim is that constraining the
choice to the boundary and then spreading over it gets all three at
once, where the established methods each give up one.

  **diversity** — how far the scenarios are from one another. Reported
  as every pairwise distance in normalised outcome space, headline the
  mean. Higher is better.

  **plausibility** — how far each scenario is from something the model
  actually produced. A scenario nobody's model can generate is a story,
  not a scenario. Measured against an attainability cloud (the paper's
  3000-run parameter sweep), reported as 1 / (1 + d) so that higher is
  better and the scale is bounded. A raw distance past `threshold` is
  called out: that is a scenario the model does not reach.

  **comprehensiveness** — how much of the reachable outcome space the
  set spans, as the area of the polygon through the scenarios over the
  area of the Pareto hull. Higher is better. It can exceed 100%: the
  hull is not convex, so four points on it can span a quadrilateral
  that pokes outside the hull's own outline. The paper's own headline
  number does exactly this, at 101.6%.

All three are distances in the *same* normalised space, fixed once for
every set under comparison by `method.scales`.
"""

from dataclasses import dataclass, field
from itertools import combinations

import numpy as np

from .geometry import polygon_area
from .method import Hull, Scenarios, normalise, scales


@dataclass
class Score:
    """One method's three numbers, and the detail under each."""
    name: str
    diversity: float
    plausibility: float
    comprehensiveness: float
    pairwise: np.ndarray = field(default_factory=lambda: np.empty(0), repr=False)
    distances: np.ndarray = field(default_factory=lambda: np.empty(0), repr=False)
    implausible: int = 0
    note: str = ''


def diversity(points):
    """Every pairwise distance in the set, and their mean."""
    p = np.asarray(points, dtype=float)
    pairs = np.array([np.linalg.norm(p[i] - p[j])
                      for i, j in combinations(range(len(p)), 2)])
    return pairs, float(pairs.mean()) if len(pairs) else 0.0


def plausibility(points, cloud, threshold=0.05):
    """Each scenario's distance to the nearest attainable outcome, the
    adjusted score 1 / (1 + d), and how many exceeded `threshold`.

    The cloud is the evidence of attainability, so what it contains
    decides what this measures: a sweep dense enough to have visited the
    neighbourhood of every reachable outcome makes this a real test, and
    a thin one makes every method look implausible together.
    """
    p, c = np.asarray(points, dtype=float), np.asarray(cloud, dtype=float)
    d = np.array([np.linalg.norm(c - point, axis=1).min() for point in p])
    return d, float(np.mean(1.0 / (1.0 + d))), int((d > threshold).sum())


def hull_area(hull, scale):
    """The denominator comprehensiveness is measured against.

    A `Hull` knows its own order and is asked for its area; a bare array
    of boundary points has no order to respect and gets the same angular
    ring the scenario sets get.
    """
    if isinstance(hull, Hull):
        return hull.area(scale)
    return polygon_area(normalise(hull, scale))


def comprehensiveness(points, reference):
    """The share of the reachable outcome space the set spans, per cent."""
    if reference <= 0:
        return 0.0
    return 100.0 * polygon_area(points) / reference


def score(scenarios: Scenarios, cloud, hull, scale, threshold=0.05):
    """One scenario set against the three criteria."""
    points = normalise(scenarios.outputs, scale)
    pairs, spread = diversity(points)
    d, adjusted, over = plausibility(points, normalise(cloud, scale), threshold)
    cover = comprehensiveness(points, hull_area(hull, scale))
    return Score(name=scenarios.name, diversity=spread, plausibility=adjusted,
                 comprehensiveness=cover, pairwise=pairs, distances=d,
                 implausible=over, note=scenarios.note)


def compare(sets, cloud, hull, outcomes=None, threshold=0.05, scale=None):
    """Every method on the same three criteria, under one normalisation.

    `hull` may be a `Hull` or a bare array of boundary points. The scale
    is taken from the union of everything being compared *and* the hull,
    so no method is normalised against its own extremes.
    """
    sets = list(sets)
    outcomes = outcomes or sets[0].outcomes
    if scale is None:
        scale = scales(outcomes, *[s.outputs for s in sets],
                       getattr(hull, 'points', hull), cloud)
    return [score(s, cloud, hull, scale, threshold) for s in sets], scale


def table(scores, digits=4):
    """The comparison as text, one row per method."""
    head = ['method', 'diversity', 'plausibility', 'comprehensiveness', 'implausible']
    rows = [[s.name, f'{s.diversity:.{digits}f}', f'{s.plausibility:.{digits}f}',
             f'{s.comprehensiveness:.1f}%', str(s.implausible)] for s in scores]
    widths = [max(len(h), *(len(r[j]) for r in rows)) for j, h in enumerate(head)]
    line = lambda cells, pad=str.ljust: '  '.join(
        (pad(c, w) if j == 0 else c.rjust(w)) for j, (c, w) in enumerate(zip(cells, widths)))
    rule = '  '.join('-' * w for w in widths)
    return '\n'.join([line(head), rule] + [line(r) for r in rows])
