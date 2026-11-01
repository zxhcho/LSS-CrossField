#include <framefield_to_quad/topology.h>

#include <igl/edge_topology.h>
#include <igl/boundary_loop.h>
#include <igl/triangle_triangle_adjacency.h>

#include <limits>

namespace zxh::framefield_to_quad {

int dijkstra_with_barrier(
    const Eigen::MatrixXd &V,
    const std::vector<std::vector<int>> &VV,
    const int &source,
    const std::set<int> &targets,
    const std::set<int> &barrier,
    Eigen::VectorXd &min_distance,
    Eigen::VectorXi &previous) {
    int numV = VV.size();

    min_distance.setConstant(numV, 1, std::numeric_limits<double>::infinity());
    min_distance[source] = 0;
    previous.setConstant(numV, 1, -1);
    std::set<std::pair<double, int>> vertex_queue;
    vertex_queue.insert(std::make_pair(min_distance[source], source));

    while (!vertex_queue.empty()) {
        double dist = vertex_queue.begin()->first;
        int u = vertex_queue.begin()->second;
        vertex_queue.erase(vertex_queue.begin());

        if (targets.find(u) != targets.end())
            return u;

        // Visit each edge exiting u
        const std::vector<int> &neighbors = VV[u];
        for (std::vector<int>::const_iterator neighbor_iter = neighbors.begin();
             neighbor_iter != neighbors.end();
             neighbor_iter++) {
            int v = *neighbor_iter;
            double distance_through_u = dist + (V.row(u) - V.row(v)).norm();
            if (barrier.find(v) != barrier.end())
                distance_through_u = std::numeric_limits<double>::infinity();
            if (distance_through_u < min_distance[v]) {
                vertex_queue.erase(std::make_pair(min_distance[v], v));

                min_distance[v] = distance_through_u;
                previous[v] = u;
                vertex_queue.insert(std::make_pair(min_distance[v], v));
            }
        }
    }
    return -1;
}

MeshTopology::MeshTopology(
    const Eigen::MatrixXd &V,
    const Eigen::MatrixXi &F) {
    const int nf = F.rows();

    igl::edge_topology(V, F, EV, FE, EF);
    igl::boundary_loop(F, boundaryLoops);

    const int nb = boundaryLoops.size();
    const int ne = EV.rows();

    // detect boundary edges
    isBoundaryEdge.resize(ne, 0);
    for (int ei = 0; ei < EF.rows(); ei++) {
        if ((EF(ei, 1) == -1) || (EF(ei, 0) == -1)) {
            isBoundaryEdge[ei] = 1;
        }
    }

    // gather inner edges
    for (int ei = 0; ei < EV.rows(); ei++) {
        if (!(isBoundaryEdge[ei]))
            innerEdgesList.push_back(ei);
    }
    const int nei = innerEdgesList.size();

    // edge slice matrix to map all edges to inner edges
    std::vector<Eigen::Triplet<double>> EdgeSliceTriplets;
    for (int ei = 0; ei < innerEdgesList.size(); ei++) {
        EdgeSliceTriplets.push_back(Eigen::Triplet<double>(innerEdgesList[ei], ei, 1.0));
    }
    EdgeSliceMat.resize(ne, nei);
    EdgeSliceMat.setFromTriplets(EdgeSliceTriplets.begin(), EdgeSliceTriplets.end());

    // adjacency between faces
    FF.resize(nf);
    igl::triangle_triangle_adjacency(F, TT, TTi);
    for (int fi = 0; fi < nf; fi++) {
        for (int j = 0; j < 3; j++) {
            if (TT(fi, j) != -1)
                FF[fi].push_back(TT(fi, j));
        }
    }

    // mark which boundary loop each vertex belongs to
    isBoundaryVertex.resize(V.rows(), -1);
    for (int i = 0; i < nb; i++) {
        const auto &boundary_loop = boundaryLoops[i];
        for (int j = 0; j < boundary_loop.size(); j++) {
            isBoundaryVertex[boundary_loop[j]] = i;
        }
    }

    // mark which boundary loop each face belongs to
    isBoundaryFace.resize(nf, -1);
    for (int fi = 0; fi < nf; fi++) {
        const int v0 = F(fi, 0), v1 = F(fi, 1), v2 = F(fi, 2);
        // if there is 2 and only 2 vertices of the face is on the boundary, then the face is marked as boundary face, and we store the boundary loop index
        if ((isBoundaryVertex[v0] != -1 && isBoundaryVertex[v1] != -1) ||
            (isBoundaryVertex[v1] != -1 && isBoundaryVertex[v2] != -1) ||
            (isBoundaryVertex[v2] != -1 && isBoundaryVertex[v0] != -1)) {
            const int bi = isBoundaryVertex[v0] != -1
                               ? isBoundaryVertex[v0]
                           : isBoundaryVertex[v1] != -1 ? isBoundaryVertex[v1]
                                                        : isBoundaryVertex[v2];
            isBoundaryFace[fi] = bi;
        }
    }
}

} // namespace zxh::framefield_to_quad