"""Location of points relative to planar polygons using CGAL."""

import numpy as np
from compas.typing import Int32Array
from compas.typing import PointsLike
from numpy.typing import NDArray

from compas_cgal import _point_in_polygon_2
from compas_cgal import _types_std  # noqa: F401

from ._polygon import PolygonWithHolesLike
from ._polygon import as_points_2
from ._polygon import as_rings

__all__ = ["bounded_side", "points_in_polygon"]


def bounded_side(points: PointsLike, polygon: PolygonWithHolesLike) -> Int32Array:
    """Find the side of a polygon with holes on which each point lies.

    The predicates are exact: a point is reported on the boundary only if it lies on it.

    Parameters
    ----------
    points
        The 2D query points.
    polygon
        The polygon as a `(boundary, holes)` pair of 2D points.

    Returns
    -------
    Int32Array
        Per point `1` inside, `0` on the boundary or on the edge of a hole, `-1` outside.

    Raises
    ------
    ValueError
        If a ring is degenerate or intersects itself, or if points do not have two coordinates.

    """
    return _point_in_polygon_2.bounded_side(as_points_2(points, "points"), as_rings(polygon, "polygon"))


def points_in_polygon(points: PointsLike, polygon: PolygonWithHolesLike) -> NDArray[np.bool_]:
    """Test which points lie strictly inside a polygon with holes.

    Parameters
    ----------
    points
        The 2D query points.
    polygon
        The polygon as a `(boundary, holes)` pair of 2D points.

    Returns
    -------
    NDArray[np.bool_]
        Per point whether it lies inside. Points on the boundary do not: use `bounded_side` to
        tell them apart.

    Raises
    ------
    ValueError
        If a ring is degenerate or intersects itself, or if points do not have two coordinates.

    Examples
    --------
    >>> square = ([[0, 0], [2, 0], [2, 2], [0, 2]], [])
    >>> points_in_polygon([[1, 1], [2, 1], [3, 1]], square).tolist()
    [True, False, False]

    """
    return bounded_side(points, polygon) > 0
