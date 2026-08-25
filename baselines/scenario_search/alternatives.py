"""The three methods scenario search is compared against, and the
k-means behind one of them.

They are here because the paper's claim is comparative: each of these
gets one or two of the three criteria and gives up the rest, and the
argument for the two-step procedure is that it need not. Reimplemented
rather than cited, so the comparison runs on the same model, the same
normalisation and the same criteria as the method under test.

  **scenario matrices** — the 2x2 (or 2^d) corners of the *input*
  space, the standard practitioner's grid. Every point is producible,
  so plausibility is near perfect; but the corners of input space need
  not map anywhere near the corners of outcome space, and on a
  non-monotone model they routinely map close together.

  **generic archetypes** — fixed narrative extremes named in *outcome*
  space by the analyst, before and independently of any model run
  ("high segregation, high happiness"). Diverse and comprehensive by
  fiat, and with no reason at all to be attainable.

  **clustering** — k-means over a parameter sweep, one scenario per
  cluster centre. Every centre lies in the middle of a populated region
  so plausibility is good, and for exactly that reason nothing lands
  near the edge: clustering is a summary of where the model's outputs
  are *dense*, and a scenario set wants to know where they *end*.
"""

from itertools import product

import numpy as np

from .method import Scenarios, normalise, scales
from .space import Outcome


def scenario_matrices(problem, axes=None, corners=None,
                      name='scenario matrices'):
    """The 2x2 matrix: the corners of the two uncertainties the analyst
    judges most important, with everything else held at its midpoint.

    `axes` names those two parameters. It matters that this is two and
    not all of them: a matrix over d uncertainties has 2^d cells, and on
    a six-parameter space that is a set of 64 — which is not a scenario
    set, and cannot be compared with one of four on any criterion here.
    Choosing the two is the analyst's judgement, and it is the step the
    method is known for.

    Leave `axes` unset on a two-parameter space and it is the whole box,
    which is the paper's own case.
    """
    space = problem.space
    if corners is None:
        names = list(space.names)
        if axes is None:
            axes = tuple(names[:2]) if len(names) > 2 else tuple(names)
        chosen = [names.index(a) for a in axes]
        middle = [(p.lower + p.upper) / 2 for p in space.parameters]
        corners = []
        for cell in product(*[(space.parameters[i].lower,
                               space.parameters[i].upper) for i in chosen]):
            row = list(middle)
            for i, value in zip(chosen, cell):
                row[i] = value
            corners.append(row)
    corners = np.asarray(corners, dtype=float)
    outputs = problem.evaluate_many(corners)
    return Scenarios(name=name, outputs=outputs, outcomes=problem.outcomes,
                     inputs=space.cast(corners), parameters=tuple(space.names),
                     note=('2x2 on ' + ' x '.join(axes) if axes
                           else 'corners of the uncertainty space'))


def generic_archetypes(outcomes, levels, name='generic archetypes'):
    """Narrative extremes named in outcome space, one per combination of
    the given per-indicator levels. No model is consulted, which is the
    whole point of the method and the whole of its risk."""
    outputs = np.array(list(product(*[levels[o.name if isinstance(o, Outcome)
                                             else o] for o in outcomes])),
                       dtype=float)
    return Scenarios(name=name, outputs=outputs, outcomes=outcomes,
                     note='named a priori; attainability not consulted')


def kmeans(points, k, rng=0, restarts=10, iterations=300, tol=1e-9):
    """Lloyd's algorithm from a k-means++ start, best of `restarts`.

    Written out rather than imported so the baseline carries no
    scikit-learn dependency and its result is reproducible from a seed
    alone.
    """
    X = np.asarray(points, dtype=float)
    rng = np.random.default_rng(rng)
    best, best_inertia = None, np.inf
    for _ in range(restarts):
        centres = [X[rng.integers(len(X))]]
        for _ in range(k - 1):
            d2 = np.min([np.sum((X - c) ** 2, axis=1) for c in centres], axis=0)
            total = d2.sum()
            probability = d2 / total if total > 0 else np.full(len(X), 1 / len(X))
            centres.append(X[rng.choice(len(X), p=probability)])
        centres = np.array(centres)
        for _ in range(iterations):
            labels = np.argmin(((X[:, None, :] - centres[None]) ** 2).sum(-1), axis=1)
            moved = np.array([X[labels == j].mean(axis=0) if np.any(labels == j)
                              else X[rng.integers(len(X))] for j in range(k)])
            shift = float(np.abs(moved - centres).max())
            centres = moved
            if shift < tol:
                break
        labels = np.argmin(((X[:, None, :] - centres[None]) ** 2).sum(-1), axis=1)
        inertia = float(sum(((X[labels == j] - centres[j]) ** 2).sum()
                            for j in range(k)))
        if inertia < best_inertia:
            best, best_inertia = (centres, labels), inertia
    return best[0], best[1], best_inertia


def clustering(cloud, k=4, outcomes=(), inputs=None, parameters=(),
               scale=None, rng=0, name='clustering'):
    """k-means over a sweep of the model, one scenario per cluster
    centre — reported in the outcomes' own units, and mapped back to the
    nearest swept parameter setting when the sweep's inputs are given."""
    cloud = np.asarray(cloud, dtype=float)
    if scale is None:
        scale = scales(outcomes, cloud)
    centres, labels, _ = kmeans(normalise(cloud, scale), k, rng=rng)
    outputs = centres * scale
    chosen = None
    if inputs is not None:
        inputs = np.asarray(inputs, dtype=float)
        chosen = np.array([inputs[np.linalg.norm(
            normalise(cloud, scale) - c, axis=1).argmin()] for c in centres])
    return Scenarios(name=name, outputs=outputs, outcomes=outcomes,
                     inputs=chosen, parameters=tuple(parameters),
                     note=f'{k} k-means centres over {len(cloud)} sweep runs')


def nearest_run(cloud, inputs, point, scale=None, outcomes=()):
    """The swept parameter setting whose outcome is closest to `point` —
    how a method that names a point in outcome space finds something to
    run."""
    cloud = np.asarray(cloud, dtype=float)
    if scale is None:
        scale = scales(outcomes, cloud)
    i = np.linalg.norm(normalise(cloud, scale) - normalise(point, scale), axis=1).argmin()
    return np.asarray(inputs, dtype=float)[i], cloud[i]
