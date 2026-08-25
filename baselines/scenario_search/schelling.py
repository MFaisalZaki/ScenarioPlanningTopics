"""The paper's case study: Schelling's segregation model, and the
problem statement scenario search is run over it with.

Schelling is the right test bed for the method for the same reason it
is the standard teaching example of a complex system: two parameters,
emergent macro-behaviour that neither of them names, and a mapping from
input to outcome that is neither monotone nor single-valued. That last
property is what the comparison turns on — the corners of the input box
do not map to the corners of the outcome space, so a scenario matrix
built on the inputs has no claim on the range of the outputs.

The reference implementation (steipatr/scenario-search, MIT) builds this
on Mesa. This is a direct reimplementation against numpy, for two
reasons: the reference targets a Mesa API that no longer exists
(`neighbor_iter`, `position_agent`), and the sequential-activation inner
loop is the whole cost of a run, so it is worth writing where it can be
seen.

The semantics are the reference's, deliberately including the parts a
fresh implementation would do differently:

  * a 30x30 torus, `density` of cells occupied, half of each type;
  * random sequential activation, agents moving *during* the sweep, so
    an agent's decision sees the moves already made this step;
  * an unhappy agent (fewer than `homophily` like neighbours in its
    Moore neighbourhood) relocates to a uniformly random empty cell;
  * `happiness` is the share of agents that were content at the moment
    they were activated in the final step, not a recount afterwards;
  * the run halts as soon as every activated agent was content, or at
    100 steps.

The one deliberate departure is patch counting. The reference labels
connected components on a flat grid and then merges labels across the
edges pairwise, which does not merge transitively; here components are
found on the torus directly, which is what both are trying to measure.
"""

import random

import numpy as np

from .space import Outcome, Parameter, Problem, Space

EMPTY = -1


def _neighbourhood(height, width):
    """For every cell, the flat indices of its eight torus neighbours,
    as plain tuples — this table is read once per agent per step, and
    the inner loop wants integers, not array scalars."""
    offsets = [(-1, -1), (-1, 0), (-1, 1), (0, -1),
               (0, 1), (1, -1), (1, 0), (1, 1)]
    return [tuple(((r + dr) % height) * width + (c + dc) % width
                  for dr, dc in offsets)
            for r in range(height) for c in range(width)]


_CACHE = {}


def neighbourhood(height, width):
    if (height, width) not in _CACHE:
        _CACHE[(height, width)] = _neighbourhood(height, width)
    return _CACHE[(height, width)]


def count_patches(grid, height, width):
    """Connected components of like agents on the torus, summed over
    types — the paper's segregation indicator.

    A patch is a maximal set of same-type occupied cells connected
    through the Moore neighbourhood. Few large patches means a
    segregated city; many small ones means a mixed one.
    """
    nbrs = neighbourhood(height, width)
    seen = [False] * len(grid)
    patches = 0
    for start in range(len(grid)):
        if seen[start] or grid[start] == EMPTY:
            continue
        patches += 1
        kind, stack, seen[start] = grid[start], [start], True
        while stack:
            for j in nbrs[stack.pop()]:
                if not seen[j] and grid[j] == kind:
                    seen[j] = True
                    stack.append(j)
    return patches


def run(density, homophily, height=30, width=30, minority_pc=0.5,
        max_steps=100, seed=None):
    """One run of the model: the outcome indicators, and the final grid.

    Written against Python lists rather than numpy arrays on purpose.
    The sweep is inherently sequential — an agent decides against the
    board its neighbours have already moved on — so this loop runs
    seven hundred times a step and cannot be vectorised; at that size
    numpy's per-element overhead costs more than its arithmetic saves.
    The empty cells are held as a list plus an index into it, so
    choosing and swapping one is constant time instead of the linear
    rebuild the obvious set-based spelling would pay for on every move.
    """
    rng = random.Random(seed)
    cells = height * width
    nbrs = neighbourhood(height, width)

    grid = [EMPTY] * cells
    agents, empties, slot = [], [], [-1] * cells
    for cell in range(cells):
        if rng.random() < density:
            grid[cell] = 1 if rng.random() < minority_pc else 0
            agents.append(cell)
        else:
            slot[cell] = len(empties)
            empties.append(cell)

    n_agents = len(agents)
    if n_agents == 0:
        return ({'n_patches': 0.0, 'happiness': 0.0, 'n_steps': 0.0,
                 'n_agents': 0.0}, grid, (height, width))

    threshold, steps, happy = int(homophily), 0, 0
    shuffle, randrange = rng.shuffle, rng.randrange
    while steps < max_steps:
        steps += 1
        happy = 0
        shuffle(agents)
        for index in range(n_agents):
            position = agents[index]
            kind = grid[position]
            similar = 0
            for j in nbrs[position]:
                if grid[j] == kind:
                    similar += 1
            if similar >= threshold:
                happy += 1
                continue
            if not empties:
                continue
            pick = randrange(len(empties))
            target = empties[pick]
            grid[position], grid[target] = EMPTY, kind
            empties[pick] = position           # the vacated cell takes the
            slot[position] = pick              # moved-to cell's slot
            slot[target] = -1
            agents[index] = target
        if happy == n_agents:
            break

    return ({'n_patches': float(count_patches(grid, height, width)),
             'happiness': happy / n_agents,
             'n_steps': float(steps),
             'n_agents': float(n_agents)},
            grid, (height, width))


def model(density, homophily, seed=None, **kwargs):
    """The model as scenario search consumes it: parameters in, outcome
    indicators out."""
    outcomes, _, _ = run(density, homophily, seed=seed, **kwargs)
    return outcomes


def final_grid(density, homophily, seed=None, **kwargs):
    """The end state of one run as a 2-D array, for looking at."""
    _, grid, (height, width) = run(density, homophily, seed=seed, **kwargs)
    return np.array(grid, dtype=int).reshape(height, width)


#: The paper's uncertainty space: occupancy from near-empty to
#: near-full, and a like-neighbour threshold from 3 to 8 out of 8.
SPACE = Space((Parameter('density', 0.05, 0.95),
               Parameter('homophily', 3, 8, integer=True)))

#: The two outcome indicators, with the two quantities the method needs
#: stated rather than inferred.
#:
#: The patch count has no natural ceiling and takes its scale from the
#: data; happiness is a share and already has one, which is why the
#: paper leaves it alone. The epsilons say what counts as the same
#: scenario: a city is not a different city for a tenth of a patch, and
#: two percentage points of contentment is about the finest difference
#: an analyst reads off a segregation map. Both sit above the noise a
#: ten-run mean of this model still carries, which is what keeps
#: epsilon-progress meaningful and the restarts firing.
OUTCOMES = (Outcome('n_patches', epsilon=1.0),
            Outcome('happiness', scale=1.0, epsilon=0.02))


def problem(replications=10, seed=0):
    """The case study as a `Problem`, every evaluation averaged over
    `replications` runs."""
    from .space import replicated
    return Problem(space=SPACE, outcomes=OUTCOMES,
                   model=replicated(model, n=replications, seed=seed))
