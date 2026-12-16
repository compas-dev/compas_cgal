"""Convex hulls in the plane using CGAL."""

from compas.typing import PointsLike

from compas_cgal import _convex_hull_2
from compas_cgal import _types_std  # noqa: F401

from ._polygon import as_points_2
from .types import FloatNx2

__all__ = ["convex_hull"]


def convex_hull(points: PointsLike) -> FloatNx2:
    """Compute the convex hull of points in the plane.

    Parameters
    ----------
    points
        The 2D points.

    Returns
    -------
    FloatNx2
        The corners of the hull, counter-clockwise, without points that lie on its edges. Collinear
        points give the two ends of their segment.

    Raises
    ------
    ValueError
        If there are no points, or if they do not have two coordinates each.

    Examples
    --------
    >>> convex_hull([[0, 0], [1, 0], [2, 0], [2, 2], [1, 1]]).tolist()
    [[0.0, 0.0], [2.0, 0.0], [2.0, 2.0]]

    """
    return _convex_hull_2.convex_hull_2(as_points_2(points, "points"))
