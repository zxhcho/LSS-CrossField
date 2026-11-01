#include <framefield_to_quad/cycles.h>

#include <igl/gaussian_curvature.h>
#include <igl/dijkstra.h>
#include <igl/triangle_triangle_adjacency.h>

#include <cmath>
#include <spdlog/spdlog.h>

namespace zxh::framefield_to_quad {

// Truncate angle to [0, M_PI_2]
inline double trunct_angle(double angle) {
    angle = std::fmod(angle, M_PI_2);
    if (angle < 0)
        angle += M_PI_2;
    return angle;
}

int cycles_inner(
    const directional::TriMesh &mesh,
    const MeshTopology &mesh_topo,
    Eigen::SparseMatrix<double> &cycles,
    Eigen::VectorXd &curv) {

    const auto &V = mesh.V;
    const auto &F = mesh.F;
    const int nv = V.rows();
    const int nf = F.rows();

    const auto &boundaryLoops = mesh_topo.boundaryLoops;
    const auto &EV = mesh_topo.EV;
    const int ne = EV.rows();

    // gather curvatures, especially for non-planer case
    curv = Eigen::VectorXd::Zero(nv);
    igl::gaussian_curvature(V, F, curv);
    for (const auto &boundary_loop : boundaryLoops) {
        for (int idx : boundary_loop) {
            curv(idx) -= M_PI; //* deal with boundary aligment in single boundary
        }
    }

    // cycle adjacency matrix
    std::vector<Eigen::Triplet<double>> cycleTriplets;
    cycleTriplets.reserve(ne * 2);
    for (int ei = 0; ei < EV.rows(); ei++) {
        cycleTriplets.push_back(Eigen::Triplet<double>(EV(ei, 0), ei, -1.0));
        cycleTriplets.push_back(Eigen::Triplet<double>(EV(ei, 1), ei, 1.0));
    }
    cycles.resize(nv, ne);
    cycles.setFromTriplets(cycleTriplets.begin(), cycleTriplets.end());
    cycles = cycles * mesh_topo.EdgeSliceMat;

    return 0;
}

int cycles_boundary(
    const directional::TriMesh &mesh,
    const MeshTopology &mesh_topo,
    Eigen::SparseMatrix<double> &cycles,
    Eigen::VectorXd &curv,
    const bool is_planer) {
    const auto &V = mesh.V;
    const auto &F = mesh.F;

    const int nv = V.rows();
    const int nf = F.rows();
    const int nc = mesh_topo.nc();
    const int nb = mesh_topo.nb();

    // boundary cycle constraint is only meaningful for meshes with multiple boundary loops
    assert(nc >= 1);

    const auto &BC = mesh.barycenters;
    const auto &FN = mesh.faceNormals;
    const auto &TT = mesh_topo.TT;
    const auto &FF = mesh_topo.FF;
    const auto &FE = mesh_topo.FE;
    const auto &EV = mesh_topo.EV;
    const auto &isBoundaryVertex = mesh_topo.isBoundaryVertex;
    const auto &isBoundaryFace = mesh_topo.isBoundaryFace;
    const auto &isBoundaryEdge = mesh_topo.isBoundaryEdge;

    std::vector<Eigen::Triplet<double>> cycleTriplets;
    cycleTriplets.reserve(nc * 100);
    curv = Eigen::VectorXd::Zero(nc);
    if (nc >= 1) {
        // find one face for each boundary loop
        std::vector<std::vector<int>> boundary_faces(nb);
        std::set<int> barrier;

        for (int fi = 0; fi < nf; fi++) {
            const int bi = isBoundaryFace[fi];
            if (bi != -1) {
                boundary_faces[bi].push_back(fi);
                barrier.insert(fi);
            }
        }

        // compute shortest paths from the source faces to all other faces
        for (int bi = 0; bi < nc; bi++) {
            Eigen::VectorXd min_distance;
            Eigen::VectorXi previous;

            const int source = boundary_faces[bi][0];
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
                cycleTriplets.push_back(Eigen::Triplet<double>(bi, ei, sign));
            }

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

            Eigen::Vector3d source_edge_vec = V.row(EV(source_edge, 1)) - V.row(EV(source_edge, 0));
            const Eigen::Vector3d target_edge_vec = V.row(EV(target_edge, 1)) - V.row(EV(target_edge, 0));

            if (!is_planer) {
                // parallel transport the vec along the path
                // For planar case, we can skip this step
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
            }

            const double angle_source_to_target = atan2(target_edge_vec(1), target_edge_vec(0)) -
                                                  atan2(source_edge_vec(1), source_edge_vec(0));
            curv(bi) = trunct_angle(angle_source_to_target);
        }
    }
    cycles.resize(nc, EV.rows());
    cycles.setFromTriplets(cycleTriplets.begin(), cycleTriplets.end());
    cycles = cycles * mesh_topo.EdgeSliceMat;

    return 0;
}

int cycles_hybrid(
    const directional::TriMesh &mesh,
    const MeshTopology &mesh_topo,
    Eigen::SparseMatrix<double> &cycles,
    Eigen::VectorXd &curv,
    const bool is_planer) {

    const auto &V = mesh.V;
    const auto &F = mesh.F;
    const int nv = V.rows();
    const int nf = F.rows();

    const int nc = mesh_topo.nc();
    const int nb = mesh_topo.nb();

    const auto &boundaryLoops = mesh_topo.boundaryLoops;
    const auto &EV = mesh_topo.EV;
    const auto &BC = mesh.barycenters;
    const auto &FN = mesh.faceNormals;
    const auto &TT = mesh_topo.TT;
    const auto &FF = mesh_topo.FF;
    const auto &FE = mesh_topo.FE;
    const auto &isBoundaryVertex = mesh_topo.isBoundaryVertex;
    const auto &isBoundaryFace = mesh_topo.isBoundaryFace;
    const auto &isBoundaryEdge = mesh_topo.isBoundaryEdge;
    const int ne = EV.rows();

    // gather curvatures, especially for non-planer case
    curv = Eigen::VectorXd::Zero(nv + nc);
    Eigen::VectorXd gaissian_curv;
    igl::gaussian_curvature(V, F, gaissian_curv);
    curv.head(nv) = gaissian_curv;
    for (const auto &boundary_loop : boundaryLoops) {
        for (int idx : boundary_loop) {
            curv(idx) -= M_PI; //* deal with boundary aligment in single boundary
        }
    }

    // cycle adjacency matrix
    std::vector<Eigen::Triplet<double>> cycleTriplets;
    cycleTriplets.reserve(ne * 2 + nc * 100);
    for (int ei = 0; ei < EV.rows(); ei++) {
        cycleTriplets.push_back(Eigen::Triplet<double>(EV(ei, 0), ei, -1.0));
        cycleTriplets.push_back(Eigen::Triplet<double>(EV(ei, 1), ei, 1.0));
    }
    if (nc >= 1) {
        // find one face for each boundary loop
        std::vector<std::vector<int>> boundary_faces(nb);
        std::set<int> barrier;

        for (int fi = 0; fi < nf; fi++) {
            const int bi = isBoundaryFace[fi];
            if (bi != -1) {
                boundary_faces[bi].push_back(fi);
                barrier.insert(fi);
            }
        }

        // compute shortest paths from the source faces to all other faces
        for (int bi = 0; bi < nc; bi++) {
            Eigen::VectorXd min_distance;
            Eigen::VectorXi previous;

            const int source = boundary_faces[bi][0];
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
                cycleTriplets.push_back(Eigen::Triplet<double>(nv + bi, ei, sign));
            }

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

            Eigen::Vector3d source_edge_vec = V.row(EV(source_edge, 1)) - V.row(EV(source_edge, 0));
            const Eigen::Vector3d target_edge_vec = V.row(EV(target_edge, 1)) - V.row(EV(target_edge, 0));

            if (!is_planer) {
                // parallel transport the vec along the path
                // For planar case, we can skip this step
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
            }

            const double angle_source_to_target = atan2(target_edge_vec(1), target_edge_vec(0)) -
                                                  atan2(source_edge_vec(1), source_edge_vec(0));
            curv(nv + bi) = trunct_angle(angle_source_to_target);
        }
    }

    cycles.resize(nv + nc, ne);
    cycles.setFromTriplets(cycleTriplets.begin(), cycleTriplets.end());
    cycles = cycles * mesh_topo.EdgeSliceMat;

    return 0;
}

} // namespace zxh::framefield_to_quad
