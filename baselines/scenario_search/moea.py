"""epsilon-NSGA-II: the search that draws the boundary in step one.

The paper runs its many-objective search with the epsilon-NSGA-II of
Kollat and Reed, through Platypus and the EMA Workbench. Neither is a
dependency here — this is a direct implementation of the same algorithm
against numpy, so the baseline runs wherever the engine does and its
behaviour is inspectable rather than configured.

epsilon-NSGA-II is NSGA-II with three additions, and all three matter
for what step one is asked to do:

  * an **epsilon-dominance archive**. Objective space is cut into boxes
    of side epsilon and at most one solution survives per box, so the
    front comes back at a stated resolution instead of as a thousand
    points that differ in the fourth decimal. Step two then chooses
    among tens of candidates, not thousands, which is what makes its
    exhaustive search affordable.
  * **epsilon-progress**: a run is making progress only while it is
    reaching boxes it has not reached before. Improvements within a box
    are noise, and on a stochastic model there is always noise.
  * **adaptive population sizing with restarts**: when progress stalls,
    the population is rebuilt around the archive at four times its size.
    On a model with a long flat ridge — Schelling's happiness plateau is
    one — this is what gets the search off the ridge.

Everything is minimisation internally; `directions` negates what should
be maximised on the way in and back out, because a boundary search runs
the same algorithm twice in opposite directions.
"""

import numpy as np


# --- domination ----------------------------------------------------------

def dominates(a, b):
    """True where `a` dominates `b` under minimisation."""
    return bool(np.all(a <= b) and np.any(a < b))


def nondominated(F):
    """Indices of the non-dominated rows of `F` (minimisation)."""
    n = len(F)
    keep = np.ones(n, dtype=bool)
    for i in range(n):
        if not keep[i]:
            continue
        for j in range(n):
            if i != j and keep[j] and dominates(F[j], F[i]):
                keep[i] = False
                break
    return np.flatnonzero(keep)


def nondominated_sort(F):
    """The rows of `F` as NSGA-II fronts: a list of index arrays, the
    first front non-dominated, each later one non-dominated once the
    earlier fronts are removed."""
    n = len(F)
    dominated_by = [[] for _ in range(n)]
    counts = np.zeros(n, dtype=int)
    for i in range(n):
        for j in range(i + 1, n):
            if dominates(F[i], F[j]):
                dominated_by[i].append(j)
                counts[j] += 1
            elif dominates(F[j], F[i]):
                dominated_by[j].append(i)
                counts[i] += 1
    fronts, current = [], np.flatnonzero(counts == 0)
    while len(current):
        fronts.append(current)
        nxt = []
        for i in current:
            for j in dominated_by[i]:
                counts[j] -= 1
                if counts[j] == 0:
                    nxt.append(j)
        current = np.array(nxt, dtype=int)
    return fronts


def crowding_distance(F):
    """NSGA-II crowding distance over one front: the perimeter of the
    box its neighbours span, with the extremes held at infinity so the
    ends of a front are never discarded."""
    n, m = F.shape
    d = np.zeros(n)
    for k in range(m):
        order = np.argsort(F[:, k], kind='stable')
        lo, hi = F[order[0], k], F[order[-1], k]
        d[order[0]] = d[order[-1]] = np.inf
        if hi - lo <= 0:
            continue
        d[order[1:-1]] += (F[order[2:], k] - F[order[:-2], k]) / (hi - lo)
    return d


# --- the epsilon-box archive ---------------------------------------------

class Archive:
    """The epsilon-dominance archive, and the thing that knows whether
    the run is still getting anywhere.

    A solution is placed in the box `floor(f / epsilon)`. A box is kept
    only while no other occupied box dominates it, and within one box
    the solution nearer the box's own corner wins — so the archive is a
    front at the stated resolution, not a front plus its jitter.
    """

    def __init__(self, epsilons):
        self.epsilons = np.asarray(epsilons, dtype=float)
        self.solutions = []          # decision vectors
        self.objectives = []         # objective vectors (minimisation)
        self.boxes = []              # integer box coordinates
        self.progress = 0            # epsilon-progress counter

    def __len__(self):
        return len(self.solutions)

    def _box(self, f):
        return np.floor(np.asarray(f, dtype=float) / self.epsilons).astype(int)

    def add(self, x, f):
        """Offer one evaluated solution. Returns True if it was kept."""
        box = self._box(f)
        for i, other in enumerate(self.boxes):
            if np.array_equal(box, other):
                # same box: keep whichever sits nearer the box corner
                corner = box * self.epsilons
                if (np.linalg.norm(f - corner)
                        < np.linalg.norm(self.objectives[i] - corner)):
                    self.solutions[i], self.objectives[i] = np.array(x), np.array(f)
                    return True
                return False
            if dominates(other, box):
                return False
        # this box is new and undominated: that is epsilon-progress
        keep = [i for i, other in enumerate(self.boxes)
                if not dominates(box, other)]
        self.solutions = [self.solutions[i] for i in keep]
        self.objectives = [self.objectives[i] for i in keep]
        self.boxes = [self.boxes[i] for i in keep]
        self.solutions.append(np.array(x))
        self.objectives.append(np.array(f))
        self.boxes.append(box)
        self.progress += 1
        return True

    def arrays(self):
        if not self.solutions:
            return np.empty((0, 0)), np.empty((0, 0))
        return np.array(self.solutions), np.array(self.objectives)


# --- variation -----------------------------------------------------------

def sbx(p1, p2, lower, upper, rng, probability=1.0, eta=15.0):
    """Simulated binary crossover, Platypus/Deb defaults."""
    c1, c2 = p1.copy(), p2.copy()
    if rng.random() > probability:
        return c1, c2
    for k in range(len(p1)):
        if rng.random() > 0.5 or abs(p1[k] - p2[k]) < 1e-14:
            continue
        x1, x2 = min(p1[k], p2[k]), max(p1[k], p2[k])
        lo, hi = lower[k], upper[k]
        u = rng.random()
        beta = 1.0 + 2.0 * (x1 - lo) / (x2 - x1)
        alpha = 2.0 - beta ** -(eta + 1.0)
        betaq = ((u * alpha) ** (1.0 / (eta + 1.0)) if u <= 1.0 / alpha
                 else (1.0 / (2.0 - u * alpha)) ** (1.0 / (eta + 1.0)))
        y1 = 0.5 * (x1 + x2 - betaq * (x2 - x1))
        beta = 1.0 + 2.0 * (hi - x2) / (x2 - x1)
        alpha = 2.0 - beta ** -(eta + 1.0)
        betaq = ((u * alpha) ** (1.0 / (eta + 1.0)) if u <= 1.0 / alpha
                 else (1.0 / (2.0 - u * alpha)) ** (1.0 / (eta + 1.0)))
        y2 = 0.5 * (x1 + x2 + betaq * (x2 - x1))
        if rng.random() <= 0.5:
            y1, y2 = y2, y1
        c1[k], c2[k] = np.clip([y1, y2], lo, hi)
    return c1, c2


def polynomial_mutation(x, lower, upper, rng, probability=None, eta=20.0):
    """Polynomial mutation, Platypus/Deb defaults (1/n per variable)."""
    y = x.copy()
    probability = 1.0 / len(x) if probability is None else probability
    for k in range(len(x)):
        if rng.random() > probability:
            continue
        lo, hi = lower[k], upper[k]
        if hi - lo <= 0:
            continue
        u = rng.random()
        d1, d2 = (y[k] - lo) / (hi - lo), (hi - y[k]) / (hi - lo)
        if u <= 0.5:
            delta = (2.0 * u + (1.0 - 2.0 * u)
                     * (1.0 - d1) ** (eta + 1.0)) ** (1.0 / (eta + 1.0)) - 1.0
        else:
            delta = 1.0 - (2.0 * (1.0 - u) + 2.0 * (u - 0.5)
                           * (1.0 - d2) ** (eta + 1.0)) ** (1.0 / (eta + 1.0))
        y[k] = float(np.clip(y[k] + delta * (hi - lo), lo, hi))
    return y


# --- the algorithm -------------------------------------------------------

def eps_nsga2(evaluate, lower, upper, epsilons, directions,
              nfe=10000, population=100, rng=None,
              injection=4, stall=20, log=None):
    """Run epsilon-NSGA-II and return `(decisions, objectives, history)`.

    `evaluate(vector) -> outcome vector` is the model. `directions` is
    +1 per objective to minimise and -1 to maximise; the returned
    objectives are in the caller's own orientation, never the negated
    internal one.

    `stall` is the number of generations without epsilon-progress that
    triggers a restart, and `injection` the multiple of the archive size
    the population is rebuilt at.
    """
    rng = np.random.default_rng(rng)
    lower, upper = np.asarray(lower, float), np.asarray(upper, float)
    directions = np.asarray(directions, float)
    epsilons = np.asarray(epsilons, float)
    d = len(lower)

    used = 0
    history = []

    def score(x):
        nonlocal used
        used += 1
        return np.asarray(evaluate(x), dtype=float) * directions

    P = lower + rng.random((population, d)) * (upper - lower)
    F = np.array([score(x) for x in P])
    archive = Archive(epsilons)
    for x, f in zip(P, F):
        archive.add(x, f)

    last_progress, generation = archive.progress, 0
    since_progress = 0

    while used < nfe:
        generation += 1
        fronts = nondominated_sort(F)
        rank = np.empty(len(F), dtype=int)
        crowd = np.empty(len(F))
        for r, front in enumerate(fronts):
            rank[front] = r
            crowd[front] = crowding_distance(F[front])

        def tournament():
            i, j = rng.integers(len(P), size=2)
            if rank[i] != rank[j]:
                return P[i] if rank[i] < rank[j] else P[j]
            return P[i] if crowd[i] >= crowd[j] else P[j]

        children = []
        while len(children) < len(P) and used + len(children) < nfe:
            c1, c2 = sbx(tournament(), tournament(), lower, upper, rng)
            children.append(polynomial_mutation(c1, lower, upper, rng))
            if len(children) < len(P):
                children.append(polynomial_mutation(c2, lower, upper, rng))
        if not children:
            break
        children = np.array(children)
        child_F = np.array([score(x) for x in children])
        for x, f in zip(children, child_F):
            archive.add(x, f)

        # environmental selection over parents + children
        union_P = np.vstack([P, children])
        union_F = np.vstack([F, child_F])
        chosen = []
        for front in nondominated_sort(union_F):
            if len(chosen) + len(front) <= len(P):
                chosen.extend(front.tolist())
            else:
                room = len(P) - len(chosen)
                order = np.argsort(-crowding_distance(union_F[front]))
                chosen.extend(front[order[:room]].tolist())
                break
        P, F = union_P[chosen], union_F[chosen]

        # epsilon-progress, and the restart it gates
        if archive.progress > last_progress:
            last_progress, since_progress = archive.progress, 0
        else:
            since_progress += 1
        history.append({'nfe': used, 'archive': len(archive),
                        'progress': archive.progress})
        if log and generation % log == 0:
            print(f'  gen {generation:>4}  nfe {used:>6}  '
                  f'archive {len(archive):>4}  progress {archive.progress}',
                  flush=True)

        if since_progress >= stall and used < nfe:
            size = max(population, min(injection * max(len(archive), 1), nfe - used))
            seeds, _ = archive.arrays()
            fresh = [seeds[i % len(seeds)] if len(seeds) else
                     lower + rng.random(d) * (upper - lower)
                     for i in range(size)]
            fresh = [f if i < len(seeds) else
                     polynomial_mutation(f, lower, upper, rng, probability=1.0)
                     for i, f in enumerate(fresh)]
            P = np.array(fresh[:max(1, min(size, nfe - used))])
            F = np.array([score(x) for x in P])
            for x, f in zip(P, F):
                archive.add(x, f)
            since_progress = 0

    X, Y = archive.arrays()
    return X, (Y * directions if len(Y) else Y), history
