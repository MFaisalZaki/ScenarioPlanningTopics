"""scenario_search — an independent implementation of the scenario
search method of Steinmann et al. (2025), as a baseline to test a
scenario generator against.

    Steinmann, P., Verstegen, J., van Voorn, G., Roman, S., &
    Ligtenberg, A. (2025). Scenario search: finding diverse, plausible
    and comprehensive scenario sets for complex systems.
    Socio-Environmental Systems Modelling, 7, 18823.
    https://sesmo.org/article/view/18823

The method in one line: bound the outcome space a model can reach, then
spread k scenarios over that boundary. `method.py` carries the argument
for why the order matters, and the module docstrings under it say what
each piece is for.

Two things ship alongside the method, and both are the point of having
it here. The three **alternatives** it was compared against
(`alternatives.py`) and the three **criteria** it was judged on
(`criteria.py`) are what let any *other* generator be put in the same
comparison — including one that is not a parameterised simulation at
all. `bridge.py` is that door: it reads a polyscene run's tellings as
points in outcome space, builds the boundary from the tellings the
world admits, and runs scenario search over the same space the engine
generated in, so the two answer the same question on the same terms.

The implementation is checked against the authors' own published
numbers: `reference/` holds their Pareto sets, their parameter sweep,
and the criterion values from their notebook, and `tests/` asserts this
package reproduces them. See README.md for what matches and what does
not.
"""

from .alternatives import (clustering, generic_archetypes, kmeans,
                           nearest_run, scenario_matrices)
from .criteria import Score, comprehensiveness, compare, diversity, plausibility, score, table
from .geometry import polygon_area, ring, shoelace
from .method import (Hull, Scenarios, boundary_front, hull_from_points,
                     maximin, normalise, pareto_hull, scales, scenario_search)
from .moea import eps_nsga2, nondominated
from .space import Outcome, Parameter, Problem, Space, replicated

__all__ = [
    'Space', 'Parameter', 'Outcome', 'Problem', 'replicated',
    'pareto_hull', 'boundary_front', 'hull_from_points', 'maximin',
    'scenario_search', 'Hull', 'Scenarios', 'scales', 'normalise',
    'scenario_matrices', 'generic_archetypes', 'clustering', 'kmeans',
    'nearest_run',
    'diversity', 'plausibility', 'comprehensiveness', 'score', 'compare',
    'table', 'Score',
    'eps_nsga2', 'nondominated', 'shoelace', 'ring', 'polygon_area',
]
