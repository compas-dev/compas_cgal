#pragma once

#include "compas.h"

/**
 * @brief Convex hull of points in the plane.
 *
 * @param points Points as Nx2 matrix in row-major order (float64)
 * @return compas::RowMatrixXd Corners of the hull (Mx2, float64), counter-clockwise, without the
 *         points that lie on its edges. Points that are all collinear give their two ends, points
 *         that all coincide give one.
 */
compas::RowMatrixXd
pmp_convex_hull_2(Eigen::Ref<const compas::RowMatrixXd> points);
