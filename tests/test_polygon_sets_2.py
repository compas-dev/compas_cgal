import numpy as np
import pytest

from compas_cgal.polygon_sets_2 import polygon_difference
from compas_cgal.polygon_sets_2 import polygon_intersection
from compas_cgal.polygon_sets_2 import polygon_union


def rectangle(x0, y0, x1, y1):
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def signed_area(ring):
    x, y = np.asarray(ring).T
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def area(polygons):
    return sum(signed_area(boundary) + sum(signed_area(hole) for hole in holes) for boundary, holes in polygons)


def test_union_of_overlapping_rectangles():
    result = polygon_union([(rectangle(0, 0, 2, 1), []), (rectangle(1, 0, 3, 1), [])])
    assert len(result) == 1
    boundary, holes = result[0]
    assert not holes
    assert signed_area(boundary) == pytest.approx(3.0)


def test_union_of_rectangles_that_share_an_edge_is_one_polygon():
    assert len(polygon_union([(rectangle(0, 0, 1, 1), []), (rectangle(1, 0, 2, 1), [])])) == 1


def test_union_of_disjoint_rectangles_keeps_both():
    result = polygon_union([(rectangle(0, 0, 1, 1), []), (rectangle(2, 0, 3, 1), [])])
    assert len(result) == 2
    assert area(result) == pytest.approx(2.0)


def test_union_of_four_walls_encloses_a_hole():
    walls = [rectangle(0, 0, 4, 1), rectangle(0, 3, 4, 4), rectangle(0, 0, 1, 4), rectangle(3, 0, 4, 4)]
    ((boundary, holes),) = polygon_union([(wall, []) for wall in walls])
    assert signed_area(boundary) == pytest.approx(16.0)
    assert [signed_area(hole) for hole in holes] == pytest.approx([-4.0])


def test_union_of_nothing_is_empty():
    assert polygon_union([]) == []


def test_intersection():
    result = polygon_intersection([(rectangle(0, 0, 2, 2), [])], [(rectangle(1, 1, 3, 3), [])])
    assert area(result) == pytest.approx(1.0)


def test_intersection_of_touching_polygons_is_empty():
    assert polygon_intersection([(rectangle(0, 0, 1, 1), [])], [(rectangle(1, 0, 2, 1), [])]) == []


def test_intersection_respects_holes():
    frame = (rectangle(0, 0, 4, 4), [rectangle(1, 1, 3, 3)])
    assert polygon_intersection([frame], [(rectangle(1.5, 1.5, 2.5, 2.5), [])]) == []


def test_difference_cuts_a_hole():
    ((boundary, holes),) = polygon_difference([(rectangle(0, 0, 4, 4), [])], [(rectangle(1, 1, 3, 3), [])])
    assert signed_area(boundary) == pytest.approx(16.0)
    assert [signed_area(hole) for hole in holes] == pytest.approx([-4.0])


def test_difference_splits_a_polygon():
    result = polygon_difference([(rectangle(0, 0, 3, 1), [])], [(rectangle(1, -1, 2, 2), [])])
    assert len(result) == 2
    assert area(result) == pytest.approx(2.0)


def test_orientation_and_closing_point_do_not_matter():
    clockwise = rectangle(0, 0, 2, 1)[::-1]
    closed = [*clockwise, clockwise[0]]
    ((boundary, _),) = polygon_union([(closed, [])])
    assert len(boundary) == 4
    assert signed_area(boundary) == pytest.approx(2.0)


def test_results_are_valid_input_where_rings_touch_at_a_vertex():
    # Two squares that meet in one corner, cut from a plate: the holes touch.
    plate = [(rectangle(0, 0, 4, 4), [])]
    cut = polygon_difference(plate, [(rectangle(1, 1, 2, 2), []), (rectangle(2, 2, 3, 3), [])])
    assert area(cut) == pytest.approx(14.0)
    assert area(polygon_intersection(cut, plate)) == pytest.approx(14.0)


@pytest.mark.parametrize(
    "polygon, message",
    [
        (([[0, 0], [2, 2], [2, 0], [0, 2]], []), "area|intersect"),
        (([[0, 0], [3, 3], [3, 0], [0, 2]], []), "intersect"),
        (([[0, 0], [1, 0]], []), "three distinct points"),
        (([[0, 0], [1, 1], [2, 2]], []), "area"),
        (([[0, 0, 0], [1, 0, 0], [1, 1, 0]], []), "shape"),
        (([[0, 0], [1, 0], [np.nan, 1]], []), "finite"),
        ((rectangle(0, 0, 1, 1), [rectangle(2, 2, 3, 3)]), "inside the boundary"),
        ((rectangle(0, 0, 1, 1),), "pair"),
    ],
)
def test_invalid_polygons_are_refused(polygon, message):
    with pytest.raises(ValueError, match=message):
        polygon_union([polygon])
