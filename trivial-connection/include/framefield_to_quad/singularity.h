#pragma once

#include <directional/CartesianField.h>
#include <Eigen/Dense>

namespace zxh::framefield_to_quad {

int dual_cycles_with_boundary_constraint(
    const directional::TriMesh &mesh,
    Eigen::SparseMatrix<double> &basisCycles,
    Eigen::VectorXd &cycleCurvature);

int index_prescription_with_boundary_constraint(
    const directional::TriMesh &mesh,
    const Eigen::VectorXi &cycleIndices,
    const int N,
    const double globalRotation,
    directional::CartesianField &field,
    Eigen::VectorXd &rotationAngles,
    double &linfError);

//* can be applied in case of no boundary
//* for planer case, no parallel transport is applied
int dual_cycles_with_multi_boundary_constraint(
    const directional::TriMesh &mesh,
    Eigen::SparseMatrix<double> &basisCycles,
    Eigen::VectorXd &cycleCurvature);

int index_prescription_with_multi_boundary_constraint(
    const directional::TriMesh &mesh,
    const Eigen::VectorXi &cycleIndices,
    const int N,
    const double globalRotation,
    directional::CartesianField &field,
    Eigen::VectorXd &rotationAngles,
    double &linfError);

//* for manifold case, add parallel transport
int dual_cycles_with_multi_boundary_constraint_manifold(
    const directional::TriMesh &mesh,
    Eigen::SparseMatrix<double> &basisCycles,
    Eigen::VectorXd &cycleCurvature);

int index_prescription_with_multi_boundary_constraint_manifold(
    const directional::TriMesh &mesh,
    const Eigen::VectorXi &cycleIndices,
    const int N,
    const double globalRotation,
    directional::CartesianField &field,
    Eigen::VectorXd &rotationAngles,
    double &linfError);
} // namespace zxh::framefield_to_quad