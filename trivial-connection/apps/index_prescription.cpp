#include <CLI/App.hpp>
#include <CLI/Formatter.hpp>
#include <CLI/Config.hpp>

#include <spdlog/spdlog.h>
#include <spdlog/fmt/ostr.h>

#include <file_io/ff_io.h>
#include <file_io/read_vtk.h>
#include <file_io/write_vtk.h>

#include <igl/octree.h>
#include <igl/knn.h>
#include <igl/barycenter.h>
#include <igl/avg_edge_length.h>
#include <igl/gaussian_curvature.h>
#include <igl/boundary_loop.h>
#include <igl/signed_distance.h>

#include <directional/readOBJ.h>
#include <directional/TriMesh.h>
#include <directional/IntrinsicFaceTangentBundle.h>
#include <directional/CartesianField.h>
#include <directional/index_prescription.h>

#include <framefield_to_quad/index.h>
#include <framefield_to_quad/poincare_hopf.h>
#include <framefield_to_quad/topology.h>

#include <string>

using namespace std;

int main(int argc, char **argv) {
    CLI::App app;
    string tri_path, singularity_path, cross_path, size_path, method;
    int is_planar;
    app.add_option("--mesh", tri_path);
    app.add_option("--sing", singularity_path);
    app.add_option("--cross", cross_path);
    app.add_option("--planar", is_planar)->default_val(1);
    app.add_option("--method", method, "ls or kkt")->default_val("ls");
    CLI11_PARSE(app, argc, argv);

    directional::TriMesh mesh;
    directional::IntrinsicFaceTangentBundle ftb;
    directional::CartesianField field;

    directional::readOBJ(tri_path, mesh);
    ftb.init(mesh);
    field.init(ftb, directional::fieldTypeEnum::RAW_FIELD, 4);

    //* project singularities to the mesh
    const int nv = mesh.V.rows();
    Eigen::VectorXi cycleIndices = Eigen::VectorXi::Constant(nv, 0);
    {
        Eigen::MatrixXd VS;
        Eigen::MatrixXi FS;
        Eigen::VectorXd Curl;
        Eigen::VectorXi Index;
        zxh::file_io::read_vtk_with_attribute(singularity_path, VS, FS, Curl);

        const int n_sing = VS.rows();
        Index.resize(n_sing);
        for (int i = 0; i < n_sing; i++) {
            Index[i] = Curl[i];
        }

        //* knn search to project singularities to the mesh
        std::vector<std::vector<int>> O_PI;
        Eigen::MatrixXi O_CH;
        Eigen::MatrixXd O_CN;
        Eigen::VectorXd O_W;
        igl::octree(mesh.V, O_PI, O_CH, O_CN, O_W);
        Eigen::MatrixXi I;
        igl::knn(VS, mesh.V, 1, O_PI, O_CH, O_CN, O_W, I);

        for (int i = 0; i < I.size(); i++) {
            cycleIndices(I(i)) = Index(i);
        }
    }

    const auto ph = zxh::framefield_to_quad::check_poincare_hopf(mesh.V, mesh.F, cycleIndices);
    if (!ph.ok) {
        return 1;
    }

    const auto mesh_topo = zxh::framefield_to_quad::MeshTopology(mesh.V, mesh.F);
    double linfError;
    Eigen::VectorXd rotationAngles;
    if (method == "ls") {
        zxh::framefield_to_quad::index_prescription_ls(
            mesh, mesh_topo, cycleIndices, field, rotationAngles, linfError, is_planar);
    } else if (method == "kkt") {
        zxh::framefield_to_quad::index_prescription_kkt(
            mesh, mesh_topo, cycleIndices, field, rotationAngles, linfError, is_planar);
    } else {
        spdlog::error("Unknown method: {}", method);
        return -1;
    }

    //* save the result cross field
    {
        Eigen::MatrixXd BC;
        igl::barycenter(mesh.V, mesh.F, BC);
        const double avgEdgeLength = igl::avg_edge_length(mesh.V, mesh.F);

        const double scale = avgEdgeLength * 0.3;
        Eigen::MatrixXd FF = field.extField;
        Eigen::MatrixXd FF1 = FF.block(0, 0, FF.rows(), 3).rowwise().normalized() * scale;
        Eigen::MatrixXd FF2 = FF.block(0, 3, FF.rows(), 3).rowwise().normalized() * scale;
        zxh::file_io::save_ff(cross_path, BC, FF1, FF2);
    }

    return 0;
}