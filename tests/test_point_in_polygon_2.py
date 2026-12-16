import numpy as np
import pytest

from compas_cgal.point_in_polygon_2 import bounded_side
from compas_cgal.point_in_polygon_2 import points_in_polygon

SQUARE = [[0, 0], [4, 0], [4, 4], [0, 4]]
HOLE = [[1, 1], [3, 1], [3, 3], [1, 3]]


def test_sides_of_a_polygon_with_a_hole():
    points = [[0.5, 0.5], [2, 2], [1, 2], [4, 2], [0, 0], [5, 2], [-1, -1]]
    assert bounded_side(points, (SQUARE, [HOLE])).tolist() == [1, -1, 0, 0, 0, -1, -1]


def test_points_on_the_boundary_are_not_inside():
    assert points_in_polygon([[2, 2], [4, 2]], (SQUARE, [])).tolist() == [True, False]


def test_orientation_does_not_matter():
    points = np.random.default_rng(0).uniform(-1, 5, (500, 2))
    expected = bounded_side(points, (SQUARE, [HOLE]))
    np.testing.assert_array_equal(bounded_side(points, (SQUARE[::-1], [HOLE[::-1]])), expected)


def test_a_grid_against_a_concave_polygon():
    ell = [[0, 0], [3, 0], [3, 1], [1, 1], [1, 3], [0, 3]]
    x, y = np.meshgrid(np.linspace(-0.45, 3.45, 40), np.linspace(-0.45, 3.45, 40))
    points = np.c_[x.ravel(), y.ravel()]
    px, py = points.T
    expected = ((px > 0) & (px < 3) & (py > 0) & (py < 1)) | ((px > 0) & (px < 1) & (py > 0) & (py < 3))
    np.testing.assert_array_equal(points_in_polygon(points, (ell, [])), expected)


def test_no_points_give_no_answers():
    assert bounded_side(np.empty((0, 2)), (SQUARE, [])).shape == (0,)


@pytest.mark.parametrize(
    "points, polygon, message",
    [
        ([[0, 0, 0]], (SQUARE, []), "shape"),
        ([[np.nan, 0]], (SQUARE, []), "finite"),
        ([[0, 0]], ([[0, 0], [1, 0]], []), "three distinct points"),
        ([[0, 0]], ([[0, 0], [2, 2], [2, 0], [0, 2]], []), "intersect"),
    ],
)
def test_invalid_input_is_refused(points, polygon, message):
    with pytest.raises(ValueError, match=message):
        bounded_side(points, polygon)
