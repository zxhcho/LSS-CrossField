#include <framefield_to_quad/poincare_hopf.h>
#include <framefield_to_quad/topology.h>

#include <spdlog/spdlog.h>

namespace zxh::framefield_to_quad {

PoincareHopfResult check_poincare_hopf(
    const Eigen::MatrixXd &V,
    const Eigen::MatrixXi &F,
    const Eigen::VectorXi &cycleIndices) {
    PoincareHopfResult result;
    const MeshTopology mesh_topo(V, F);
    result.chi = static_cast<int>(V.rows()) - mesh_topo.EV.rows() + static_cast<int>(F.rows());
    result.n_loops = mesh_topo.nb();
    result.index_sum = cycleIndices.sum();
    result.four_chi = 4 * result.chi;

    if (result.n_loops > 0) {
        // Frozen ruling: boundary meshes have no PH gate.
        result.ok = true;
        result.message =
            "skip closed-surface Poincaré–Hopf: n_loops=" + std::to_string(result.n_loops) +
            " chi=" + std::to_string(result.chi) +
            " index_sum=" + std::to_string(result.index_sum);
        spdlog::info("{}", result.message);
        return result;
    }

    if (result.index_sum != result.four_chi) {
        result.ok = false;
        result.message =
            "Poincaré–Hopf check failed (closed surface): sum(k)=" + std::to_string(result.index_sum) +
            " but 4*chi=" + std::to_string(result.four_chi) +
            " (chi=" + std::to_string(result.chi) + ", n_loops=0)";
        spdlog::error("{}", result.message);
        return result;
    }

    result.ok = true;
    result.message =
        "Poincaré–Hopf ok: sum(k)=" + std::to_string(result.index_sum) +
        " == 4*chi=" + std::to_string(result.four_chi);
    spdlog::info("{}", result.message);
    return result;
}

} // namespace zxh::framefield_to_quad
