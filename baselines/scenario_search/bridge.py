"""The door polyscene comes in through: a run's tellings read as points
in outcome space, so the engine and the paper's method can be asked the
same question on the same terms.

Scenario search is posed over a *simulation* model — a box of uncertain
parameters, a mapping to numeric indicators, a sweep to establish what
is attainable. polyscene has none of those. It has a world model, a
solver, and a set of tellings each carrying a `feature(Axis, Value)`
vector. What the two share is the only thing the criteria actually
need: **points in an outcome space, and evidence about which points are
attainable**.

So the translation is:

    the paper                        polyscene
    ------------------------------   ----------------------------------
    uncertainty space                the world the topic declares
    a parameter setting              a telling
    outcome indicators               chosen feature axes
    the 3000-run parameter sweep     the tellings the world admits
    the Pareto hull                  the boundary of that cloud
    a scenario                       a telling, read on those axes

and once a run is a cloud of points, `method.hull_from_points` gives
the boundary, `method.maximin` gives the spread, and every criterion in
`criteria.py` applies unchanged. `contest` does all of that in one
call: it takes the engine's own set and the cloud the world admits, has
scenario search choose k scenarios from the same cloud, and scores both.

The comparison is meaningful precisely because the two methods then
choose from the *same* admissible set. Any difference is a difference
in what they are choosing FOR: polyscene picks by its objective stack
and bans repeats on the spread axes; scenario search picks the corners
of the reachable region and spreads over them. Neither is the other's
approximation, and the table is the honest way to see where they part.

Two of the paper's four methods do not transfer, and pretending they do
would be the easiest way to make the engine look good:

  * **scenario matrices** need a box of uncertain *inputs* to take the
    corners of. polyscene has a world, not a parameter box. It is not
    reported rather than being reported as zero.
  * **generic archetypes** need an analyst to name outcome levels a
    priori. That is a live option here — pass `archetypes=` and it is
    included — but it is the analyst's input, not the engine's, so it
    is off unless asked for.

**clustering** does transfer, and is included by default: k-means over
the admitted cloud is exactly as available to a symbolic generator as
to a simulation sweep.
"""

import json
from pathlib import Path

import numpy as np

from .alternatives import clustering, generic_archetypes
from .criteria import compare
from .method import Scenarios, hull_from_points, maximin, normalise, scales
from .space import Outcome


# --- reading a run -------------------------------------------------------

def read_features(source):
    """`{axis: [value, one per telling]}` from whatever a run left
    behind: a `ScenarioSet`, a list of `Scenario`, a ledger dict, or the
    path to a ledger JSON file.

    Every one of those is the same read-out — features.lp emits
    `feature(Axis, Value)` per telling and the ledger transposes it — so
    this package never needs polyscene imported to read a run.
    """
    if isinstance(source, (str, Path)):
        source = json.loads(Path(source).read_text())
    if isinstance(source, dict):
        return source['features'] if 'features' in source else source
    if hasattr(source, 'features') and callable(source.features):
        return source.features()
    tellings = list(source)
    axes = sorted({a for s in tellings for a in s.features})
    return {a: [s.features.get(a) for s in tellings] for a in axes}


def numeric_axes(features):
    """The axes whose value is a number in every telling — the ones
    that can be a coordinate without an analyst first saying what the
    distance along them means."""
    return sorted(a for a, values in features.items()
                  if values and all(isinstance(v, (int, float))
                                    and not isinstance(v, bool) for v in values))


def ordinal(order):
    """A coding for a symbolic axis, from the order the analyst puts
    its values in: `ordinal(['tragic', 'hollow', 'bittersweet',
    'sweet'])`."""
    return {value: float(i) for i, value in enumerate(order)}


def code(values, coding=None, axis='?'):
    """Feature values as numbers.

    Numeric axes pass through. A symbolic axis needs a coding, and this
    refuses to invent one: an arbitrary order over `{mediated, mutual,
    imposed}` would put a made-up distance into every criterion, and
    every number downstream would inherit it silently.
    """
    out = []
    for v in values:
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            out.append(float(v))
        elif coding and v in coding:
            out.append(float(coding[v]))
        else:
            raise ValueError(
                f"axis {axis!r} has the non-numeric value {v!r} and no coding "
                f"for it. Pass coding={{{axis!r}: ordinal([...])}} naming the "
                f"order its values sit in, or choose a numeric axis.")
    return out


def points(source, axes, coding=None):
    """A run as an (n x len(axes)) array of outcome points."""
    features = read_features(source)
    coding = coding or {}
    missing = [a for a in axes if a not in features]
    if missing:
        raise KeyError(f'axes not in this run: {missing}; '
                       f'available: {sorted(features)}')
    columns = [code(features[a], coding.get(a), a) for a in axes]
    return np.array(columns, dtype=float).T


def cloud(sources, axes, coding=None):
    """The attainability evidence: every telling from every run given,
    stacked.

    This is polyscene's parameter sweep. What goes in decides what
    plausibility means, exactly as the density of the paper's sweep
    decides it there — a cloud of four tellings makes every method look
    implausible together, and a cloud that enumerates what the world
    admits makes the criterion bite.
    """
    stacked = [points(s, axes, coding) for s in
               (sources if isinstance(sources, (list, tuple)) else [sources])]
    return np.vstack([s for s in stacked if len(s)])


def outcomes(axes, scales=None):
    """The axes as `Outcome`s: a declared scale where the caller knows
    one, and max-normalisation from the data otherwise."""
    scales = scales or {}
    return tuple(Outcome(a, scale=scales.get(a)) for a in axes)


def as_scenarios(source, axes, name='polyscene', coding=None, scales_=None,
                 note=''):
    """One polyscene run as a scenario set the criteria can score."""
    return Scenarios(name=name, outputs=points(source, axes, coding),
                     outcomes=outcomes(axes, scales_), note=note)


# --- the comparison ------------------------------------------------------

def contest(engine, admitted, axes, k=None, coding=None, scales_=None,
            archetypes=None, threshold=0.05, rng=0, name='polyscene',
            with_clustering=True):
    """Put a polyscene run and scenario search on the same three
    criteria, choosing from the same admissible space.

    `engine` is the run under test; `admitted` is the cloud of tellings
    the world admits (any number of runs, including `engine` itself);
    `axes` names the outcome space both are read on.

    `k` is how many scenarios each method is asked for, and it applies
    to *every* method including the engine's: a set of twenty and a set
    of four are not comparable on any of the three criteria — more
    points means more pairs to average diversity down, and a larger
    polygon to claim coverage with. It defaults to the size of the
    engine's own set. Where the engine returned more than `k`, the
    first `k` are taken, which is what asking it for `k` would have
    given: a run hands its tellings back in the order its objective
    stack ranked them.

    Returns `(scores, detail)` — the score rows, and the hull, scale and
    generated sets behind them.
    """
    engine_set = as_scenarios(engine, axes, name=name, coding=coding,
                              scales_=scales_)
    space = cloud(admitted, axes, coding)
    k = k or len(engine_set)
    if k < len(engine_set):
        engine_set = Scenarios(
            name=engine_set.name, outputs=engine_set.outputs[:k],
            outcomes=engine_set.outcomes,
            note=f'first {k} of {len(engine_set)} tellings, in rank order')
    elif k > len(engine_set):
        raise ValueError(f'asked for {k} scenarios from a run of '
                         f'{len(engine_set)} tellings')
    outs = outcomes(axes, scales_)

    hull = hull_from_points(space, outcomes=outs)
    scale = scales(outs, space, engine_set.outputs)
    picked, report = maximin(normalise(hull.points, scale), k)
    search = Scenarios(
        name='scenario search', outputs=hull.points[picked], outcomes=outs,
        note='maximin separation {:.4f}{} over a {}-telling cloud'.format(
            report['separation'], '' if report['exhaustive'] else ' (heuristic)',
            len(space)))

    sets = [engine_set, search]
    if with_clustering:
        sets.append(clustering(space, k=k, outcomes=outs, scale=scale, rng=rng))
    if archetypes:
        sets.append(generic_archetypes(outs, archetypes))

    scores, scale = compare(sets, space, hull, outcomes=outs, scale=scale,
                            threshold=threshold)
    return scores, {'hull': hull, 'scale': scale, 'cloud': space, 'sets': sets,
                    'axes': tuple(axes), 'k': k}
