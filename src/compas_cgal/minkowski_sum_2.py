"""Minkowski sums of planar shapes and a disk using CGAL."""

from compas.typing import PointsLike

from compas_cgal import _minkowski_sum_2
from compas_cgal import _types_std  # noqa: F401

from ._polygon import PolygonWithHolesLike
from ._polygon import as_points_2
from ._polygon import as_rings
from ._polygon import from_rings
from .types import PolygonWithHolesNumpy

__all__ = ["minkowski_sum_polygon_disk", "minkowski_sum_polyline_disk"]


def minkowski_sum_polyline_disk(points: PointsLike, radius: float, tolerance: float) -> PolygonWithHolesNumpy:
    """Compute the Minkowski sum of a polyline and a disk: the band within a radius of the polyline.

    The disk is replaced by a regular polygon circumscribed about it. The result therefore contains
    the exact band, and no point of it lies farther than `tolerance` from that band.

    Parameters
    ----------
    points
        The 2D points of the polyline. It may cross itself, and a single point gives the disk.
    radius
        The radius of the disk.
    tolerance
        The largest distance by which the result may exceed the exact sum.

    Returns
    -------
    PolygonWithHolesNumpy
        The band, as its boundary and its holes.

    Raises
    ------
    ValueError
        If there are no points, if they do not have two coordinates each, or if `radius` or
        `tolerance` is not positive.

    Examples
    --------
    >>> boundary, holes = minkowski_sum_polyline_disk([[0, 0], [10, 0]], radius=1.0, tolerance=0.001)
    >>> len(holes)
    0

    """
    return from_rings(_minkowski_sum_2.minkowski_sum_polyline_disk(as_points_2(points, "points"), radius, tolerance))


def minkowski_sum_polygon_disk(polygon: PolygonWithHolesLike, radius: float, tolerance: float) -> PolygonWithHolesNumpy:
    """Compute the Minkowski sum of a polygon with holes and a disk: the polygon grown by a radius.

    The disk is replaced by a regular polygon circumscribed about it. The result therefore contains
    the exact sum, and no point of it lies farther than `tolerance` from that sum. Holes shrink, and
    close where no point of them is farther than the radius from the polygon.

    Parameters
    ----------
    polygon
        The polygon as a `(boundary, holes)` pair of 2D points.
    radius
        The radius of the disk.
    tolerance
        The largest distance by which the result may exceed the exact sum.

    Returns
    -------
    PolygonWithHolesNumpy
        The grown polygon, as its boundary and its holes.

    Raises
    ------
    ValueError
        If the polygon is not valid, or if `radius` or `tolerance` is not positive.

    """
    return from_rings(_minkowski_sum_2.minkowski_sum_polygon_disk(as_rings(polygon, "polygon"), radius, tolerance))
