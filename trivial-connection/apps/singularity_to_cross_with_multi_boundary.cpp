#include <CLI/App.hpp>
#include <CLI/Formatter.hpp>
#include <CLI/Config.hpp>

#include <spdlog/spdlog.h>
#include <spdlog/fmt/ostr.h>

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

#include <file_io/ff_io.h>
#include <framefield_to_quad/poincare_hopf.h>
#include <framefield_to_quad/singularity.h>

#include <cmath>
#include <string>

using namespace std;

int main(int argc, char **argv) {
    CLI::App app;
    string tri_path, singularity_path, cross_path, size_path, angle_path;
    app.add_option("--mesh", tri_path);
    app.add_option("--sing", singularity_path);
    app.add_option("--cross", cross_path);
    app.add_option("--angle", angle_path);
    CLI11_PARSE(app, argc, argv);

    directional::TriMesh mesh;
    directional::IntrinsicFaceTangentBundle ftb;
    directional::CartesianField field;

    directional::readOBJ(tri_path, mesh);
    ftb.init(mesh);
    field.init(ftb, directional::fieldTypeEnum::RAW_FIELD, 4);

    const int nv = mesh.V.rows();

    Eigen::MatrixXd BC;
    Eigen::VectorXd K;
    Eigen::VectorXi L;
    igl::barycenter(mesh.V, mesh.F, BC);
    igl::gaussian_curvature(mesh.V, mesh.F, K);
    igl::boundary_loop(mesh.F, L);
    const double avgEdgeLength = igl::avg_edge_length(mesh.V, mesh.F);

    Eigen::MatrixXd VS;
    Eigen::MatrixXi FS;
    Eigen::VectorXd Curl;
    Eigen::VectorXi Index;
    zxh::file_io::read_vtk_with_attribute(singularity_path, VS, FS, Curl);

    const int n_sing = VS.rows();
    Eigen::VectorXi cycleIndices = Eigen::VectorXi::Constant(nv, 0);
    if (n_sing != 0) {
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

        // //* project singularities onto the mesh
        // Eigen::MatrixXd S, C, N;
        // Eigen::MatrixXi face_idx;
        // igl::signed_distance(VS, mesh.V, mesh.F, igl::SIGNED_DISTANCE_TYPE_DEFAULT,
        //                      S, face_idx, C, N);

        for (int i = 0; i < I.size(); i++) {
            // if (S(i) < avgEdgeLength)
            cycleIndices(I(i)) = Index(i);
        }
    }

    const auto ph = zxh::framefield_to_quad::check_poincare_hopf(mesh.V, mesh.F, cycleIndices);
    if (!ph.ok) {
        return 1;
    }

    double linfError;
    Eigen::VectorXd rotationAngles;
    zxh::framefield_to_quad::index_prescription_with_multi_boundary_constraint(
        mesh, cycleIndices, 4, 0.0, field, rotationAngles, linfError);

    const double eps = 1e-4;
    if (linfError > eps) {
        spdlog::info("linfError: {} in {}", linfError, tri_path);
        return 1;
    } else {
        // save the cross field
        const double scale = avgEdgeLength * 0.3;
        Eigen::MatrixXd FF = field.extField;
        Eigen::MatrixXd FF1 = FF.block(0, 0, FF.rows(), 3).rowwise().normalized() * scale;
        Eigen::MatrixXd FF2 = FF.block(0, 3, FF.rows(), 3).rowwise().normalized() * scale;
        zxh::file_io::save_ff(cross_path, BC, FF1, FF2);

        // // save the rotation angle field on edges
        // zxh::file_io::write_vtk_with_attribute(angle_path, mesh.V, mesh.EV, rotationAngles / M_PI * 180, "angle");
    }

    return 0;
}