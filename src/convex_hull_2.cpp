#include "convex_hull_2.h"

#include <CGAL/convex_hull_2.h>

#include <stdexcept>

using Point_2 = compas::Kernel::Point_2;

compas::RowMatrixXd
pmp_convex_hull_2(Eigen::Ref<const compas::RowMatrixXd> points)
{
    if (points.cols() != 2) {
        throw std::invalid_argument("points should have shape (N, 2)");
    }
    if (points.rows() == 0) {
        throw std::invalid_argument("a convex hull needs at least one point");
    }
    if (!points.allFinite()) {
        throw std::invalid_argument("points should be finite");
    }
    std::vector<Point_2> input;
    input.reserve(points.rows());
    for (Eigen::Index i = 0; i < points.rows(); ++i) {
        input.emplace_back(points(i, 0), points(i, 1));
    }
    std::vector<Point_2> hull;
    CGAL::convex_hull_2(input.begin(), input.end(), std::back_inserter(hull));

    compas::RowMatrixXd result(hull.size(), 2);
    for (std::size_t i = 0; i < hull.size(); ++i) {
        result(i, 0) = hull[i].x();
        result(i, 1) = hull[i].y();
    }
    return result;
}


NB_MODULE(_convex_hull_2, m) {
    m.def(
        "convex_hull_2",
        &pmp_convex_hull_2,
        "Convex hull of points in the plane.\n\n"
        "Parameters\n"
        "----------\n"
        "points : array-like\n"
        "    Matrix of points (Nx2, float64)\n"
        "\n"
        "Returns\n"
        "-------\n"
        "array\n"
        "    Corners of the hull, counter-clockwise (Mx2, float64)",
        "points"_a);
}
