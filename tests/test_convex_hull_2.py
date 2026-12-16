import numpy as np
import pytest

from compas_cgal.convex_hull_2 import convex_hull


def test_hull_drops_inner_and_edge_points():
    points = [[0, 0], [1, 0], [2, 0], [2, 2], [0, 2], [1, 1]]
    hull = convex_hull(points)
    assert {tuple(corner) for corner in hull.tolist()} == {(0, 0), (2, 0), (2, 2), (0, 2)}


def test_hull_is_counter_clockwise_and_contains_the_points():
    points = np.random.default_rng(0).normal(size=(200, 2))
    hull = convex_hull(points)
    edges = np.roll(hull, -1, axis=0) - hull
    to_points = points[None, :, :] - hull[:, None, :]
    cross = edges[:, None, 0] * to_points[..., 1] - edges[:, None, 1] * to_points[..., 0]
    assert cross.min() >= -1e-12


def test_collinear_points_give_the_ends():
    assert sorted(convex_hull([[0, 0], [1, 1], [3, 3], [2, 2]]).tolist()) == [[0, 0], [3, 3]]


def test_coincident_points_give_one():
    assert convex_hull([[1, 2], [1, 2]]).tolist() == [[1, 2]]


@pytest.mark.parametrize("points, message", [(np.empty((0, 2)), "at least one point"), ([[0, 0, 0]], "shape"), ([[0, np.nan]], "finite")])
def test_invalid_input_is_refused(points, message):
    with pytest.raises(ValueError, match=message):
        convex_hull(points)
