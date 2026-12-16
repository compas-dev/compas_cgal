#pragma once

#include "polygon_2.h"

/**
 * @brief Minkowski sum of a polyline and a disk: the band within `radius` of the polyline.
 *
 * The disk is a regular polygon circumscribed about it, so the result contains the exact band and
 * reaches at most `tolerance` beyond it.
 *
 * @param points Polyline as Nx2 matrix in row-major order (float64); one point gives the disk
 * @param radius Radius of the disk, positive
 * @param tolerance Largest distance from the result's boundary to the exact band, positive
 * @return compas::Rings The band: its boundary, then its holes
 */
compas::Rings
pmp_minkowski_sum_polyline_disk(Eigen::Ref<const compas::RowMatrixXd> points, double radius, double tolerance);

/**
 * @brief Minkowski sum of a polygon with holes and a disk: the polygon grown by `radius`.
 *
 * Approximated as `pmp_minkowski_sum_polyline_disk` is.
 *
 * @param rings Polygon as Nx2 matrices (float64): the boundary, then the holes
 * @param radius Radius of the disk, positive
 * @param tolerance Largest distance from the result's boundary to the exact sum, positive
 * @return compas::Rings The grown polygon: its boundary, then its holes
 */
compas::Rings
pmp_minkowski_sum_polygon_disk(const compas::Rings& rings, double radius, double tolerance);
