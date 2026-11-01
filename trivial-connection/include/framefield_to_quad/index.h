#pragma once

#include <directional/CartesianField.h>

#include <framefield_to_quad/topology.h>

#include <Eigen/Dense>
#include <Eigen/Sparse>

namespace zxh::framefield_to_quad {

//* Apply boundary constraints by KKT
int index_prescription_kkt(
    const directional::TriMesh &mesh,
    const MeshTopology &mesh_topo,
    const Eigen::VectorXi &cycleIndices,
    directional::CartesianField &field,
    Eigen::VectorXd &rotationAngles,
    double &linfError,
    const bool is_planer = true);

//* Apply boundary constraints by least squares
int index_prescription_ls(
    const directional::TriMesh &mesh,
    const MeshTopology &mesh_topo,
    const Eigen::VectorXi &cycleIndices,
    directional::CartesianField &field,
    Eigen::VectorXd &rotationAngles,
    double &linfError,
    const bool is_planer = true);
}