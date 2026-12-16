#include "minkowski_sum_2.h"

#include <CGAL/convex_hull_2.h>

#include <algorithm>
#include <numbers>

using compas::ExactPoint_2;
using compas::ExactPolygon_2;

// Offsets from the centre to the corners of the regular polygon circumscribed about the disk,
// with the fewest sides whose corners lie within the tolerance of the disk. The number of sides
// is a multiple of four, so the sides touch the disk at its extreme points in x and y, and the
// polygon is its own mirror image: the sum does not depend on a segment's direction.
static std::vector<std::pair<double, double>> circumscribed_polygon(double radius, double tolerance)
{
    if (!std::isfinite(radius) || radius <= 0) {
        throw std::invalid_argument("radius should be positive");
    }
    if (!std::isfinite(tolerance) || tolerance <= 0) {
        throw std::invalid_argument("tolerance should be positive");
    }
    const double half_angle = std::acos(radius / (radius + tolerance));
    const double needed = std::ceil(std::numbers::pi / half_angle / 4.0) * 4.0;
    const int sides = static_cast<int>(std::max(4.0, needed));
    const double corner = radius / std::cos(std::numbers::pi / sides);

    std::vector<std::pair<double, double>> offsets;
    offsets.reserve(sides);
    for (int k = 0; k < sides; ++k) {
        const double angle = (2 * k + 1) * std::numbers::pi / sides;
        offsets.emplace_back(corner * std::cos(angle), corner * std::sin(angle));
    }
    return offsets;
}

// The sum of a segment and a convex polygon is the convex hull of the polygon at both ends.
static ExactPolygon_2 segment_sum(
    const ExactPoint_2& a,
    const ExactPoint_2& b,
    const std::vector<std::pair<double, double>>& offsets)
{
    std::vector<ExactPoint_2> corners;
    corners.reserve(2 * offsets.size());
    for (const auto& [x, y] : offsets) {
        const compas::ExactKernel::Vector_2 offset(x, y);
        corners.push_back(a + offset);
        corners.push_back(b + offset);
    }
    ExactPolygon_2 hull;
    CGAL::convex_hull_2(corners.begin(), corners.end(), std::back_inserter(hull));
    return hull;
}

static void append_polyline_sum(
    const Eigen::Ref<const compas::RowMatrixXd>& points,
    bool closed,
    const std::vector<std::pair<double, double>>& offsets,
    std::vector<ExactPolygon_2>& parts)
{
    const Eigen::Index n = points.rows();
    const Eigen::Index segments = closed ? n : n - 1;
    const std::size_t before = parts.size();
    for (Eigen::Index i = 0; i < segments; ++i) {
        const Eigen::Index j = (i + 1) % n;
        const ExactPoint_2 a(points(i, 0), points(i, 1));
        const ExactPoint_2 b(points(j, 0), points(j, 1));
        if (a != b) {
            parts.push_back(segment_sum(a, b, offsets));
        }
    }
    if (parts.size() == before) {
        // A single point, or points that all coincide: the disk itself.
        const ExactPoint_2 a(points(0, 0), points(0, 1));
        parts.push_back(segment_sum(a, a, offsets));
    }
}

static compas::Rings single_polygon(const compas::ExactPolygonSet_2& set)
{
    std::vector<compas::Rings> result = compas::rings_from_polygon_set(set);
    if (result.size() != 1) {
        throw std::runtime_error("the sum of a connected shape and a disk should be one polygon");
    }
    return std::move(result.front());
}

compas::Rings
pmp_minkowski_sum_polyline_disk(Eigen::Ref<const compas::RowMatrixXd> points, double radius, double tolerance)
{
    compas::check_points_2(points);
    if (points.rows() == 0) {
        throw std::invalid_argument("a polyline needs at least one point");
    }
    std::vector<ExactPolygon_2> parts;
    append_polyline_sum(points, false, circumscribed_polygon(radius, tolerance), parts);

    compas::ExactPolygonSet_2 set;
    set.join(parts.begin(), parts.end());
    return single_polygon(set);
}

compas::Rings
pmp_minkowski_sum_polygon_disk(const compas::Rings& rings, double radius, double tolerance)
{
    const std::vector<std::pair<double, double>> offsets = circumscribed_polygon(radius, tolerance);
    const std::vector<compas::ExactPolygonWithHoles_2> polygon = {compas::polygon_from_rings(rings)};
    std::vector<ExactPolygon_2> parts;
    for (const compas::RowMatrixXd& ring : rings) {
        append_polyline_sum(ring, true, offsets, parts);
    }
    compas::ExactPolygonSet_2 set;
    set.join(parts.begin(), parts.end(), polygon.begin(), polygon.end());
    return single_polygon(set);
}


NB_MODULE(_minkowski_sum_2, m) {
    m.def(
        "minkowski_sum_polyline_disk",
        &pmp_minkowski_sum_polyline_disk,
        "Minkowski sum of a polyline and a disk.\n\n"
        "Parameters\n"
        "----------\n"
        "points : array-like\n"
        "    Matrix of polyline points (Nx2, float64)\n"
        "radius : float\n"
        "    Radius of the disk (must be positive)\n"
        "tolerance : float\n"
        "    Largest distance by which the result exceeds the exact sum (must be positive)\n"
        "\n"
        "Returns\n"
        "-------\n"
        "list\n"
        "    List of Nx2 matrices: the boundary, then the holes",
        "points"_a,
        "radius"_a,
        "tolerance"_a);

    m.def(
        "minkowski_sum_polygon_disk",
        &pmp_minkowski_sum_polygon_disk,
        "Minkowski sum of a polygon with holes and a disk.\n\n"
        "Parameters\n"
        "----------\n"
        "rings : list\n"
        "    List of Nx2 matrices (float64): the boundary, then the holes\n"
        "radius : float\n"
        "    Radius of the disk (must be positive)\n"
        "tolerance : float\n"
        "    Largest distance by which the result exceeds the exact sum (must be positive)\n"
        "\n"
        "Returns\n"
        "-------\n"
        "list\n"
        "    List of Nx2 matrices: the boundary, then the holes",
        "rings"_a,
        "radius"_a,
        "tolerance"_a);
}
