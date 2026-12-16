#pragma once

#include "compas.h"

#include <nanobind/stl/vector.h>

#include <CGAL/Boolean_set_operations_2.h>
#include <CGAL/Exact_predicates_exact_constructions_kernel.h>
#include <CGAL/Polygon_2.h>
#include <CGAL/Polygon_set_2.h>
#include <CGAL/Polygon_with_holes_2.h>

#include <cmath>
#include <stdexcept>

namespace compas
{
    // Exact constructions: an overlay's new vertices are intersections of input edges.
    using ExactKernel = CGAL::Exact_predicates_exact_constructions_kernel;
    using ExactPoint_2 = ExactKernel::Point_2;
    using ExactPolygon_2 = CGAL::Polygon_2<ExactKernel>;
    using ExactPolygonWithHoles_2 = CGAL::Polygon_with_holes_2<ExactKernel>;
    using ExactPolygonSet_2 = CGAL::Polygon_set_2<ExactKernel>;

    /// A polygon with holes as matrices: the outer boundary first, then the holes.
    using Rings = std::vector<RowMatrixXd>;

    /**
     * @brief Throw unless the points are an Nx2 matrix of finite numbers.
     */
    inline void check_points_2(const Eigen::Ref<const RowMatrixXd>& points)
    {
        if (points.cols() != 2) {
            throw std::invalid_argument("points should have shape (N, 2)");
        }
        if (!points.allFinite()) {
            throw std::invalid_argument("points should be finite");
        }
    }

    /**
     * @brief Convert an Nx2 matrix to a simple polygon of the given orientation.
     *
     * Consecutive coincident points (a repeated closing point included) are dropped.
     *
     * @throws std::invalid_argument if the ring is degenerate or intersects itself.
     */
    inline ExactPolygon_2 ring_from_matrix(const Eigen::Ref<const RowMatrixXd>& points, CGAL::Orientation orientation)
    {
        check_points_2(points);
        ExactPolygon_2 ring;
        const Eigen::Index n = points.rows();
        for (Eigen::Index i = 0; i < n; ++i) {
            const Eigen::Index j = (i + 1) % n;
            if (points(i, 0) != points(j, 0) || points(i, 1) != points(j, 1)) {
                ring.push_back(ExactPoint_2(points(i, 0), points(i, 1)));
            }
        }
        if (ring.size() < 3) {
            throw std::invalid_argument("a polygon needs at least three distinct points");
        }
        // Boolean operations return rings that may touch themselves at a vertex ("relatively
        // simple"); those are valid input too, so the test is the traits' own, not is_simple().
        typename ExactPolygonSet_2::Traits_2 traits;
        const CGAL::Orientation found = CGAL::sign(ring.area());
        if (found == CGAL::ZERO) {
            throw std::invalid_argument("a polygon should enclose an area");
        }
        if (found != CGAL::COUNTERCLOCKWISE) {
            ring.reverse_orientation();
        }
        if (!CGAL::is_valid_polygon_with_holes(ExactPolygonWithHoles_2(ring), traits)) {
            throw std::invalid_argument("a polygon should not intersect itself");
        }
        if (orientation != CGAL::COUNTERCLOCKWISE) {
            ring.reverse_orientation();
        }
        return ring;
    }

    /**
     * @brief Convert rings (boundary first, then holes) to a polygon with holes.
     * @throws std::invalid_argument if the rings are not a valid polygon with holes.
     */
    inline ExactPolygonWithHoles_2 polygon_from_rings(const Rings& rings)
    {
        if (rings.empty()) {
            throw std::invalid_argument("a polygon needs a boundary");
        }
        ExactPolygonWithHoles_2 polygon(ring_from_matrix(rings[0], CGAL::COUNTERCLOCKWISE));
        for (std::size_t i = 1; i < rings.size(); ++i) {
            polygon.add_hole(ring_from_matrix(rings[i], CGAL::CLOCKWISE));
        }
        typename ExactPolygonSet_2::Traits_2 traits;
        if (rings.size() > 1 && !CGAL::is_valid_polygon_with_holes(polygon, traits)) {
            throw std::invalid_argument("holes should lie inside the boundary and should not overlap");
        }
        return polygon;
    }

    inline RowMatrixXd matrix_from_ring(const ExactPolygon_2& ring)
    {
        RowMatrixXd points(ring.size(), 2);
        Eigen::Index i = 0;
        for (const ExactPoint_2& point : ring.vertices()) {
            points(i, 0) = CGAL::to_double(point.x());
            points(i, 1) = CGAL::to_double(point.y());
            ++i;
        }
        return points;
    }

    /**
     * @brief Convert a polygon set to rings, each coordinate the double nearest the exact one.
     */
    inline std::vector<Rings> rings_from_polygon_set(const ExactPolygonSet_2& set)
    {
        std::vector<ExactPolygonWithHoles_2> polygons;
        polygons.reserve(set.number_of_polygons_with_holes());
        set.polygons_with_holes(std::back_inserter(polygons));

        std::vector<Rings> result;
        result.reserve(polygons.size());
        for (const ExactPolygonWithHoles_2& polygon : polygons) {
            Rings rings;
            rings.reserve(1 + polygon.number_of_holes());
            rings.push_back(matrix_from_ring(polygon.outer_boundary()));
            for (const ExactPolygon_2& hole : polygon.holes()) {
                rings.push_back(matrix_from_ring(hole));
            }
            result.push_back(std::move(rings));
        }
        return result;
    }

    /**
     * @brief The union of polygons with holes, which may overlap each other.
     */
    inline ExactPolygonSet_2 polygon_set_from_rings(const std::vector<Rings>& polygons)
    {
        std::vector<ExactPolygonWithHoles_2> converted;
        converted.reserve(polygons.size());
        for (const Rings& rings : polygons) {
            converted.push_back(polygon_from_rings(rings));
        }
        ExactPolygonSet_2 set;
        set.join(converted.begin(), converted.end());
        return set;
    }
}
