"""Two pieces of plane geometry the criteria need, kept apart from them
because both are ordinary facts about points rather than claims about
scenarios.

`ring` is the load-bearing one. Comprehensiveness is the area of the
polygon a scenario set spans, and a polygon is a *sequence* — the same
four points give 76.1 in one order and 0.0 in another, because a
self-crossing quadrilateral encloses two triangles of opposite sign
that cancel. The reference notebook fixes the order by hand, once, per
method. Sorting the points by angle about their own centroid does the
same thing generically, and reproduces every ordering that notebook
chose.
"""

import numpy as np


def shoelace(points):
    """The signed-area-magnitude of the polygon through `points` in the
    order given."""
    p = np.asarray(points, dtype=float)
    if len(p) < 3:
        return 0.0
    x, y = p[:, 0], p[:, 1]
    return float(abs(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y)) / 2)


def ring(points):
    """`points` reordered into a simple polygon: counter-clockwise by
    angle about the centroid, ties broken by distance from it.

    For points in convex position this is the convex hull, so it is the
    largest area the set can enclose. For a set with an interior point
    it is the star-shaped polygon about the centroid, which is the
    honest reading — an interior scenario adds no coverage, and this
    ordering is the one that does not let it subtract any either.
    """
    p = np.asarray(points, dtype=float)
    if len(p) < 3:
        return p
    centre = p.mean(axis=0)
    offset = p - centre
    angle = np.arctan2(offset[:, 1], offset[:, 0])
    radius = np.hypot(offset[:, 0], offset[:, 1])
    return p[np.lexsort((radius, angle))]


def polygon_area(points):
    """The area a set of points spans, ordered for it first."""
    return shoelace(ring(points))
