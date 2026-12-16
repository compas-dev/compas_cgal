"""Boolean operations on planar polygons with holes using CGAL."""

from collections.abc import Sequence

from compas_cgal import _polygon_sets_2
from compas_cgal import _types_std  # noqa: F401

from ._polygon import PolygonWithHolesLike
from ._polygon import as_rings
from ._polygon import from_rings
from .types import FloatNx2
from .types import PolygonWithHolesNumpy

__all__ = ["polygon_difference", "polygon_intersection", "polygon_union"]


def polygon_union(polygons: Sequence[PolygonWithHolesLike]) -> list[PolygonWithHolesNumpy]:
    """Compute the union of planar polygons with holes.

    The operation is exact; the coordinates of the result are rounded to double precision.

    Parameters
    ----------
    polygons
        The polygons, each a `(boundary, holes)` pair of 2D points. They may overlap.

    Returns
    -------
    list[PolygonWithHolesNumpy]
        Disjoint polygons, with counter-clockwise boundaries and clockwise holes.

    Raises
    ------
    ValueError
        If a ring is degenerate, intersects itself or does not have two coordinates per point,
        or if a hole lies outside its boundary.

    Examples
    --------
    >>> a = ([[0, 0], [2, 0], [2, 1], [0, 1]], [])
    >>> b = ([[1, 0], [3, 0], [3, 1], [1, 1]], [])
    >>> len(polygon_union([a, b]))
    1

    """
    rings = [as_rings(polygon, f"polygons[{index}]") for index, polygon in enumerate(polygons)]
    return [from_rings(result) for result in _polygon_sets_2.polygon_union(rings)]


def polygon_intersection(a: Sequence[PolygonWithHolesLike], b: Sequence[PolygonWithHolesLike]) -> list[PolygonWithHolesNumpy]:
    """Compute the intersection of two sets of planar polygons with holes.

    The operation is exact; the coordinates of the result are rounded to double precision.

    Parameters
    ----------
    a
        The first set, each polygon a `(boundary, holes)` pair of 2D points. Polygons of one set
        may overlap: the set is their union.
    b
        The second set.

    Returns
    -------
    list[PolygonWithHolesNumpy]
        Disjoint polygons, with counter-clockwise boundaries and clockwise holes. Sets that only
        touch have an empty intersection.

    Raises
    ------
    ValueError
        If a ring is degenerate, intersects itself or does not have two coordinates per point,
        or if a hole lies outside its boundary.

    """
    return [from_rings(result) for result in _polygon_sets_2.polygon_intersection(*_two_sets(a, b))]


def polygon_difference(a: Sequence[PolygonWithHolesLike], b: Sequence[PolygonWithHolesLike]) -> list[PolygonWithHolesNumpy]:
    """Compute the difference of two sets of planar polygons with holes.

    The operation is exact; the coordinates of the result are rounded to double precision.

    Parameters
    ----------
    a
        The first set, each polygon a `(boundary, holes)` pair of 2D points. Polygons of one set
        may overlap: the set is their union.
    b
        The set to take from the first.

    Returns
    -------
    list[PolygonWithHolesNumpy]
        Disjoint polygons, with counter-clockwise boundaries and clockwise holes.

    Raises
    ------
    ValueError
        If a ring is degenerate, intersects itself or does not have two coordinates per point,
        or if a hole lies outside its boundary.

    """
    return [from_rings(result) for result in _polygon_sets_2.polygon_difference(*_two_sets(a, b))]


def _two_sets(a: Sequence[PolygonWithHolesLike], b: Sequence[PolygonWithHolesLike]) -> tuple[list[list[FloatNx2]], list[list[FloatNx2]]]:
    return (
        [as_rings(polygon, f"a[{index}]") for index, polygon in enumerate(a)],
        [as_rings(polygon, f"b[{index}]") for index, polygon in enumerate(b)],
    )
