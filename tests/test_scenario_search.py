"""The scenario-search baseline, checked against the paper it implements.

`baselines/scenario_search/` is an independent implementation of the
method of Steinmann et al. (2025) — the thing polyscene is to be tested
against — so the first question any suite over it has to answer is
whether it is the same method. The authors published their data and
their notebook (MIT), and `reference/` carries both: their two Pareto
fronts, their 3000-run parameter sweep, and the criterion values their
notebook printed. Everything under "the paper's own numbers" below
asserts this package reproduces those.

Eleven of the twelve published criterion values reproduce exactly. The
twelfth does not, and the disagreement is asserted here rather than
tolerated: the notebook fixes each method's polygon vertex order by
hand, and for `scenario matrices` the order it chose traces a
self-intersecting quadrilateral, whose two triangles cancel. That is a
lower area than the four points enclose. The assertion below pins both
numbers — theirs and ours — so that if this package ever drifts, it
drifts loudly.

The rest of the suite is the ordinary contract: the MOEA finds a front
it can be checked against analytically, maximin is exhaustive when it
says it is, the Schelling model behaves like Schelling's, and the
bridge refuses to invent a distance along an axis nobody gave it one
for.
"""

import json
import os
import sys
import unittest

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, 'baselines'))

from scenario_search import (Hull, Outcome, Parameter, Problem,  # noqa: E402
                             Scenarios, Space, bridge, clustering, compare,
                             comprehensiveness, generic_archetypes,
                             hull_from_points, kmeans, maximin, nearest_run,
                             normalise, nondominated, polygon_area,
                             replicated, scales, scenario_matrices,
                             scenario_search, score, shoelace, ring, table)
from scenario_search.criteria import diversity, plausibility  # noqa: E402
from scenario_search.moea import (crowding_distance, dominates,  # noqa: E402
                                  eps_nsga2, nondominated_sort)
from scenario_search import cameo_sim, schelling  # noqa: E402

REFERENCE = os.path.join(REPO, 'baselines', 'scenario_search', 'reference')
OUTCOMES = (Outcome('n_patches'), Outcome('happiness', scale=1.0))


def load(name):
    return np.genfromtxt(os.path.join(REFERENCE, f'{name}.csv'),
                         delimiter=',', names=True)


def columns(table, names=('n_patches', 'happiness')):
    return np.column_stack([table[n] for n in names])


def published():
    with open(os.path.join(REFERENCE, 'published.json')) as f:
        return json.load(f)


def reference_hull(outcomes=OUTCOMES):
    return Hull(maximal=columns(load('pareto_max')),
                minimal=columns(load('pareto_min')), outcomes=outcomes)


class ThePapersOwnNumbers(unittest.TestCase):
    """This package against the values the authors' notebook printed."""

    @classmethod
    def setUpClass(cls):
        cls.pub = published()
        cls.hull = reference_hull()
        cls.cloud = columns(load('sweep'))
        cls.scale = scales(OUTCOMES, cls.hull.points)
        cls.sets = [Scenarios(name=name, outputs=points, outcomes=OUTCOMES)
                    for name, points in cls.pub['scenarios'].items()]

    def test_hull_area_is_the_papers(self):
        """The hull is a curve up one front and back down the other, so
        its area is read in that order and not re-sorted."""
        self.assertAlmostEqual(self.hull.area(), self.pub['pareto_hull_area'],
                               places=6)

    def test_maximin_picks_the_papers_scenarios(self):
        """Step two, on the paper's own step-one output: the same four
        hull points, and the same separation.

        Both indicators are max-normalised here because that is what the
        notebook's `normalize(norm='max')` does. Declaring happiness's
        scale as 1.0 — the principled reading of a share — selects the
        same four points and differs only in the fourth decimal of the
        separation, which the next assertion pins.
        """
        max_normed = (Outcome('n_patches'), Outcome('happiness'))
        hull = reference_hull(max_normed)
        scale = scales(max_normed, hull.points)
        picked, report = maximin(normalise(hull.points, scale), self.pub['k'])
        self.assertEqual(picked, self.pub['maximin_indices'])
        self.assertAlmostEqual(report['separation'],
                               self.pub['maximin_separation'], places=9)
        self.assertTrue(report['exhaustive'])
        np.testing.assert_allclose(
            hull.points[picked], self.pub['scenarios']['scenario search'])

    def test_maximin_under_a_declared_share_scale(self):
        picked, report = maximin(normalise(self.hull.points, self.scale),
                                 self.pub['k'])
        self.assertEqual(picked, self.pub['maximin_indices'])
        self.assertAlmostEqual(report['separation'], 0.6844629485, places=9)

    def test_diversity_matches_every_published_value(self):
        for s in self.sets:
            with self.subTest(method=s.name):
                _, mean = diversity(normalise(s.outputs, self.scale))
                self.assertAlmostEqual(
                    mean, self.pub['criteria']['diversity'][s.name], places=9)

    def test_plausibility_matches_every_published_value(self):
        cloud = normalise(self.cloud, self.scale)
        for s in self.sets:
            with self.subTest(method=s.name):
                _, adjusted, _ = plausibility(normalise(s.outputs, self.scale),
                                              cloud)
                self.assertAlmostEqual(
                    adjusted, self.pub['criteria']['plausibility'][s.name],
                    places=9)

    def test_generic_archetypes_are_the_only_unreachable_set(self):
        """The paper's headline about archetypes: three of its four
        named futures are past the plausibility threshold, and no other
        method has one."""
        scores, _ = compare(self.sets, self.cloud, self.hull,
                            outcomes=OUTCOMES, scale=self.scale)
        by_name = {s.name: s for s in scores}
        self.assertEqual(by_name['generic archetypes'].implausible, 3)
        for name in ('scenario search', 'scenario matrices', 'clustering'):
            self.assertEqual(by_name[name].implausible, 0)

    def test_comprehensiveness_matches_three_of_four(self):
        scores, _ = compare(self.sets, self.cloud, self.hull,
                            outcomes=OUTCOMES, scale=self.scale)
        by_name = {s.name: s.comprehensiveness for s in scores}
        for name in ('scenario search', 'generic archetypes', 'clustering'):
            with self.subTest(method=name):
                self.assertAlmostEqual(
                    by_name[name], self.pub['criteria']['comprehensiveness'][name],
                    places=1)

    def test_scenario_matrices_polygon_is_the_documented_disagreement(self):
        """The one number that does not reproduce, and why.

        The notebook orders these four points C, A, B, D, and edges C-A
        and B-D cross. A crossing quadrilateral encloses two triangles
        of opposite sign, so its shoelace area is their difference —
        13.90 — where the four points actually enclose 17.42. All four
        are on their own convex hull, so there is no reading under which
        the smaller figure is the area they span.
        """
        p = np.array(self.pub['scenarios']['scenario matrices'])
        self.assertAlmostEqual(shoelace(p[[2, 0, 1, 3]]),
                               self.pub['criteria']['polygon_area']['scenario matrices'],
                               places=6)
        self.assertAlmostEqual(polygon_area(p), 17.41755006, places=6)
        self.assertEqual(len(ring(p)), 4)          # convex position
        scores, _ = compare(self.sets, self.cloud, self.hull,
                            outcomes=OUTCOMES, scale=self.scale)
        matrices = next(s for s in scores if s.name == 'scenario matrices')
        self.assertAlmostEqual(matrices.comprehensiveness, 23.3, places=1)

    def test_the_papers_ranking_survives_that_correction(self):
        """The correction changes a number, not the conclusion: scenario
        search still leads on diversity and coverage at no cost in
        plausibility, and matrices are still last on coverage."""
        scores, _ = compare(self.sets, self.cloud, self.hull,
                            outcomes=OUTCOMES, scale=self.scale)
        by_name = {s.name: s for s in scores}
        search = by_name['scenario search']
        others = [s for s in scores if s.name != 'scenario search']
        self.assertTrue(all(search.diversity > s.diversity for s in others))
        self.assertTrue(all(search.comprehensiveness > s.comprehensiveness
                            for s in others))
        self.assertGreater(search.plausibility, 0.98)
        self.assertEqual(min(scores, key=lambda s: s.comprehensiveness).name,
                         'scenario matrices')


class Geometry(unittest.TestCase):

    def test_shoelace_on_a_known_polygon(self):
        self.assertAlmostEqual(
            shoelace([(3, 4), (5, 11), (12, 8), (9, 5), (5, 6)]), 30.0)

    def test_ring_gives_the_convex_hull_area_in_convex_position(self):
        square = np.array([(0, 0), (1, 1), (1, 0), (0, 1)])
        self.assertAlmostEqual(polygon_area(square), 1.0)

    def test_ring_is_order_independent(self):
        p = np.array([(0, 0), (2, 0), (2, 1), (0, 1)])
        areas = {round(polygon_area(p[list(o)]), 9)
                 for o in ((0, 1, 2, 3), (3, 1, 0, 2), (2, 0, 3, 1))}
        self.assertEqual(areas, {2.0})

    def test_degenerate_sets_have_no_area(self):
        self.assertEqual(polygon_area([(1.0, 2.0)]), 0.0)
        self.assertEqual(polygon_area([(1.0, 2.0), (3.0, 4.0)]), 0.0)
        self.assertAlmostEqual(polygon_area([(0, 0), (1, 1), (2, 2)]), 0.0)


class Domination(unittest.TestCase):

    def test_dominates(self):
        self.assertTrue(dominates(np.array([1., 2.]), np.array([1., 3.])))
        self.assertFalse(dominates(np.array([1., 2.]), np.array([1., 2.])))
        self.assertFalse(dominates(np.array([1., 3.]), np.array([2., 2.])))

    def test_nondominated_sort_layers_a_hand_case(self):
        F = np.array([[1., 1.], [2., 2.], [3., 3.], [1., 5.], [5., 1.]])
        fronts = nondominated_sort(F)
        self.assertEqual(sorted(fronts[0].tolist()), [0])
        self.assertEqual(sorted(fronts[1].tolist()), [1, 3, 4])
        self.assertEqual(sorted(fronts[2].tolist()), [2])

    def test_extremes_of_a_front_are_never_crowded_out(self):
        d = crowding_distance(np.array([[0., 3.], [1., 2.], [2., 1.], [3., 0.]]))
        self.assertEqual([np.isinf(d[0]), np.isinf(d[-1])], [True, True])
        self.assertTrue(np.all(np.isfinite(d[1:-1])))

    def test_nondominated_in_both_directions(self):
        """One point is best on both counts going down; going up, three
        are mutually incomparable and the origin is beaten by all."""
        p = np.array([[0., 0.], [1., 1.], [0.5, 2.], [2., 0.5]])
        self.assertEqual(sorted(nondominated(p).tolist()), [0])
        self.assertEqual(sorted(nondominated(-p).tolist()), [1, 2, 3])


class TheSearch(unittest.TestCase):
    """The MOEA against a front that can be written down."""

    def test_it_finds_an_analytic_front(self):
        """A convex bi-objective problem whose front is f2 = 1 - sqrt(f1)
        exactly. The epsilon-archive should sit on it and span it."""
        def zdt1(x):
            g = 1 + 9 * float(np.mean(x[1:]))
            return np.array([x[0], g * (1 - np.sqrt(x[0] / g))])

        _, Y, _ = eps_nsga2(zdt1, [0.] * 6, [1.] * 6, epsilons=[0.03, 0.03],
                            directions=[1, 1], nfe=8000, population=60, rng=1)
        self.assertGreater(len(Y), 10)
        error = np.abs(Y[:, 1] - (1 - np.sqrt(Y[:, 0])))
        self.assertLess(error.max(), 0.02)
        self.assertLess(Y[:, 0].min(), 0.1)
        self.assertGreater(Y[:, 0].max(), 0.85)

    def test_a_declared_epsilon_is_what_the_archive_uses(self):
        """The resolution is stated by the indicator, not inferred from
        its scale — and setting it below a stochastic model's own noise
        is the failure the docstring warns about, so it has to be
        reachable from the outcome declaration."""
        from scenario_search.method import default_epsilons
        self.assertEqual(default_epsilons(schelling.OUTCOMES), [1.0, 0.02])
        self.assertEqual(
            default_epsilons((Outcome('open_count'), Outcome('share', scale=1.0))),
            [0.01, 0.01])
        self.assertEqual(default_epsilons((Outcome('x', scale=50.0, epsilon=5.0),)),
                         [5.0])

    def test_a_coarser_epsilon_gives_a_smaller_archive(self):
        def front(x):
            return np.array([x[0], 1 - x[0]])
        sizes = []
        for epsilon in (0.02, 0.2):
            _, Y, _ = eps_nsga2(front, [0.], [1.], [epsilon, epsilon], [1, 1],
                                nfe=1500, population=20, rng=0)
            sizes.append(len(Y))
        self.assertGreater(sizes[0], sizes[1])
        self.assertLessEqual(sizes[1], 12)          # ~1/0.2 boxes on the line

    def test_the_archive_keeps_one_solution_per_box(self):
        def flat(x):
            return np.array([x[0], 1 - x[0]])
        _, Y, _ = eps_nsga2(flat, [0.], [1.], epsilons=[0.1, 0.1],
                            directions=[1, 1], nfe=600, population=20, rng=0)
        boxes = {tuple(np.floor(y / 0.1).astype(int)) for y in Y}
        self.assertEqual(len(boxes), len(Y))

    def test_direction_flips_which_end_is_found(self):
        def line(x):
            return np.array([x[0], x[0]])
        _, high, _ = eps_nsga2(line, [0.], [1.], [0.01, 0.01], [-1, -1],
                               nfe=400, population=20, rng=0)
        _, low, _ = eps_nsga2(line, [0.], [1.], [0.01, 0.01], [1, 1],
                              nfe=400, population=20, rng=0)
        self.assertGreater(high[:, 0].max(), 0.95)
        self.assertLess(low[:, 0].min(), 0.05)


class Maximin(unittest.TestCase):

    def test_it_maximises_the_closest_pair_not_the_sum(self):
        """Three points at the corners of a square plus a cluster in one
        corner: the sum-of-distances answer would take two from the
        cluster, the maximin answer takes the corners."""
        p = np.array([[0., 0.], [0., 1.], [1., 0.], [1., 1.],
                      [0.99, 0.99], [0.98, 1.0]])
        picked, report = maximin(p, 4)
        self.assertEqual(picked, [0, 1, 2, 3])
        self.assertAlmostEqual(report['separation'], 1.0)

    def test_the_heuristic_agrees_with_the_exhaustive_answer(self):
        rng = np.random.default_rng(4)
        p = rng.random((14, 2))
        exact, exact_report = maximin(p, 4)
        approximate, approximate_report = maximin(p, 4, exhaustive_limit=1)
        self.assertTrue(exact_report['exhaustive'])
        self.assertFalse(approximate_report['exhaustive'])
        self.assertAlmostEqual(approximate_report['separation'],
                               exact_report['separation'], places=9)
        self.assertEqual(approximate, exact)

    def test_it_refuses_to_repeat_a_scenario(self):
        p = np.array([[0., 0.], [1., 1.], [0., 0.], [1., 1.]])
        with self.assertRaises(ValueError) as caught:
            maximin(p, 3)
        self.assertIn('distinct', str(caught.exception))


class TheHull(unittest.TestCase):

    def test_a_cloud_hull_is_both_fronts(self):
        """Six points arranged so that both fronts have three members
        and neither is a single dominating corner."""
        cloud = np.array([[0., 3.], [1., 1.], [3., 0.],
                          [2., 2.], [1., 3.], [3., 1.]])
        hull = hull_from_points(cloud)
        self.assertEqual(sorted(hull.minimal.tolist()),
                         sorted([[0., 3.], [1., 1.], [3., 0.]]))
        self.assertEqual(sorted(hull.maximal.tolist()),
                         sorted([[2., 2.], [1., 3.], [3., 1.]]))
        # and the ring through them is the closed curve, min front up,
        # max front back down
        self.assertEqual(len(hull.points), 6)

    def test_repeated_points_collapse(self):
        """A discrete generator hits the same outcome many times, and a
        hull carrying copies has a minimum pairwise distance of zero."""
        cloud = np.array([[0., 0.]] * 20 + [[1., 1.]] * 20 + [[0., 1.]])
        hull = hull_from_points(cloud)
        self.assertEqual(len(np.unique(hull.points, axis=0)), len(hull.points))

    def test_the_hull_keeps_its_own_order(self):
        """Re-sorting the boundary by angle cuts the corners off a
        non-convex hull and inflates every coverage figure measured
        against it — the paper's own hull is non-convex."""
        hull = reference_hull()
        self.assertGreater(hull.area(), polygon_area(hull.points))


class TheModel(unittest.TestCase):
    """Schelling, behaving like Schelling."""

    def test_a_seed_fixes_a_run(self):
        a = schelling.model(density=0.5, homophily=4, seed=7)
        b = schelling.model(density=0.5, homophily=4, seed=7)
        c = schelling.model(density=0.5, homophily=4, seed=8)
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_a_tolerant_full_city_settles_segregated_and_content(self):
        out = [schelling.model(density=0.95, homophily=3, seed=s)
               for s in range(5)]
        self.assertGreater(np.mean([o['happiness'] for o in out]), 0.95)
        self.assertLess(np.mean([o['n_patches'] for o in out]), 15)

    def test_an_empty_city_cannot_satisfy_anyone(self):
        out = [schelling.model(density=0.05, homophily=8, seed=s)
               for s in range(5)]
        self.assertLess(np.mean([o['happiness'] for o in out]), 0.05)
        self.assertGreater(np.mean([o['n_patches'] for o in out]), 20)

    def test_patches_are_counted_across_the_torus_edge(self):
        grid = [schelling.EMPTY] * 25
        for cell in (0, 4, 20, 24):        # the four corners of a 5x5 torus:
            grid[cell] = 0                 # all eight-connected through the wrap
        self.assertEqual(schelling.count_patches(grid, 5, 5), 1)

    def test_unlike_neighbours_are_separate_patches(self):
        grid = [schelling.EMPTY] * 25
        grid[12], grid[13] = 0, 1
        self.assertEqual(schelling.count_patches(grid, 5, 5), 2)

    def test_the_corners_of_the_uncertainty_box_reproduce_the_paper(self):
        """The paper's scenario-matrix corners, within a stochastic
        model's own spread of its published single runs."""
        expected = {(0.05, 3): (40.0, 0.0), (0.05, 8): (47.0, 0.0),
                    (0.95, 3): (5.0, 1.0), (0.95, 8): (12.0, 0.0047)}
        for (density, homophily), (patches, happiness) in expected.items():
            with self.subTest(density=density, homophily=homophily):
                runs = [schelling.model(density=density, homophily=homophily,
                                        seed=s) for s in range(5)]
                self.assertAlmostEqual(np.mean([r['n_patches'] for r in runs]),
                                       patches, delta=12)
                self.assertAlmostEqual(np.mean([r['happiness'] for r in runs]),
                                       happiness, delta=0.1)


class TheSpace(unittest.TestCase):

    def test_an_integer_parameter_reaches_the_model_as_one(self):
        space = Space((Parameter('d', 0.05, 0.95),
                       Parameter('h', 3, 8, integer=True)))
        self.assertEqual(space.kwargs([0.5, 4.7]), {'d': 0.5, 'h': 5})
        np.testing.assert_array_equal(space.cast([[0.5, 4.7], [0.1, 3.2]]),
                                      [[0.5, 5.0], [0.1, 3.0]])

    def test_a_latin_hypercube_stratifies_every_parameter(self):
        space = Space((Parameter('a', 0.0, 1.0), Parameter('b', 0.0, 10.0)))
        points = space.sample(50, 0)
        for column, upper in zip(points.T, (1.0, 10.0)):
            counts = np.histogram(column, bins=50, range=(0, upper))[0]
            self.assertTrue(np.all(counts == 1))

    def test_replication_averages_and_does_not_reuse_a_seed(self):
        seen = []

        def noisy(x, seed=None):
            seen.append(seed)
            return {'y': float(seed)}

        averaged = replicated(noisy, n=4, seed=100)
        self.assertEqual(averaged(x=1), {'y': (100 + 101 + 102 + 103) / 4})
        self.assertEqual(averaged(x=1), {'y': (104 + 105 + 106 + 107) / 4})
        self.assertEqual(len(set(seen)), 8)


class Alternatives(unittest.TestCase):

    def test_scenario_matrices_are_the_corners_of_the_box(self):
        space = Space((Parameter('a', 0.0, 1.0), Parameter('b', 2.0, 4.0)))
        problem = Problem(space=space, outcomes=(Outcome('u'), Outcome('v')),
                          model=lambda a, b: {'u': a + b, 'v': a * b})
        sets = scenario_matrices(problem)
        self.assertEqual(sorted(sets.inputs.tolist()),
                         [[0., 2.], [0., 4.], [1., 2.], [1., 4.]])

    def test_a_matrix_over_many_uncertainties_is_still_two_by_two(self):
        """A matrix over d uncertainties has 2^d cells; over six that is
        64, which is not a scenario set and cannot be compared with one
        of four. The analyst picks two and the rest sit at midpoints."""
        space = Space((Parameter('a', 0.0, 1.0), Parameter('b', 0.0, 10.0),
                       Parameter('c', -1.0, 1.0)))
        problem = Problem(space=space, outcomes=(Outcome('u'), Outcome('v')),
                          model=lambda a, b, c: {'u': a + b, 'v': c})
        sets = scenario_matrices(problem, axes=('a', 'c'))
        self.assertEqual(len(sets), 4)
        self.assertEqual(sorted({row[1] for row in sets.inputs.tolist()}), [5.0])
        self.assertEqual(sorted({(row[0], row[2]) for row in sets.inputs.tolist()}),
                         [(0.0, -1.0), (0.0, 1.0), (1.0, -1.0), (1.0, 1.0)])
        self.assertIn('a x c', sets.note)

    def test_archetypes_are_the_product_of_named_levels(self):
        sets = generic_archetypes((Outcome('u'), Outcome('v')),
                                  {'u': [1.0, 2.0], 'v': [10.0, 20.0]})
        self.assertEqual(sorted(sets.outputs.tolist()),
                         [[1., 10.], [1., 20.], [2., 10.], [2., 20.]])

    def test_kmeans_recovers_separated_clusters(self):
        rng = np.random.default_rng(0)
        truth = np.array([[0., 0.], [10., 10.], [0., 10.]])
        cloud = np.vstack([c + rng.normal(0, 0.2, (40, 2)) for c in truth])
        centres, _, _ = kmeans(cloud, 3, rng=0)
        found = sorted(map(tuple, np.round(centres).tolist()))
        self.assertEqual(found, sorted(map(tuple, truth.tolist())))

    def test_clustering_lands_inside_the_cloud_not_on_its_edge(self):
        """Why clustering loses coverage: a centre is a mean, and a mean
        of a populated region is never at its boundary."""
        rng = np.random.default_rng(1)
        cloud = rng.random((300, 2))
        sets = clustering(cloud, k=4, outcomes=(Outcome('u', scale=1.0),
                                                Outcome('v', scale=1.0)), rng=0)
        self.assertTrue(np.all(sets.outputs > 0.05))
        self.assertTrue(np.all(sets.outputs < 0.95))


class EndToEnd(unittest.TestCase):
    """The method against a model whose boundary can be written down.

    `u = a + b`, `v = a - b` over the unit square is an affine map, so
    the reachable region is exactly the square's image: the diamond with
    corners (0,0), (1,1), (1,-1) and (2,0). Both fronts are known, the
    hull area is known, and the four most separated points on it are the
    four corners.
    """

    @staticmethod
    def problem():
        return Problem(
            space=Space((Parameter('a', 0.0, 1.0), Parameter('b', 0.0, 1.0))),
            outcomes=(Outcome('u', scale=2.0), Outcome('v', scale=1.0)),
            model=lambda a, b: {'u': a + b, 'v': a - b})

    def test_the_method_finds_the_corners_of_a_known_region(self):
        sets, hull = scenario_search(self.problem(), k=4, nfe=1200,
                                     population=40, rng=3,
                                     epsilons=[0.02, 0.02])
        self.assertEqual(len(sets), 4)
        self.assertEqual(sets.outcome_names, ['u', 'v'])
        corners = np.array([[0., 0.], [1., 1.], [1., -1.], [2., 0.]])
        for corner in corners:
            with self.subTest(corner=corner.tolist()):
                self.assertLess(
                    np.linalg.norm(sets.outputs - corner, axis=1).min(), 0.15)
        self.assertAlmostEqual(hull.area(), 2.0, delta=0.15)   # the diamond

    def test_the_hull_is_the_two_fronts_of_that_region(self):
        hull = scenario_search(self.problem(), k=3, nfe=800, population=30,
                               rng=1, epsilons=[0.05, 0.05])[1]
        self.assertGreater(len(hull.maximal), 1)
        self.assertGreater(len(hull.minimal), 1)
        # nothing on either front escapes the reachable diamond
        for u, v in hull.points:
            self.assertLessEqual(abs(v), u + 1e-6)
            self.assertLessEqual(abs(v), 2 - u + 1e-6)

    def test_reported_inputs_are_the_ones_the_model_was_given(self):
        problem = Problem(
            space=Space((Parameter('a', 0.0, 1.0),
                         Parameter('n', 1, 5, integer=True))),
            outcomes=(Outcome('u', scale=6.0), Outcome('v', scale=1.0)),
            model=lambda a, n: {'u': a + n, 'v': a - n / 5})
        sets, _ = scenario_search(problem, k=3, nfe=600, population=30, rng=0,
                                  epsilons=[0.05, 0.05])
        np.testing.assert_array_equal(sets.inputs[:, 1],
                                      np.round(sets.inputs[:, 1]))
        self.assertEqual(sets.parameters, ('a', 'n'))
        self.assertIn('a', sets.table().split('\n')[0])

    def test_a_score_row_carries_its_own_detail(self):
        cloud = np.array([[0., 0.], [1., 1.], [1., -1.], [2., 0.], [1., 0.]])
        hull = hull_from_points(cloud)
        outs = (Outcome('u', scale=2.0), Outcome('v', scale=1.0))
        sets = Scenarios(name='corners', outputs=cloud[:4], outcomes=outs)
        row = score(sets, cloud, hull, scales(outs, cloud))
        self.assertEqual(len(row.pairwise), 6)          # 4 choose 2
        self.assertEqual(len(row.distances), 4)
        self.assertEqual(row.implausible, 0)
        self.assertEqual(row.plausibility, 1.0)         # every point is in
        self.assertIn('corners', table([row]))

    def test_comprehensiveness_is_a_ratio_of_areas(self):
        square = np.array([[0., 0.], [1., 0.], [1., 1.], [0., 1.]])
        self.assertAlmostEqual(comprehensiveness(square / 2, 1.0), 25.0)
        self.assertEqual(comprehensiveness(square, 0.0), 0.0)

    def test_nearest_run_maps_an_outcome_back_to_a_setting(self):
        cloud = np.array([[0., 0.], [10., 1.], [20., 2.]])
        inputs = np.array([[0.1, 3.], [0.5, 4.], [0.9, 5.]])
        setting, outcome = nearest_run(cloud, inputs, (11.0, 1.1),
                                       outcomes=(Outcome('u'), Outcome('v')))
        np.testing.assert_array_equal(setting, [0.5, 4.])
        np.testing.assert_array_equal(outcome, [10., 1.])


class TheCameoSimulator(unittest.TestCase):
    """The surrogate, and the two things that make it usable as one:
    it obeys the board's own ladder, and it reads a telling the way
    `encodings-v3/features.lp` reads one."""

    def test_a_seed_fixes_a_telling(self):
        a = cameo_sim.run(0.6, 0.5, 0.5, 0.3, 0.2, seed=4)[1]
        b = cameo_sim.run(0.6, 0.5, 0.5, 0.3, 0.2, seed=4)[1]
        c = cameo_sim.run(0.6, 0.5, 0.5, 0.3, 0.2, seed=5)[1]
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_no_beat_strikes_from_a_rung_it_has_not_climbed(self):
        """The ladder is the one hard constraint the surrogate keeps: a
        coercive beat may reach at most two rungs above where the pair
        currently stands, third-party entries included."""
        for seed in range(300):
            beats, _ = cameo_sim.run(0.95, 0.5, 0.9, 0.5, 0.3, horizon=10,
                                     seed=seed)
            rung = {p: cameo_sim.OPENING.get(p, 0) for p in cameo_sim.PAIRS}
            for beat in beats:
                if beat['sign'] == 'pos':
                    self.assertLessEqual(beat['intensity'],
                                         min(4, rung[beat['pair']] + 2))
                    rung[beat['pair']] = min(3, rung[beat['pair']] + 1)
                else:
                    rung[beat['pair']] = max(0, rung[beat['pair']] - 1)

    def test_stance_drift_is_always_even(self):
        """The topic stores its ladder fluent both ways round, so one
        pair moving one rung registers as two directed shifts. Every
        value the engine has ever emitted on this axis is even, and the
        surrogate has to match that or the two clouds do not align."""
        for seed in range(200):
            drift = cameo_sim.model(0.5, 0.5, 0.5, 0.3, 0.4, seed=seed)
            self.assertEqual(drift['net_stance_drift'] % 2, 0)

    def test_a_third_power_widens_the_dyads_and_the_cast(self):
        """world.lp:113 makes every pair of involved agents interact, so
        a three-power beat touches three dyads, not one."""
        bilateral = [cameo_sim.model(0.5, 0.9, 0.5, 0.0, 0.1, seed=s)
                     for s in range(60)]
        drawn_in = [cameo_sim.model(0.5, 0.9, 0.5, 0.6, 0.1, seed=s)
                    for s in range(60)]
        self.assertGreater(np.mean([f['dyads_touched'] for f in drawn_in]),
                           np.mean([f['dyads_touched'] for f in bilateral]))
        self.assertGreater(np.mean([f['cast_size'] for f in drawn_in]),
                           np.mean([f['cast_size'] for f in bilateral]))

    def test_escalation_moves_the_board_the_way_it_says(self):
        quiet = [cameo_sim.model(0.05, 0.5, 0.5, 0.2, 0.05, seed=s)
                 for s in range(60)]
        loud = [cameo_sim.model(0.95, 0.5, 0.5, 0.2, 0.05, seed=s)
                for s in range(60)]
        self.assertGreater(np.mean([f['coercive_beats'] for f in loud]),
                           np.mean([f['coercive_beats'] for f in quiet]))
        self.assertGreater(np.mean([f['net_stance_drift'] for f in loud]),
                           np.mean([f['net_stance_drift'] for f in quiet]))

    def test_the_counts_are_bounded_by_the_horizon(self):
        for horizon in (5, 7, 10):
            f = cameo_sim.model(0.5, 0.5, 0.5, 0.3, 0.3, horizon=horizon, seed=1)
            self.assertEqual(f['story_length'], horizon)
            self.assertEqual(f['coercive_beats'] + f['conciliatory_beats'],
                             horizon)
            self.assertLessEqual(f['class_variety'], horizon)

    def test_its_cloud_overlaps_the_engines_without_containing_it(self):
        """The comparison is only meaningful if the two clouds meet, and
        only interesting because neither contains the other."""
        import glob
        axes = ('coercive_beats', 'conciliatory_beats')
        rows = []
        for i, point in enumerate(cameo_sim.SPACE.sample(120, 0)):
            rows.append([cameo_sim.model(**cameo_sim.SPACE.kwargs(point),
                                         seed=i)[a] for a in axes])
        simulated = np.array(rows)
        admitted = bridge.cloud(sorted(glob.glob(os.path.join(
            REPO, 'experiments', 'horizon-sweep-2026-v3', 'results',
            '*.ledger.json'))), axes)
        for j in range(2):
            with self.subTest(axis=axes[j]):
                self.assertLess(simulated[:, j].min(), admitted[:, j].max())
                self.assertGreater(simulated[:, j].max(), admitted[:, j].min())
        # the surrogate reaches further out than the world's own tellings
        self.assertGreater(simulated.max(), admitted.max())


class TheBridge(unittest.TestCase):
    """polyscene runs read as points, and the refusals that keep the
    reading honest."""

    LEDGER = {'spread': ['protagonist'],
              'features': {'cast_size': [2, 3, 4, 3],
                           'dyads_touched': [4, 5, 7, 5],
                           'protagonist': ['iran', 'china', 'iran', 'ukraine']}}

    def test_it_reads_a_ledger(self):
        features = bridge.read_features(self.LEDGER)
        self.assertEqual(bridge.numeric_axes(features),
                         ['cast_size', 'dyads_touched'])
        np.testing.assert_array_equal(
            bridge.points(self.LEDGER, ('cast_size', 'dyads_touched')),
            [[2, 4], [3, 5], [4, 7], [3, 5]])

    def test_it_reads_scenario_objects(self):
        class Telling:
            def __init__(self, features):
                self.features = features
        tellings = [Telling({'a': 1, 'b': 2}), Telling({'a': 3, 'b': 4})]
        np.testing.assert_array_equal(bridge.points(tellings, ('a', 'b')),
                                      [[1, 2], [3, 4]])

    def test_a_symbolic_axis_needs_a_coding(self):
        with self.assertRaises(ValueError) as caught:
            bridge.points(self.LEDGER, ('protagonist',))
        self.assertIn('coding', str(caught.exception))
        coding = {'protagonist': bridge.ordinal(['iran', 'china', 'ukraine'])}
        np.testing.assert_array_equal(
            bridge.points(self.LEDGER, ('protagonist',), coding),
            [[0.], [1.], [0.], [2.]])

    def test_an_unknown_axis_says_what_is_available(self):
        with self.assertRaises(KeyError) as caught:
            bridge.points(self.LEDGER, ('no_such_axis',))
        self.assertIn('cast_size', str(caught.exception))

    def test_a_contest_compares_sets_of_the_same_size(self):
        rng = np.random.default_rng(2)
        cloud = {'features': {'a': list(rng.integers(0, 10, 60).astype(float)),
                              'b': list(rng.integers(0, 10, 60).astype(float))}}
        engine = {'features': {'a': [4., 5., 5., 6., 4., 5.],
                               'b': [4., 5., 4., 5., 5., 6.]}}
        scores, detail = bridge.contest(engine, [cloud, engine], ('a', 'b'), k=3)
        self.assertEqual(detail['k'], 3)
        by_name = {s.name: s for s in scores}
        self.assertEqual(len(by_name['polyscene'].pairwise), 3)   # 3 choose 2
        self.assertEqual(len(by_name['scenario search'].pairwise), 3)
        # a set drawn from the middle of the cloud cannot out-cover its edge
        self.assertGreater(by_name['scenario search'].comprehensiveness,
                           by_name['polyscene'].comprehensiveness)
        self.assertGreater(by_name['scenario search'].diversity,
                           by_name['polyscene'].diversity)

    def test_a_run_smaller_than_k_is_refused(self):
        engine = {'features': {'a': [1., 2.], 'b': [1., 2.]}}
        with self.assertRaises(ValueError):
            bridge.contest(engine, [engine], ('a', 'b'), k=4)

    def test_the_shipped_horizon_sweep_can_be_contested(self):
        """The end-to-end path on real engine output: six shipped runs
        as the admitted cloud, the h7 run under test."""
        import glob
        ledgers = sorted(glob.glob(os.path.join(
            REPO, 'experiments', 'horizon-sweep-2026-v3', 'results',
            '*.ledger.json')))
        self.assertTrue(ledgers, 'the shipped horizon sweep is missing')
        engine = next(l for l in ledgers if 'h7' in l)
        scores, detail = bridge.contest(engine, ledgers,
                                        ('dyads_touched', 'net_stance_drift'),
                                        k=4)
        self.assertEqual({s.name for s in scores},
                         {'polyscene', 'scenario search', 'clustering'})
        self.assertEqual(len(detail['cloud']), 120)
        by_name = {s.name: s for s in scores}
        # every telling is by construction something the world admits
        self.assertEqual(by_name['polyscene'].plausibility, 1.0)
        self.assertEqual(by_name['polyscene'].implausible, 0)


if __name__ == '__main__':
    unittest.main()
