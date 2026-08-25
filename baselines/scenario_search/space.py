"""The problem statement scenario search is posed over: an uncertainty
space, a set of outcome indicators, and a model that maps one to the
other.

Steinmann et al. pose scenario search over a *simulation* model — a
function from a box of uncertain parameters to a vector of numeric
outcome indicators. Nothing in the method needs more than that, so
nothing here asks for more: a `Model` is any callable taking the
space's parameters by name and returning `{indicator: value}`.

Stochastic models are the normal case (the paper's Schelling model is
one), and the paper handles them by replication — every evaluation is
the mean of ten runs. `replicated()` is that wrapper, kept separate
from the model so the replication count stays a stated experimental
parameter rather than a property of the world.
"""

from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class Parameter:
    """One uncertain input: a name and the range it may take.

    `integer` parameters are searched on the same continuous interval
    and rounded on the way into the model — the paper's homophily
    threshold is an integer count of like neighbours, and a MOEA that
    knows nothing of that would spend its budget on differences the
    model cannot see.
    """
    name: str
    lower: float
    upper: float
    integer: bool = False

    def cast(self, x):
        """A sampled coordinate as the model wants to receive it."""
        x = float(np.clip(x, self.lower, self.upper))
        return int(round(x)) if self.integer else x


@dataclass(frozen=True)
class Outcome:
    """One outcome indicator, and the scale it is read on.

    `scale` is the divisor that puts this indicator on a comparable
    footing with the others before any distance is measured. Leave it
    `None` and the scale is taken from the data (the largest magnitude
    observed), which is what the paper does for its patch count; set it
    where the indicator already has a known one (a fraction is on
    [0, 1] whatever the sample happens to contain, so the paper leaves
    its happiness share untouched).

    The distinction matters: every criterion in `criteria.py` is a
    distance, and a distance between indicators measured in different
    units is only as meaningful as the normalisation under it.

    `epsilon` is the other stated quantity: the resolution step one's
    archive keeps this indicator at — the difference below which two
    scenarios are the same scenario. It is a claim about the indicator,
    not a tuning knob, and on a stochastic model it is the claim that
    matters most: set it below the model's own noise and every replicate
    of one point enters the archive as a new box, so epsilon-progress
    never stalls, the restarts never fire, and the search quietly
    degrades into plain NSGA-II with an unbounded archive. Left unset it
    falls back to a hundredth of the declared scale, which is a
    reasonable default for a share and a meaningless one for a count —
    so a count should say.
    """
    name: str
    scale: float | None = None
    epsilon: float | None = None


@dataclass(frozen=True)
class Space:
    """The uncertainty space: the parameters, in a fixed order."""
    parameters: tuple[Parameter, ...]

    def __post_init__(self):
        object.__setattr__(self, 'parameters', tuple(self.parameters))

    @property
    def names(self):
        return [p.name for p in self.parameters]

    @property
    def lower(self):
        return np.array([p.lower for p in self.parameters], dtype=float)

    @property
    def upper(self):
        return np.array([p.upper for p in self.parameters], dtype=float)

    def __len__(self):
        return len(self.parameters)

    def kwargs(self, vector):
        """A decision vector as the keyword arguments a model takes."""
        return {p.name: p.cast(x) for p, x in zip(self.parameters, vector)}

    def cast(self, vectors):
        """Decision vectors as the model received them.

        A search over an integer parameter moves on the continuous
        interval and the model rounds on the way in, so the vector the
        optimiser holds and the vector that was evaluated are not the
        same. Only the second one is a scenario, and it is the one
        anything downstream should ever see: reporting `homophily
        3.768` names a setting nobody ran.
        """
        v = np.atleast_2d(np.asarray(vectors, dtype=float))
        return np.array([[p.cast(x) for p, x in zip(self.parameters, row)]
                         for row in v], dtype=float)

    def sample(self, n, rng):
        """A Latin hypercube of `n` points — the paper's own sweep
        design, and the sampler behind the attainability cloud every
        plausibility judgement is made against."""
        rng = np.random.default_rng(rng)
        d = len(self.parameters)
        cuts = (rng.permuted(np.tile(np.arange(n), (d, 1)), axis=1).T
                + rng.random((n, d))) / n
        return self.lower + cuts * (self.upper - self.lower)


@dataclass(frozen=True)
class Problem:
    """A space, the indicators read off it, and the model between.

    This is the whole input to scenario search: everything the two
    steps need, and nothing about how they run.
    """
    space: Space
    outcomes: tuple[Outcome, ...]
    model: object = field(repr=False, default=None)

    def __post_init__(self):
        object.__setattr__(self, 'outcomes', tuple(self.outcomes))

    @property
    def outcome_names(self):
        return [o.name for o in self.outcomes]

    def evaluate(self, vector):
        """One decision vector through the model, as an outcome
        vector in the declared indicator order."""
        result = self.model(**self.space.kwargs(vector))
        return np.array([float(result[o.name]) for o in self.outcomes])

    def evaluate_many(self, vectors, progress=None):
        rows = []
        for i, v in enumerate(vectors):
            rows.append(self.evaluate(v))
            if progress and (i + 1) % progress == 0:
                print(f'  ... {i + 1}/{len(vectors)} evaluations', flush=True)
        return np.array(rows)


def replicated(model, n=10, seed=None):
    """`model` averaged over `n` independent runs.

    The paper evaluates every candidate as the mean of ten replications,
    which is what makes an outcome vector a property of the *parameters*
    rather than of one lucky draw. Without it the optimiser in step one
    chases noise: the extreme of a stochastic model is reliably found at
    whichever seed happened to be extreme.
    """
    counter = {'n': 0}

    def wrapped(**kwargs):
        totals = None
        for i in range(n):
            if seed is not None:
                kwargs = dict(kwargs, seed=seed + counter['n'] * n + i)
            out = model(**kwargs)
            if totals is None:
                totals = {k: 0.0 for k in out}
            for k, v in out.items():
                totals[k] += float(v)
        counter['n'] += 1
        return {k: v / n for k, v in totals.items()}

    wrapped.replications = n
    return wrapped
