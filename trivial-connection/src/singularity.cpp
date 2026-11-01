#include <Eigen/Dense>
#include <Eigen/Geometry>

#include <igl/boundary_loop.h>
#include <igl/barycenter.h>
#include <igl/gaussian_curvature.h>
#include <igl/dijkstra.h>
#include <igl/edge_topology.h>
#include <igl/triangle_triangle_adjacency.h>

#include <directional/rotation_to_raw.h>

#include <spdlog/spdlog.h>

#include <cmath>
#include <limits>
#include <set>
#include <vector>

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

namespace zxh::framefield_to_quad {

int dual_cycles_with_boundary_constraint(
    const directional::TriMesh &mesh,
    Eigen::SparseMatrix<double> &basisCycles,
    Eigen::VectorXd &cycleCurvature) {
    using namespace Eigen;
    using namespace std;

    const auto &V = mesh.V;
    const auto &F = mesh.F;

    const int numV = V.rows();
    const int numF = F.rows();

    Eigen::MatrixXi EV, FE, EF;
    igl::edge_topology(V, F, EV, FE, EF);

    std::vector<std::vector<int>> boundaryLoops;
    igl::boundary_loop(F, boundaryLoops);
    const int nb = boundaryLoops.size();

    igl::gaussian_curvature(V, F, cycleCurvature);
    for (const auto &boundary_loop : boundaryLoops) {
        for (int idx : boundary_loop) {
            cycleCurvature(idx) -= M_PI;
        }
    }

    std::vector<int> isBoundaryEdge(EV.rows(), 0);
    for (int i = 0; i < EF.rows(); i++) {
        if ((EF(i, 1) == -1) || (EF(i, 0) == -1)) {
            isBoundaryEdge[i] = 1;
        }
    }

    // all 1-ring cycles, including boundaries
    vector<Triplet<double>> basisCycleTriplets(EV.rows() * 2);
    for (int i = 0; i < EV.rows(); i++) {
        basisCycleTriplets.push_back(Triplet<double>(EV(i, 0), i, -1.0));
        basisCycleTriplets.push_back(Triplet<double>(EV(i, 1), i, 1.0));
    }

    basisCycles.resize(numV, EV.rows());
    basisCycles.setFromTriplets(basisCycleTriplets.begin(), basisCycleTriplets.end());

    VectorXi isBoundary = VectorXi::Zero(numV);
    for (const auto &boundary_loop : boundaryLoops) {
        for (int idx : boundary_loop) {
            isBoundary(idx) = 1;
        }
    }

    std::vector<int> innerEdgesList;
    for (int i = 0; i < EV.rows(); i++)
        if (!(isBoundaryEdge[i]))
            innerEdgesList.push_back(i);

    // creating slicing matrices
    std::vector<Triplet<double>> colSliceTriplets;
    for (int i = 0; i < innerEdgesList.size(); i++)
        colSliceTriplets.push_back(Triplet<double>(innerEdgesList[i], i, 1.0));
    SparseMatrix<double> colSliceMat(basisCycles.cols(), innerEdgesList.size());
    colSliceMat.setFromTriplets(colSliceTriplets.begin(), colSliceTriplets.end());

    basisCycles = basisCycles * colSliceMat;

    return 0;
}

int dual_cycles_with_multi_boundary_constraint(
    const directional::TriMesh &mesh,
    Eigen::SparseMatrix<double> &basisCycles,
    Eigen::VectorXd &cycleCurvature) {
    using namespace Eigen;
    using namespace std;

    const auto &V = mesh.V;
    const auto &F = mesh.F;

    const int numV = V.rows();
    const int numF = F.rows();

    Eigen::MatrixXi EV, FE, EF;
    igl::edge_topology(V, F, EV, FE, EF);

    std::vector<std::vector<int>> boundaryLoops;
    igl::boundary_loop(F, boundaryLoops);
    const int nb = boundaryLoops.size();

    cycleCurvature.resize(numV + nb - 1);
    Eigen::VectorXd gaussianCurvature;
    igl::gaussian_curvature(V, F, gaussianCurvature);
    cycleCurvature.head(numV) = gaussianCurvature;
    for (const auto &boundary_loop : boundaryLoops) {
        for (int idx : boundary_loop) {
            cycleCurvature(idx) -= M_PI;
        }
    }

    std::vector<int> isBoundaryEdge(EV.rows(), 0);
    for (int i = 0; i < EF.rows(); i++) {
        if ((EF(i, 1) == -1) || (EF(i, 0) == -1)) {
            isBoundaryEdge[i] = 1;
        }
    }

    // all 1-ring cycles, including boundaries
    vector<Triplet<double>> basisCycleTriplets(EV.rows() * 2);
    for (int i = 0; i < EV.rows(); i++) {
        basisCycleTriplets.push_back(Triplet<double>(EV(i, 0), i, -1.0));
        basisCycleTriplets.push_back(Triplet<double>(EV(i, 1), i, 1.0));
    }

    if (nb > 1) {
        // triangle-triangle adjacency list
        MatrixXi TT, TTi;
        igl::triangle_triangle_adjacency(F, TT, TTi);
        std::vector<std::vector<int>> FF(numF);
        for (int fi = 0; fi < numF; fi++) {
            for (int j = 0; j < 3; j++) {
                if (TT(fi, j) != -1)
                    FF[fi].push_back(TT(fi, j));
            }
        }

        // mark which boundary loop each vertex belongs to
        std::vector<int> is_boundary_vertex(numV, -1);
        for (int i = 0; i < nb; i++) {
            const auto &boundary_loop = boundaryLoops[i];
            for (int j = 0; j < boundary_loop.size(); j++) {
                is_boundary_vertex[boundary_loop[j]] = i;
            }
        }

        std::vector<int> is_boundary_face(numF, -1);
        for (int fi = 0; fi < numF; fi++) {
            const int v0 = F(fi, 0), v1 = F(fi, 1), v2 = F(fi, 2);
            // if there is 2 and only 2 vertices of the face is on the boundary, then the face is marked as boundary face, and we store the boundary loop index
            if ((is_boundary_vertex[v0] != -1 && is_boundary_vertex[v1] != -1) ||
                (is_boundary_vertex[v1] != -1 && is_boundary_vertex[v2] != -1) ||
                (is_boundary_vertex[v2] != -1 && is_boundary_vertex[v0] != -1)) {
                const int bi = is_boundary_vertex[v0] != -1
                                   ? is_boundary_vertex[v0]
                               : is_boundary_vertex[v1] != -1 ? is_boundary_vertex[v1]
                                                              : is_boundary_vertex[v2];
                is_boundary_face[fi] = bi;
            }
        }

        // find one face for each boundary loop
        std::vector<std::vector<int>> boundary_faces(nb);
        std::set<int> barrier;

        for (int fi = 0; fi < numF; fi++) {
            if (is_boundary_face[fi] != -1) {
                boundary_faces[is_boundary_face[fi]].push_back(fi);
                barrier.insert(fi);
            }
        }

        Eigen::MatrixXd BC;
        igl::barycenter(V, F, BC);

        // compute shortest paths from the source faces to all other faces
        for (int bi = 0; bi < nb - 1; bi++) {
            Eigen::VectorXd min_distance;
            Eigen::VectorXi previous;

            const int source = boundary_faces[bi][0];
            // const int target = boundary_faces[bi + 1][0];
            const Eigen::Vector3d source_barycenter = BC.row(source);

            // find the closest face to the source face in the next boundary loop
            std::vector<double> distances(boundary_faces[bi + 1].size(), 0);
            for (int i = 0; i < boundary_faces[bi + 1].size(); i++) {
                const Eigen::Vector3d target_barycenter = BC.row(boundary_faces[bi + 1][i]);
                distances[i] = (source_barycenter - target_barycenter).norm();
            }
            const int target = boundary_faces[bi + 1][std::distance(distances.begin(), std::min_element(distances.begin(), distances.end()))];

            std::set<int> targets{target};
            barrier.erase(source);
            barrier.erase(target);
            dijkstra_with_barrier(BC, FF, source, targets, barrier, min_distance, previous);
            std::vector<int> path;
            igl::dijkstra(target, previous, path);
            // for (int i = 0; i < path.size(); i++) {
            //     std::cout << path[i] << ", ";
            // }
            // std::cout << std::endl;

            // find the edge indices on the path
            std::vector<int> path_edges(path.size() - 1, -1);
            for (int i = 0; i < path.size() - 1; i++) {
                const int f0 = path[i], f1 = path[i + 1];
                const auto &f0e = FE.row(f0);
                const auto &f1e = FE.row(f1);
                // find the common edge
                for (int j = 0; j < 3; j++) {
                    for (int k = 0; k < 3; k++) {
                        if (f0e(j) == f1e(k)) {
                            path_edges[i] = f0e(j);
                            break;
                        }
                    }
                }
            }

            // determine the sign of the edges on the path
            for (int pi = 0; pi < path_edges.size(); pi++) {
                const int ei = path_edges[pi];
                const int f0 = path[pi];
                const auto &face = F.row(f0);
                const int e0 = EV(ei, 0),
                          e1 = EV(ei, 1);
                //   find counter-clockwise or clockwise
                const int is_counter_clockwise =
                    (face(0) == e0 && face(1) == e1) ||
                    (face(1) == e0 && face(2) == e1) ||
                    (face(2) == e0 && face(0) == e1);
                const double sign = is_counter_clockwise ? 1 : -1;
                basisCycleTriplets.push_back(Triplet<double>(numV + bi, ei, sign));
            }

            // determine the parallel transport angles on the path
            // For planar case, we can ignore the connection
            int source_edge, target_edge;
            for (int i = 0; i < 3; i++) {
                if (isBoundaryEdge[FE(source, i)]) {
                    source_edge = FE(source, i);
                    break;
                }
            }
            for (int i = 0; i < 3; i++) {
                if (isBoundaryEdge[FE(target, i)]) {
                    target_edge = FE(target, i);
                    break;
                }
            }
            Eigen::Vector3d source_edge_vec =
                V.row(EV(source_edge, 1)) - V.row(EV(source_edge, 0));
            Eigen::Vector3d target_edge_vec =
                V.row(EV(target_edge, 1)) - V.row(EV(target_edge, 0));
            double angle_source_to_target =
                atan2(target_edge_vec(1), target_edge_vec(0)) -
                atan2(source_edge_vec(1), source_edge_vec(0));
            while (angle_source_to_target < 0)
                angle_source_to_target += M_PI_2;
            while (angle_source_to_target > M_PI_2)
                angle_source_to_target -= M_PI_2;
            cycleCurvature(numV + bi) = angle_source_to_target;
        }
    }

    basisCycles.resize(numV + nb - 1, EV.rows());
    basisCycles.setFromTriplets(basisCycleTriplets.begin(), basisCycleTriplets.end());

    VectorXi isBoundary = VectorXi::Zero(numV);
    for (const auto &boundary_loop : boundaryLoops) {
        for (int idx : boundary_loop) {
            isBoundary(idx) = 1;
        }
    }

    std::vector<int> innerEdgesList;
    for (int i = 0; i < EV.rows(); i++)
        if (!(isBoundaryEdge[i]))
            innerEdgesList.push_back(i);

    // creating slicing matrices
    std::vector<Triplet<double>> colSliceTriplets;
    for (int i = 0; i < innerEdgesList.size(); i++)
        colSliceTriplets.push_back(Triplet<double>(innerEdgesList[i], i, 1.0));
    SparseMatrix<double> colSliceMat(basisCycles.cols(), innerEdgesList.size());
    colSliceMat.setFromTriplets(colSliceTriplets.begin(), colSliceTriplets.end());

    basisCycles = basisCycles * colSliceMat;

    return 0;
}

int index_prescription_with_boundary_constraint(
    const directional::TriMesh &mesh,
    const Eigen::VectorXi &cycleIndices,
    const int N,
    const double globalRotation,
    directional::CartesianField &field,
    Eigen::VectorXd &rotationAngles,
    double &linfError) {
    using namespace Eigen;
    using namespace std;

    const int numV = mesh.V.rows();

    Eigen::SparseMatrix<double> basisCycles;
    Eigen::VectorXd cycleCurvatures;
    dual_cycles_with_boundary_constraint(mesh, basisCycles, cycleCurvatures);
    cycleCurvatures *= -1;
    for (int vi = 0; vi < mesh.V.rows(); vi++) {
        cycleCurvatures(vi) += M_PI_2 * cycleIndices(vi);
    }

    Eigen::SimplicialLDLT<Eigen::SparseMatrix<double>> ldltSolver;
    SparseMatrix<double> AAt = basisCycles * basisCycles.transpose();
    ldltSolver.compute(AAt);

    VectorXd innerRotationAngles = basisCycles.transpose() * ldltSolver.solve(cycleCurvatures);
    rotationAngles.conservativeResize(field.tb->adjSpaces.rows());
    rotationAngles.setZero();
    for (int i = 0; i < field.tb->innerAdjacencies.rows(); i++)
        rotationAngles(field.tb->innerAdjacencies(i)) = innerRotationAngles(i);
    linfError = (basisCycles * innerRotationAngles - cycleCurvatures).template lpNorm<Infinity>();

    directional::rotation_to_raw(*(field.tb), rotationAngles, N, globalRotation, field);

    return 0;
}

// Function to calculate Cartesian Product recursively
template <typename T>
void cartesianProduct(
    const std::vector<std::vector<T>> &vec,
    std::vector<T> current,
    size_t depth,
    std::vector<std::vector<T>> &result) {
    if (depth == vec.size()) {
        result.push_back(current);
        return;
    }

    for (size_t i = 0; i < vec[depth].size(); ++i) {
        current.push_back(vec[depth][i]);
        cartesianProduct(vec, current, depth + 1, result);
        current.pop_back();
    }
}

int index_prescription_with_multi_boundary_constraint(
    const directional::TriMesh &mesh,
    const Eigen::VectorXi &cycleIndices,
    const int N,
    const double globalRotation,
    directional::CartesianField &field,
    Eigen::VectorXd &rotationAngles,
    double &linfError) {
    using namespace Eigen;
    using namespace std;

    const int numV = mesh.V.rows();

    Eigen::SparseMatrix<double> basisCycles;
    Eigen::VectorXd cycleCurvatures;
    dual_cycles_with_multi_boundary_constraint(mesh, basisCycles, cycleCurvatures);
    cycleCurvatures *= -1;
    for (int vi = 0; vi < mesh.V.rows(); vi++) {
        cycleCurvatures(vi) += M_PI_2 * cycleIndices(vi);
    }

    Eigen::SimplicialLDLT<Eigen::SparseMatrix<double>> ldltSolver;
    SparseMatrix<double> AAt = basisCycles * basisCycles.transpose();
    ldltSolver.compute(AAt);

    VectorXd innerRotationAngles = basisCycles.transpose() * ldltSolver.solve(cycleCurvatures);
    rotationAngles.conservativeResize(field.tb->adjSpaces.rows());
    rotationAngles.setZero();
    for (int i = 0; i < field.tb->innerAdjacencies.rows(); i++)
        rotationAngles(field.tb->innerAdjacencies(i)) = innerRotationAngles(i);

    double min_norm = rotationAngles.squaredNorm();
    const int nb = basisCycles.rows() - numV;

    // all possible modified path constraints
    vector<vector<double>> all_curls;
    for (int bi = 0; bi < nb; bi++) {
        double path_curl = -cycleCurvatures(numV + bi);
        vector<double> curls;
        for (int j = -4; j <= 4; j++) {
            if (j == 0)
                continue;
            const double new_path_curl = path_curl + j * M_PI_2;
            if (new_path_curl > -2 * M_PI && new_path_curl < 2 * M_PI) {
                curls.push_back(new_path_curl);
            }
        }
        all_curls.push_back(curls);
    }

    std::vector<double> current;
    std::vector<std::vector<double>> curls_cartisian_product;
    cartesianProduct(all_curls, current, 0, curls_cartisian_product);

    for (const auto &curls : curls_cartisian_product) {
        VectorXd curl = cycleCurvatures;
        for (int j = 0; j < curls.size(); j++)
            curl(numV + j) = -curls[j];
        VectorXd angles = basisCycles.transpose() * ldltSolver.solve(curl);
        const double new_norm = angles.squaredNorm();
        const double error = (basisCycles * angles - curl).template lpNorm<Infinity>();

        if (new_norm < min_norm && error < 1e-6) {
            linfError = error;
            min_norm = new_norm;
            for (int i = 0; i < field.tb->innerAdjacencies.rows(); i++)
                rotationAngles(field.tb->innerAdjacencies(i)) = angles(i);
        }

        directional::rotation_to_raw(*(field.tb), rotationAngles, N, globalRotation, field);
    }
    return 0;
}

int dual_cycles_with_multi_boundary_constraint_manifold(
    const directional::TriMesh &mesh,
    Eigen::SparseMatrix<double> &basisCycles,
    Eigen::VectorXd &cycleCurvature) {
    using namespace Eigen;
    using namespace std;

    const auto &V = mesh.V;
    const auto &F = mesh.F;
    const auto &FN = mesh.faceNormals;

    const int numV = V.rows();
    const int numF = F.rows();

    Eigen::MatrixXi EV, FE, EF;
    igl::edge_topology(V, F, EV, FE, EF);

    std::vector<std::vector<int>> boundaryLoops;
    igl::boundary_loop(F, boundaryLoops);
    const int nb = boundaryLoops.size();

    cycleCurvature.resize(numV + nb - 1);
    Eigen::VectorXd gaussianCurvature;
    igl::gaussian_curvature(V, F, gaussianCurvature);
    cycleCurvature.head(numV) = gaussianCurvature;
    for (const auto &boundary_loop : boundaryLoops) {
        for (int idx : boundary_loop) {
            cycleCurvature(idx) -= M_PI;
        }
    }

    std::vector<int> isBoundaryEdge(EV.rows(), 0);
    for (int i = 0; i < EF.rows(); i++) {
        if ((EF(i, 1) == -1) || (EF(i, 0) == -1)) {
            isBoundaryEdge[i] = 1;
        }
    }

    // all 1-ring cycles, including boundaries
    vector<Triplet<double>> basisCycleTriplets(EV.rows() * 2);
    for (int i = 0; i < EV.rows(); i++) {
        basisCycleTriplets.push_back(Triplet<double>(EV(i, 0), i, -1.0));
        basisCycleTriplets.push_back(Triplet<double>(EV(i, 1), i, 1.0));
    }

    if (nb > 1) {
        // triangle-triangle adjacency list
        MatrixXi TT, TTi;
        igl::triangle_triangle_adjacency(F, TT, TTi);
        std::vector<std::vector<int>> FF(numF);
        for (int fi = 0; fi < numF; fi++) {
            for (int j = 0; j < 3; j++) {
                if (TT(fi, j) != -1)
                    FF[fi].push_back(TT(fi, j));
            }
        }

        // mark which boundary loop each vertex belongs to
        std::vector<int> is_boundary_vertex(numV, -1);
        for (int i = 0; i < nb; i++) {
            const auto &boundary_loop = boundaryLoops[i];
            for (int j = 0; j < boundary_loop.size(); j++) {
                is_boundary_vertex[boundary_loop[j]] = i;
            }
        }

        std::vector<int> is_boundary_face(numF, -1);
        for (int fi = 0; fi < numF; fi++) {
            const int v0 = F(fi, 0), v1 = F(fi, 1), v2 = F(fi, 2);
            // if there is 2 and only 2 vertices of the face is on the boundary, then the face is marked as boundary face, and we store the boundary loop index
            if ((is_boundary_vertex[v0] != -1 && is_boundary_vertex[v1] != -1) ||
                (is_boundary_vertex[v1] != -1 && is_boundary_vertex[v2] != -1) ||
                (is_boundary_vertex[v2] != -1 && is_boundary_vertex[v0] != -1)) {
                const int bi = is_boundary_vertex[v0] != -1
                                   ? is_boundary_vertex[v0]
                               : is_boundary_vertex[v1] != -1 ? is_boundary_vertex[v1]
                                                              : is_boundary_vertex[v2];
                is_boundary_face[fi] = bi;
            }
        }

        // find one face for each boundary loop
        std::vector<std::vector<int>> boundary_faces(nb);
        std::set<int> barrier;

        for (int fi = 0; fi < numF; fi++) {
            if (is_boundary_face[fi] != -1) {
                boundary_faces[is_boundary_face[fi]].push_back(fi);
                barrier.insert(fi);
            }
        }

        Eigen::MatrixXd BC;
        igl::barycenter(V, F, BC);

        // compute shortest paths from the source faces to all other faces
        for (int bi = 0; bi < nb - 1; bi++) {
            Eigen::VectorXd min_distance;
            Eigen::VectorXi previous;

            const int source = boundary_faces[bi][0];
            // const int target = boundary_faces[bi + 1][0];
            const Eigen::Vector3d source_barycenter = BC.row(source);

            // find the closest face to the source face in the next boundary loop
            std::vector<double> distances(boundary_faces[bi + 1].size(), 0);
            for (int i = 0; i < boundary_faces[bi + 1].size(); i++) {
                const Eigen::Vector3d target_barycenter = BC.row(boundary_faces[bi + 1][i]);
                distances[i] = (source_barycenter - target_barycenter).norm();
            }
            const int target = boundary_faces[bi + 1][std::distance(distances.begin(), std::min_element(distances.begin(), distances.end()))];

            std::set<int> targets{target};
            barrier.erase(source);
            barrier.erase(target);
            dijkstra_with_barrier(BC, FF, source, targets, barrier, min_distance, previous);
            std::vector<int> path;
            igl::dijkstra(target, previous, path);
            // for (int i = 0; i < path.size(); i++) {
            //     std::cout << path[i] << ", ";
            // }
            // std::cout << std::endl;

            // find the edge indices on the path
            std::vector<int> path_edges(path.size() - 1, -1);
            for (int i = 0; i < path.size() - 1; i++) {
                const int f0 = path[i], f1 = path[i + 1];
                const auto &f0e = FE.row(f0);
                const auto &f1e = FE.row(f1);
                // find the common edge
                for (int j = 0; j < 3; j++) {
                    for (int k = 0; k < 3; k++) {
                        if (f0e(j) == f1e(k)) {
                            path_edges[i] = f0e(j);
                            break;
                        }
                    }
                }
            }

            // determine the sign of the edges on the path
            for (int pi = 0; pi < path_edges.size(); pi++) {
                const int ei = path_edges[pi];
                const int f0 = path[pi];
                const auto &face = F.row(f0);
                const int e0 = EV(ei, 0),
                          e1 = EV(ei, 1);
                //   find counter-clockwise or clockwise
                const int is_counter_clockwise =
                    (face(0) == e0 && face(1) == e1) ||
                    (face(1) == e0 && face(2) == e1) ||
                    (face(2) == e0 && face(0) == e1);
                const double sign = is_counter_clockwise ? 1 : -1;
                basisCycleTriplets.push_back(Triplet<double>(numV + bi, ei, sign));
            }

            // determine the parallel transport angles along the path
            int source_edge, target_edge;
            for (int i = 0; i < 3; i++) {
                if (isBoundaryEdge[FE(source, i)]) {
                    source_edge = FE(source, i);
                    break;
                }
            }
            for (int i = 0; i < 3; i++) {
                if (isBoundaryEdge[FE(target, i)]) {
                    target_edge = FE(target, i);
                    break;
                }
            }
            Eigen::Vector3d source_edge_vec =
                V.row(EV(source_edge, 1)) - V.row(EV(source_edge, 0));
            Eigen::Vector3d target_edge_vec =
                V.row(EV(target_edge, 1)) - V.row(EV(target_edge, 0));

            // spdlog::info("path: {} to {}, source: {}, target: {}", *path.begin(), *path.rbegin(), source, target);
            // parallel transport source edge along the whole path
            for (int pi = path.size() - 1; pi > 0; pi--) {
                const int f0 = path[pi];
                const int f1 = path[pi - 1];
                const Eigen::Vector3d n0 = FN.row(f0).normalized();
                const Eigen::Vector3d n1 = FN.row(f1).normalized();

                // Calculate the rotation angle that aligns n0 to the same direction as n1
                const Eigen::Vector3d axis = n0.cross(n1).normalized();
                const double angle = acos(std::max(-1.0, std::min(1.0, n0.dot(n1))));
                Eigen::AngleAxisd rotation(angle, axis);
                source_edge_vec = rotation * source_edge_vec;
            }

            double angle_source_to_target =
                atan2(target_edge_vec(1), target_edge_vec(0)) -
                atan2(source_edge_vec(1), source_edge_vec(0));
            while (angle_source_to_target < 0)
                angle_source_to_target += M_PI_2;
            while (angle_source_to_target > M_PI_2)
                angle_source_to_target -= M_PI_2;
            cycleCurvature(numV + bi) = angle_source_to_target;
        }
    }

    basisCycles.resize(numV + nb - 1, EV.rows());
    basisCycles.setFromTriplets(basisCycleTriplets.begin(), basisCycleTriplets.end());

    VectorXi isBoundary = VectorXi::Zero(numV);
    for (const auto &boundary_loop : boundaryLoops) {
        for (int idx : boundary_loop) {
            isBoundary(idx) = 1;
        }
    }

    std::vector<int> innerEdgesList;
    for (int i = 0; i < EV.rows(); i++)
        if (!(isBoundaryEdge[i]))
            innerEdgesList.push_back(i);

    // creating slicing matrices
    std::vector<Triplet<double>> colSliceTriplets;
    for (int i = 0; i < innerEdgesList.size(); i++)
        colSliceTriplets.push_back(Triplet<double>(innerEdgesList[i], i, 1.0));
    SparseMatrix<double> colSliceMat(basisCycles.cols(), innerEdgesList.size());
    colSliceMat.setFromTriplets(colSliceTriplets.begin(), colSliceTriplets.end());

    basisCycles = basisCycles * colSliceMat;

    return 0;
}

int index_prescription_with_multi_boundary_constraint_manifold(
    const directional::TriMesh &mesh,
    const Eigen::VectorXi &cycleIndices,
    const int N,
    const double globalRotation,
    directional::CartesianField &field,
    Eigen::VectorXd &rotationAngles,
    double &linfError) {
    using namespace Eigen;
    using namespace std;

    const int numV = mesh.V.rows();

    Eigen::SparseMatrix<double> basisCycles;
    Eigen::VectorXd cycleCurvatures;
    dual_cycles_with_multi_boundary_constraint_manifold(mesh, basisCycles, cycleCurvatures);
    cycleCurvatures *= -1;
    for (int vi = 0; vi < mesh.V.rows(); vi++) {
        cycleCurvatures(vi) += M_PI_2 * cycleIndices(vi);
    }

    Eigen::SimplicialLDLT<Eigen::SparseMatrix<double>> ldltSolver;
    SparseMatrix<double> AAt = basisCycles * basisCycles.transpose();
    ldltSolver.compute(AAt);

    VectorXd innerRotationAngles = basisCycles.transpose() * ldltSolver.solve(cycleCurvatures);
    rotationAngles.conservativeResize(field.tb->adjSpaces.rows());
    rotationAngles.setZero();
    for (int i = 0; i < field.tb->innerAdjacencies.rows(); i++)
        rotationAngles(field.tb->innerAdjacencies(i)) = innerRotationAngles(i);

    double min_norm = rotationAngles.squaredNorm();
    const int nb = basisCycles.rows() - numV;

    // all possible modified path constraints
    vector<vector<double>> all_curls;
    for (int bi = 0; bi < nb; bi++) {
        double path_curl = -cycleCurvatures(numV + bi);
        vector<double> curls;
        for (int j = -4; j <= 4; j++) {
            if (j == 0)
                continue;
            const double new_path_curl = path_curl + j * M_PI_2;
            if (new_path_curl > -2 * M_PI && new_path_curl < 2 * M_PI) {
                curls.push_back(new_path_curl);
            }
        }
        all_curls.push_back(curls);
    }

    std::vector<double> current;
    std::vector<std::vector<double>> curls_cartisian_product;
    cartesianProduct(all_curls, current, 0, curls_cartisian_product);

    for (const auto &curls : curls_cartisian_product) {
        VectorXd curl = cycleCurvatures;
        for (int j = 0; j < curls.size(); j++)
            curl(numV + j) = -curls[j];
        VectorXd angles = basisCycles.transpose() * ldltSolver.solve(curl);
        const double new_norm = angles.squaredNorm();
        const double error = (basisCycles * angles - curl).template lpNorm<Infinity>();

        if (new_norm < min_norm && error < 1e-6) {
            linfError = error;
            min_norm = new_norm;
            for (int i = 0; i < field.tb->innerAdjacencies.rows(); i++)
                rotationAngles(field.tb->innerAdjacencies(i)) = angles(i);
        }

        directional::rotation_to_raw(*(field.tb), rotationAngles, N, globalRotation, field);
    }
    return 0;
}

} // namespace zxh::framefield_to_quad