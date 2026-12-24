#include "point_in_polygon_2.h"

#include <CGAL/Bbox_2.h>
#include <CGAL/Polygon_2_algorithms.h>

#include <stdexcept>

using Point_2 = compas::Kernel::Point_2;

namespace
{
    struct Ring
    {
        std::vector<Point_2> points;
        CGAL::Bbox_2 box;
    };
}

static Ring ring_from_points(const compas::RowMatrixXd& points)
{
    if (points.cols() != 2) {
        throw std::invalid_argument("points should have shape (N, 2)");
    }
    if (!points.allFinite()) {
        throw std::invalid_argument("points should be finite");
    }
    Ring ring;
    const Eigen::Index n = points.rows();
    for (Eigen::Index i = 0; i < n; ++i) {
        const Eigen::Index j = (i + 1) % n;
        if (points(i, 0) != points(j, 0) || points(i, 1) != points(j, 1)) {
            ring.points.emplace_back(points(i, 0), points(i, 1));
            ring.box += ring.points.back().bbox();
        }
    }
    if (ring.points.size() < 3) {
        throw std::invalid_argument("a polygon needs at least three distinct points");
    }
    if (!CGAL::is_simple_2(ring.points.begin(), ring.points.end(), compas::Kernel())) {
        throw std::invalid_argument("a polygon should not intersect itself");
    }
    return ring;
}

static CGAL::Bounded_side bounded_side(const Ring& ring, const Point_2& point)
{
    if (point.x() < ring.box.xmin() || point.x() > ring.box.xmax() || point.y() < ring.box.ymin() || point.y() > ring.box.ymax()) {
        return CGAL::ON_UNBOUNDED_SIDE;
    }
    return CGAL::bounded_side_2(ring.points.begin(), ring.points.end(), point, compas::Kernel());
}

Eigen::VectorXi
pmp_bounded_side(Eigen::Ref<const compas::RowMatrixXd> points, const std::vector<compas::RowMatrixXd>& rings)
{
    if (points.cols() != 2) {
        throw std::invalid_argument("points should have shape (N, 2)");
    }
    if (!points.allFinite()) {
        throw std::invalid_argument("points should be finite");
    }
    if (rings.empty()) {
        throw std::invalid_argument("a polygon needs a boundary");
    }
    std::vector<Ring> converted;
    converted.reserve(rings.size());
    for (const compas::RowMatrixXd& ring : rings) {
        converted.push_back(ring_from_points(ring));
    }

    Eigen::VectorXi sides(points.rows());
    for (Eigen::Index i = 0; i < points.rows(); ++i) {
        const Point_2 point(points(i, 0), points(i, 1));
        CGAL::Bounded_side side = bounded_side(converted[0], point);
        for (std::size_t k = 1; k < converted.size() && side == CGAL::ON_BOUNDED_SIDE; ++k) {
            side = CGAL::opposite(bounded_side(converted[k], point));
        }
        sides(i) = static_cast<int>(side);
    }
    return sides;
}


NB_MODULE(_point_in_polygon_2, m) {
    m.def(
        "bounded_side",
        &pmp_bounded_side,
        "Side of a polygon with holes on which each point lies.\n\n"
        "Parameters\n"
        "----------\n"
        "points : array-like\n"
        "    Matrix of query points (Mx2, float64)\n"
        "rings : list\n"
        "    List of Nx2 matrices (float64): the boundary, then the holes\n"
        "\n"
        "Returns\n"
        "-------\n"
        "array\n"
        "    Per point 1 inside, 0 on the boundary, -1 outside (int32)",
        "points"_a,
        "rings"_a);
}
