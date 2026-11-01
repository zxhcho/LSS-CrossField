#pragma once

#include <Eigen/Dense>
#include <Eigen/Sparse>

#include <vector>
#include <set>

namespace zxh::framefield_to_quad {

int dijkstra_with_barrier(
    const Eigen::MatrixXd &V,
    const std::vector<std::vector<int>> &VV,
    const int &source,
    const std::set<int> &targets,
    const std::set<int> &barrier,
    Eigen::VectorXd &min_distance,
    Eigen::VectorXi &previous);

//* customized mesh topology class for directional::trimesh
class MeshTopology {
public:
    MeshTopology(const Eigen::MatrixXd &V,
                 const Eigen::MatrixXi &F);

    // number of boundary loops
    int nb() const {
        return boundaryLoops.size();
    }

    // number of constraint cycles
    // (i.e., number of boundary loops minus one)
    int nc() const {
        return nb() - 1;
    }

    int nei() const {
        return innerEdgesList.size();
    }

public:
    Eigen::MatrixXi EV, FE, EF;
    Eigen::MatrixXi TT, TTi;
    std::vector<std::vector<int>> FF;
    std::vector<std::vector<int>> boundaryLoops;

    // 1 if the edge is on the boundary, 0 otherwise
    std::vector<int> isBoundaryEdge;

    // -1 if the vertex is not on the boundary, otherwise the index of the boundary loop it belongs to
    std::vector<int> isBoundaryVertex;

    // -1 if the face is not on the boundary, otherwise the index of the boundary loop it belongs to
    std::vector<int> isBoundaryFace;

    // list of boundary edges
    std::vector<int> innerEdgesList;

    Eigen::SparseMatrix<double> EdgeSliceMat;
};

} // namespace zxh::framefield_to_quad