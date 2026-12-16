#pragma once

#include "compas.h"

#include <nanobind/stl/vector.h>

/**
 * @brief Side of a polygon with holes on which each point lies.
 *
 * @param points Query points as Mx2 matrix in row-major order (float64)
 * @param rings Polygon as Nx2 matrices (float64): the boundary, then the holes, each simple
 * @return Eigen::VectorXi Per point 1 inside, 0 on the boundary of the polygon or a hole, -1 outside
 */
Eigen::VectorXi
pmp_bounded_side(Eigen::Ref<const compas::RowMatrixXd> points, const std::vector<compas::RowMatrixXd>& rings);
