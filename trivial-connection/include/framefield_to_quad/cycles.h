#pragma once

#include <directional/CartesianField.h>

#include <framefield_to_quad/topology.h>

#include <Eigen/Dense>
#include <Eigen/Sparse>

namespace zxh::framefield_to_quad {

//* cycles for interior points
int cycles_inner(
    const directional::TriMesh &mesh,
    const MeshTopology &mesh_topo,
    Eigen::SparseMatrix<double> &cycles,
    Eigen::VectorXd &curv);

//* cycles for multiple boundary alignments
int cycles_boundary(
    const directional::TriMesh &mesh,
    const MeshTopology &mesh_topo,
    Eigen::SparseMatrix<double> &cycles,
    Eigen::VectorXd &curv,
    const bool is_planer = false);

//* cycles with both interior and multiple boundary constraints
int cycles_hybrid(
    const directional::TriMesh &mesh,
    const MeshTopology &mesh_topo,
    Eigen::SparseMatrix<double> &cycles,
    Eigen::VectorXd &curv,
    const bool is_planer = false);

} // namespace zxh::framefield_to_quad