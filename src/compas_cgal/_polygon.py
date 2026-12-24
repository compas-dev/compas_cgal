"""Conversion between public polygon inputs and the rings of the native planar modules."""

from collections.abc import Sequence

import numpy as np
from compas.typing import PointsLike

from .types import FloatNx2
from .types import PolygonWithHolesNumpy

type PolygonWithHolesLike = tuple[PointsLike, Sequence[PointsLike]]
"""A planar polygon as its boundary and its holes, in either orientation, closing points optional."""


def as_points_2(points: PointsLike, name: str) -> FloatNx2:
    """Convert structural points to a native Nx2 array."""
    array = np.ascontiguousarray(points, dtype=np.float64)
    if array.ndim != 2 or array.shape[1] != 2:
        raise ValueError(f"{name} should have shape (N, 2).")
    return array


def as_rings(polygon: PolygonWithHolesLike, name: str) -> list[FloatNx2]:
    """Convert a polygon with holes to native rings, the boundary first."""
    if len(polygon) != 2:
        raise ValueError(f"{name} should be a (boundary, holes) pair.")
    boundary, holes = polygon
    return [as_points_2(boundary, f"{name} boundary"), *(as_points_2(hole, f"{name} holes[{index}]") for index, hole in enumerate(holes))]


def from_rings(rings: Sequence[FloatNx2]) -> PolygonWithHolesNumpy:
    """Convert native rings to a polygon with holes."""
    boundary, *holes = rings
    return boundary, holes
