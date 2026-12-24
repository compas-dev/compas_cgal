import numpy as np
import pytest

from compas_cgal.minkowski_sum_2 import minkowski_sum_polygon_disk
from compas_cgal.minkowski_sum_2 import minkowski_sum_polyline_disk
from compas_cgal.point_in_polygon_2 import bounded_side
from compas_cgal.polylines import closest_points_on_polyline

SQUARE = [[0, 0], [4, 0], [4, 4], [0, 4]]
ROUNDING = 1e-12  # the corners of the circumscribed polygon are computed in double precision


def signed_area(ring):
    x, y = np.asarray(ring).T
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def distance(points, polyline):
    return np.linalg.norm(closest_points_on_polyline(points, polyline) - points, axis=1)


@pytest.mark.parametrize("tolerance", [0.1, 1e-3, 1e-5])
def test_a_point_gives_the_disk_within_tolerance(tolerance):
    boundary, holes = minkowski_sum_polyline_disk([[1, 2]], 0.5, tolerance)
    reach = np.linalg.norm(boundary - [1, 2], axis=1)
    middle = np.linalg.norm((boundary + np.roll(boundary, -1, axis=0)) / 2 - [1, 2], axis=1)
    assert not holes
    assert reach.max() <= 0.5 + tolerance + ROUNDING
    assert middle.min() >= 0.5 - ROUNDING


@pytest.mark.parametrize(
    "polyline",
    [
        [[0, 0], [3, 0]],
        [[0, 0], [3, 1], [1, 2]],
        [[0, 0], [3, 3], [3, 0], [0, 3]],
        [[0, 0], [2, 0], [2, 0], [1, 0], [2, 1]],
    ],
)
def test_the_band_contains_the_exact_one_and_exceeds_it_by_at_most_the_tolerance(polyline):
    radius, tolerance = 0.4, 1e-3
    band = minkowski_sum_polyline_disk(polyline, radius, tolerance)
    x, y = np.meshgrid(np.linspace(-1, 4, 151), np.linspace(-1, 4, 151))
    points = np.c_[x.ravel(), y.ravel()]
    away = distance(points, np.asarray(polyline, dtype=float))
    side = bounded_side(points, band)
    assert (side[away < radius - ROUNDING] >= 0).all()
    assert (side[away > radius + tolerance + ROUNDING] == -1).all()
    for ring in [band[0], *band[1]]:
        reach = distance(ring, np.asarray(polyline, dtype=float))
        assert reach.max() <= radius + tolerance + ROUNDING


def test_a_closed_polyline_gives_a_band_with_a_hole():
    boundary, holes = minkowski_sum_polyline_disk([*SQUARE, SQUARE[0]], 0.5, 1e-4)
    assert signed_area(boundary) > 0
    assert len(holes) == 1
    assert signed_area(holes[0]) == pytest.approx(-9.0, abs=0.01)


def test_the_direction_of_the_polyline_does_not_matter():
    polyline = np.array([[0.0, 0.0], [3.0, 1.0], [1.0, 2.0]])
    there = minkowski_sum_polyline_disk(polyline, 0.3, 1e-3)[0]
    back = minkowski_sum_polyline_disk(polyline[::-1], 0.3, 1e-3)[0]
    assert signed_area(there) == pytest.approx(signed_area(back), rel=1e-12)


def test_a_polygon_grows():
    boundary, holes = minkowski_sum_polygon_disk((SQUARE, []), 0.5, 1e-5)
    assert not holes
    assert signed_area(boundary) == pytest.approx(16 + 4 * 4 * 0.5 + np.pi * 0.25, abs=1e-3)


def test_a_hole_shrinks_and_closes():
    frame = (SQUARE, [[[1, 1], [3, 1], [3, 3], [1, 3]]])
    _, holes = minkowski_sum_polygon_disk(frame, 0.5, 1e-3)
    assert [signed_area(hole) for hole in holes] == pytest.approx([-1.0])
    _, holes = minkowski_sum_polygon_disk(frame, 1.0, 1e-3)
    assert not holes


@pytest.mark.parametrize(
    "points, radius, tolerance, message",
    [
        (np.empty((0, 2)), 1.0, 0.1, "at least one point"),
        ([[0, 0, 0]], 1.0, 0.1, "shape"),
        ([[0, np.inf]], 1.0, 0.1, "finite"),
        ([[0, 0]], 0.0, 0.1, "radius"),
        ([[0, 0]], np.nan, 0.1, "radius"),
        ([[0, 0]], 1.0, 0.0, "tolerance"),
    ],
)
def test_invalid_input_is_refused(points, radius, tolerance, message):
    with pytest.raises(ValueError, match=message):
        minkowski_sum_polyline_disk(points, radius, tolerance)
