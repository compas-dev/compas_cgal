#pragma once

#include "polygon_2.h"

/**
 * @brief Union of polygons with holes.
 *
 * @param polygons Polygons, each a vector of Nx2 matrices: the boundary, then the holes
 * @return std::vector<compas::Rings> Disjoint polygons with holes
 */
std::vector<compas::Rings>
pmp_polygon_union(const std::vector<compas::Rings>& polygons);

/**
 * @brief Intersection of two sets of polygons with holes.
 *
 * @param a First set; its polygons may overlap, the set is their union
 * @param b Second set, likewise
 * @return std::vector<compas::Rings> Disjoint polygons with holes
 */
std::vector<compas::Rings>
pmp_polygon_intersection(const std::vector<compas::Rings>& a, const std::vector<compas::Rings>& b);

/**
 * @brief Difference of two sets of polygons with holes.
 *
 * @param a First set; its polygons may overlap, the set is their union
 * @param b The set taken from it, likewise
 * @return std::vector<compas::Rings> Disjoint polygons with holes
 */
std::vector<compas::Rings>
pmp_polygon_difference(const std::vector<compas::Rings>& a, const std::vector<compas::Rings>& b);
