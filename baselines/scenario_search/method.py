"""Scenario search itself: the two steps.

Steinmann, Verstegen, van Voorn, Roman and Ligtenberg (2025), "Scenario
search: finding diverse, plausible and comprehensive scenario sets for
complex systems", Socio-Environmental Systems Modelling 7:18823.

The method answers one question — *which* futures should a scenario set
contain — with two moves, and the whole of its claim rests on the order
they come in:

  **Step one, the boundary.** Run a many-objective search over the
  uncertainties twice: once maximising every outcome indicator, once
  minimising every one. Each run returns a Pareto front; together the
  two fronts bound the region of outcome space the model can actually
  reach. The paper calls this the *Pareto hull*. Everything on it is by
  construction attainable — a point on the hull is a point some real
  parameter setting produced — which is where **plausibility** comes
  from, and it is the outer edge of what is attainable, which is where
  **comprehensiveness** comes from.

  **Step two, the spread.** Choose k points on that hull that are as
  far from each other as possible — maximising the *minimum* pairwise
  distance, not the sum, so that no two chosen scenarios can be close
  even if the rest are far. That is where **diversity** comes from.

The order is the argument. Selecting for diversity first and checking
plausibility after gives sets that are diverse because they contain
futures the model cannot produce; selecting from the interior gives
sets that are plausible and say nothing about the range. Constraining
the choice to the hull *before* spreading over it is what gets all
three at once.

Nothing in either step is specific to a simulation model. Step one
needs a set of attainable outcome vectors and a way to find its
boundary; `pareto_hull` gets that by running the model under a MOEA,
and `hull_from_points` gets the same thing from a cloud of outcomes
already in hand — which is the door a generator that is not a
parameterised simulation comes in through (see `bridge.py`).
"""

from dataclasses import dataclass, field
from itertools import combinations
from math import comb

import numpy as np

from .geometry import shoelace
from .moea import eps_nsga2, nondominated
from .space import Outcome, Problem


# --- what a method returns -----------------------------------------------

@dataclass
class Scenarios:
    """A generated scenario set: k points in outcome space, and where
    they came from in input space when that is known.

    Every method in this package returns one of these and every
    criterion consumes one, so a scenario set from the engine and a
    scenario set from the paper's own method are the same kind of thing
    and can be put side by side.
    """
    name: str
    outputs: np.ndarray
    outcomes: tuple = ()
    inputs: np.ndarray | None = None
    parameters: tuple = ()
    note: str = ''

    def __post_init__(self):
        self.outputs = np.atleast_2d(np.asarray(self.outputs, dtype=float))
        if self.inputs is not None:
            self.inputs = np.atleast_2d(np.asarray(self.inputs, dtype=float))

    def __len__(self):
        return len(self.outputs)

    @property
    def outcome_names(self):
        return [o.name if isinstance(o, Outcome) else str(o)
                for o in self.outcomes]

    def table(self):
        """The set as text: one row per scenario."""
        names = list(self.parameters)
        if self.inputs is not None and len(names) != self.inputs.shape[1]:
            names = [f'x{i}' for i in range(self.inputs.shape[1])]
        head = names + self.outcome_names
        rows = []
        for i in range(len(self)):
            row = ([f'{v:.4g}' for v in self.inputs[i]]
                   if self.inputs is not None else [])
            rows.append(row + [f'{v:.4g}' for v in self.outputs[i]])
        widths = [max(len(h), *(len(r[j]) for r in rows))
                  for j, h in enumerate(head)]
        line = lambda cells: '  '.join(c.rjust(w) for c, w in zip(cells, widths))
        return '\n'.join([line(head)] + [line(r) for r in rows])


# --- normalisation -------------------------------------------------------

def scales(outcomes, *point_sets):
    """The per-indicator divisor every distance in this package is
    measured under: an outcome's declared scale where it has one, and
    otherwise the largest magnitude seen across all the point sets being
    compared.

    Taking the divisor from the union — rather than from each set
    separately — is what makes the numbers comparable at all: two
    methods normalised against their own extremes are each maximally
    spread by construction.
    """
    stack = np.vstack([np.atleast_2d(p) for p in point_sets if len(p)])
    out = []
    for j, o in enumerate(outcomes):
        declared = o.scale if isinstance(o, Outcome) else None
        out.append(float(declared) if declared is not None
                   else float(np.abs(stack[:, j]).max()) or 1.0)
    return np.array(out, dtype=float)


def normalise(points, scale):
    return np.asarray(points, dtype=float) / np.asarray(scale, dtype=float)


# --- step one: the Pareto hull -------------------------------------------

@dataclass
class Hull:
    """The boundary of what the model can reach: the two fronts, and
    the ring through them.

    `points` is in polygon order — the minimal front by ascending first
    indicator, then the maximal front by descending — so the hull can be
    read as the closed curve it is, and its area is the denominator
    comprehensiveness is measured against.
    """
    maximal: np.ndarray
    minimal: np.ndarray
    outcomes: tuple = ()
    maximal_inputs: np.ndarray | None = None
    minimal_inputs: np.ndarray | None = None
    history: dict = field(default_factory=dict, repr=False)

    @property
    def points(self):
        order_min = np.argsort(self.minimal[:, 0]) if len(self.minimal) else []
        order_max = np.argsort(-self.maximal[:, 0]) if len(self.maximal) else []
        parts = [p for p in (self.minimal[order_min] if len(self.minimal) else None,
                             self.maximal[order_max] if len(self.maximal) else None)
                 if p is not None]
        return np.vstack(parts) if parts else np.empty((0, len(self.outcomes)))

    @property
    def inputs(self):
        if self.maximal_inputs is None or self.minimal_inputs is None:
            return None
        order_min = np.argsort(self.minimal[:, 0]) if len(self.minimal) else []
        order_max = np.argsort(-self.maximal[:, 0]) if len(self.maximal) else []
        return np.vstack([self.minimal_inputs[order_min],
                          self.maximal_inputs[order_max]])

    def area(self, scale=None):
        """The area the hull encloses, traced in its OWN order.

        The two fronts already come as a curve — up one side of the
        reachable region and back down the other — so the hull is
        ordered by construction and must not be re-sorted. Sorting it by
        angle about its centroid would cut the corners off a boundary
        that is routinely non-convex, and every comprehensiveness figure
        measured against it would come out too large.
        """
        p = self.points
        return shoelace(p if scale is None else normalise(p, scale))

    def __len__(self):
        return len(self.points)


def boundary_front(problem: Problem, direction, nfe=10000, population=100,
                   epsilons=None, rng=None, log=None, **moea):
    """One of step one's two searches: the Pareto front of the model
    with every indicator pushed the same way.

    `direction` is -1 to maximise every outcome and +1 to minimise every
    one. Exposed on its own because the two searches are independent —
    a caller with cores to spare runs them side by side.
    """
    if epsilons is None:
        epsilons = default_epsilons(problem.outcomes)
    if log:
        way = 'maximise' if direction < 0 else 'minimise'
        print(f'[{way}] {nfe} evaluations, population {population}', flush=True)
    X, Y, history = eps_nsga2(
        problem.evaluate, problem.space.lower, problem.space.upper, epsilons,
        [direction] * len(problem.outcomes), nfe=nfe, population=population,
        rng=np.random.default_rng(rng), log=log, **moea)
    return (problem.space.cast(X) if len(X) else X), Y, history


def default_epsilons(outcomes):
    """The resolution a front comes back at, one per indicator.

    An indicator's own `epsilon` where it declares one; otherwise a
    hundredth of its declared scale, which is a reasonable default for a
    share on [0, 1] and a meaningless one for an open-ended count. An
    indicator with an open range should say what its epsilon is rather
    than inherit that fallback — `Outcome.epsilon` is where, and its
    docstring says what goes wrong when it is set too fine.
    """
    return [o.epsilon if o.epsilon is not None else (o.scale or 1.0) / 100
            for o in outcomes]


def pareto_hull(problem: Problem, nfe=10000, population=100, epsilons=None,
                rng=None, log=None, **moea):
    """Step one, against a model: both boundary searches, and the hull
    they bound between them."""
    seeds = np.random.SeedSequence(rng if rng is not None else 0).spawn(2)
    common = dict(nfe=nfe, population=population, epsilons=epsilons, log=log, **moea)
    Xmax, Ymax, hmax = boundary_front(problem, -1, rng=seeds[0], **common)
    Xmin, Ymin, hmin = boundary_front(problem, +1, rng=seeds[1], **common)
    return Hull(maximal=Ymax, minimal=Ymin, outcomes=problem.outcomes,
                maximal_inputs=Xmax, minimal_inputs=Xmin,
                history={'maximal': hmax, 'minimal': hmin})


def hull_from_points(points, outcomes=(), inputs=None):
    """Step one, against a cloud: the boundary of a set of outcome
    vectors already in hand.

    The same two fronts, read off a sample instead of searched for. It
    is the weaker instrument — a sample's boundary is only as far out as
    the sample reached — but it is the one that applies to a generator
    whose outputs are not a function of a parameter box, and it is what
    lets a symbolic scenario generator be scored on this method's own
    terms.

    Repeated outcome vectors are collapsed first, and that is not
    housekeeping. A hull is a set of boundary *points*; a sampled cloud
    hits the same point many times (a discrete generator hits it very
    often), and a hull carrying twenty copies of one corner has a
    minimum pairwise distance of zero, which silently turns step two's
    maximin into an arbitrary choice among ties. The MOEA path does not
    need this — its epsilon-archive keeps one solution per box by
    construction — which is exactly why it has to be done here.
    """
    p = np.asarray(points, dtype=float)
    _, first = np.unique(p, axis=0, return_index=True)
    keep = np.sort(first)
    p, inputs = p[keep], None if inputs is None else np.asarray(inputs)[keep]
    hi, lo = nondominated(-p), nondominated(p)
    return Hull(maximal=p[hi], minimal=p[lo], outcomes=outcomes,
                maximal_inputs=None if inputs is None else inputs[hi],
                minimal_inputs=None if inputs is None else inputs[lo])


# --- step two: the maximin spread ----------------------------------------

def maximin(points, k, exhaustive_limit=2_000_000, rng=None):
    """Step two: the k points whose closest pair is as far apart as
    possible.

    Exhaustive while the number of subsets allows it — which is the
    normal case, because step one hands over tens of candidates, not
    thousands — and a farthest-point greedy start followed by steepest-
    ascent swaps beyond that. The greedy start alone is the standard
    2-approximation; the swap pass is what closes most of the rest of
    the gap, and `exhaustive` in the returned report says which was used
    so a result never claims an optimality it did not prove.
    """
    p = np.asarray(points, dtype=float)
    n = len(p)
    if k > n:
        raise ValueError(f'asked for {k} scenarios from {n} hull points')
    distinct = len(np.unique(p, axis=0))
    if k > distinct:
        raise ValueError(
            f'asked for {k} scenarios from a boundary with only {distinct} '
            f'distinct points: any choice would repeat one, and every '
            f'criterion would be measuring a set that contains the same '
            f'scenario twice')
    D = np.linalg.norm(p[:, None, :] - p[None, :, :], axis=-1)

    def closest(idx):
        return min(D[i][j] for i, j in combinations(idx, 2)) if len(idx) > 1 else 0.0

    if comb(n, k) <= exhaustive_limit:
        best, best_val = None, -np.inf
        for subset in combinations(range(n), k):
            value = closest(subset)
            if value > best_val:
                best, best_val = subset, value
        return list(best), {'separation': best_val, 'exhaustive': True}

    rng = np.random.default_rng(rng)
    start = int(np.unravel_index(np.argmax(D), D.shape)[0])
    chosen = [start]
    while len(chosen) < k:
        rest = [i for i in range(n) if i not in chosen]
        chosen.append(max(rest, key=lambda i: min(D[i][j] for j in chosen)))
    value = closest(chosen)
    improved = True
    while improved:
        improved = False
        for slot in range(k):
            for candidate in range(n):
                if candidate in chosen:
                    continue
                trial = list(chosen)
                trial[slot] = candidate
                if (v := closest(trial)) > value:
                    chosen, value, improved = trial, v, True
    return sorted(chosen), {'separation': value, 'exhaustive': False}


# --- the method ----------------------------------------------------------

def scenario_search(problem=None, k=4, hull=None, scale=None, name='scenario search',
                    **step_one):
    """The method end to end: bound the reachable outcome space, then
    spread k scenarios over that boundary.

    Pass a `Problem` and step one runs the model; pass a `hull` (from
    `hull_from_points`, say) and step one is taken as already done.
    """
    if hull is None:
        if problem is None:
            raise ValueError('scenario_search needs a problem or a hull')
        hull = pareto_hull(problem, **step_one)
    outcomes = hull.outcomes or (problem.outcomes if problem else ())
    points = hull.points
    if scale is None:
        scale = scales(outcomes, points)
    picked, report = maximin(normalise(points, scale), k)
    inputs = hull.inputs
    return Scenarios(
        name=name, outputs=points[picked], outcomes=outcomes,
        inputs=None if inputs is None else inputs[picked],
        parameters=tuple(problem.space.names) if problem else (),
        note=('maximin separation {:.4f}{}'.format(
            report['separation'], '' if report['exhaustive'] else ' (heuristic)'))
    ), hull
