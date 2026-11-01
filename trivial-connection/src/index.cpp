#include <framefield_to_quad/index.h>
#include <framefield_to_quad/cycles.h>

#include <directional/rotation_to_raw.h>

#include <cmath>
#include <vector>

#include <spdlog/spdlog.h>

#include <Eigen/SparseCholesky>
#include <Eigen/SparseLU>
#include <Eigen/Sparse>

namespace zxh::framefield_to_quad {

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

std::vector<std::vector<double>> expand_boundary_constraints(
    Eigen::VectorXd &C) {
    std::vector<std::vector<double>> all_curls;
    int n_expand = 1;
    for (int ci = 0; ci < C.size(); ci++) {
        double curl = -C(ci);
        std::vector<double> curls;
        for (int j = -4; j <= 4; j++) {
            const double new_path_curl = curl + j * M_PI_2;
            if (new_path_curl >= -2 * M_PI && new_path_curl <= 2 * M_PI) {
                curls.push_back(new_path_curl);
            }
        }
        all_curls.push_back(curls);
        n_expand *= curls.size();
    }

    std::vector<double> current;
    std::vector<std::vector<double>> curls_cartisian_product;
    cartesianProduct(all_curls, current, 0, curls_cartisian_product);

    return curls_cartisian_product;
}

int index_prescription_kkt(
    const directional::TriMesh &mesh,
    const MeshTopology &mesh_topo,
    const Eigen::VectorXi &cycleIndices,
    directional::CartesianField &field,
    Eigen::VectorXd &rotationAngles,
    double &linfError,
    const bool is_planer) {

    const int nv = mesh.V.rows();
    const int nc = mesh_topo.nc();
    const int nei = mesh_topo.nei();

    Eigen::SparseMatrix<double> A, B;
    Eigen::VectorXd C_all, C_constraint;

    cycles_inner(mesh, mesh_topo, A, C_all);
    cycles_boundary(mesh, mesh_topo, B, C_constraint, is_planer);

    Eigen::SparseMatrix<double> AAt = A.transpose() * A;
    // iterate over non zero items in AAt:
    std::vector<Eigen::Triplet<double>> lhs_trip;
    lhs_trip.reserve(AAt.nonZeros() + B.nonZeros() * 2);
    // iterate over non zero items in AAt:
    for (int k = 0; k < AAt.outerSize(); ++k) {
        for (Eigen::SparseMatrix<double>::InnerIterator it(AAt, k); it; ++it) {
            lhs_trip.emplace_back(it.row(), it.col(), it.value());
        }
    }
    // iterate over non zero items in constraint term B:
    for (int k = 0; k < B.outerSize(); ++k) {
        for (Eigen::SparseMatrix<double>::InnerIterator it(B, k); it; ++it) {
            const int row = it.row();
            const int col = it.col();
            lhs_trip.emplace_back(row + nei, col, it.value());
            lhs_trip.emplace_back(col, row + nei, it.value());
        }
    }
    Eigen::SparseMatrix<double> lhs;
    lhs.resize(nei + nc, nei + nc);
    lhs.setFromTriplets(lhs_trip.begin(), lhs_trip.end());
    Eigen::LeastSquaresConjugateGradient<Eigen::SparseMatrix<double>> solver;
    solver.compute(lhs);

    Eigen::VectorXd rhs = Eigen::VectorXd::Zero(nei + nc);
    auto curv_vert = -C_all + M_PI_2 * cycleIndices.cast<double>();
    rhs.head(nei) = A.transpose() * curv_vert;

    const auto constraints_expand = expand_boundary_constraints(C_constraint);
    double min_norm = std::numeric_limits<double>::max();
    Eigen::VectorXd best_angles;
    for (const auto &curls : constraints_expand) {
        for (int j = 0; j < curls.size(); j++) {
            rhs(nei + j) = -curls[j];
        }
        Eigen::VectorXd res = solver.solve(rhs);
        Eigen::VectorXd angles = res.head(nei);
        Eigen::VectorXd lambda = res.tail(1);
        const double norm = angles.squaredNorm();
        // spdlog::info("norm: {},{} at {}", norm, lambda(0), rhs(nei));
        if (norm < min_norm) {
            min_norm = norm;
            best_angles = angles;
        }
    }

    rotationAngles = Eigen::VectorXd::Zero(field.tb->adjSpaces.rows());
    for (int i = 0; i < field.tb->innerAdjacencies.rows(); i++)
        rotationAngles(field.tb->innerAdjacencies(i)) = best_angles(i);

    directional::rotation_to_raw(*(field.tb), rotationAngles, 4, 0.0, field);

    return 0;
}

int index_prescription_ls(
    const directional::TriMesh &mesh,
    const MeshTopology &mesh_topo,
    const Eigen::VectorXi &cycleIndices,
    directional::CartesianField &field,
    Eigen::VectorXd &rotationAngles,
    double &linfError,
    const bool is_planer) {

    const int nv = mesh.V.rows();
    const int nc = mesh_topo.nc();

    Eigen::SparseMatrix<double> cycles;
    Eigen::VectorXd curv;
    cycles_hybrid(mesh, mesh_topo, cycles, curv, is_planer);
    curv *= -1;
    curv.head(nv) += M_PI_2 * cycleIndices.cast<double>();

    Eigen::SimplicialLDLT<Eigen::SparseMatrix<double>> solver;
    //TODO: Add non-uniform weights
    Eigen::SparseMatrix<double> AAt = cycles * cycles.transpose();
    solver.compute(AAt);
    Eigen::VectorXd curv_constraint = curv.tail(nc);
    const auto constraints_expand = expand_boundary_constraints(curv_constraint);

    double min_norm = std::numeric_limits<double>::max();
    Eigen::VectorXd best_angles;
    for (const auto &curls : constraints_expand) {
        for (int j = 0; j < curls.size(); j++) {
            curv(nv + j) = curls[j];
        }
        Eigen::VectorXd angles = cycles.transpose() * solver.solve(curv);
        const double norm = angles.squaredNorm();
        // spdlog::info("norm: {} at {}", norm, curv(nv));
        if (norm < min_norm) {
            min_norm = norm;
            best_angles = angles;
        }
    }

    rotationAngles = Eigen::VectorXd::Zero(field.tb->adjSpaces.rows());
    for (int i = 0; i < field.tb->innerAdjacencies.rows(); i++)
        rotationAngles(field.tb->innerAdjacencies(i)) = best_angles(i);

    directional::rotation_to_raw(*(field.tb), rotationAngles, 4, 0.0, field);

    return 0;
}

} // namespace zxh::framefield_to_quad