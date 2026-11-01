#pragma once

#include <Eigen/Dense>

#include <string>

namespace zxh::framefield_to_quad {

//* Closed-surface Poincaré–Hopf for 4-RoSy: index_sum MUST equal 4 * chi.
//* Meshes with boundary loops (n_loops > 0) are not gated.
struct PoincareHopfResult {
    bool ok = true;
    int chi = 0;
    int n_loops = 0;
    int index_sum = 0;
    int four_chi = 0;
    std::string message;
};

PoincareHopfResult check_poincare_hopf(
    const Eigen::MatrixXd &V,
    const Eigen::MatrixXi &F,
    const Eigen::VectorXi &cycleIndices);

} // namespace zxh::framefield_to_quad
