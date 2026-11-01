#include <CLI/App.hpp>
#include <CLI/Formatter.hpp>
#include <CLI/Config.hpp>
#include <spdlog/spdlog.h>

#include <igl/readOBJ.h>
#include <igl/boundary_facets.h>
#include <igl/per_face_normals.h>
#include <igl/barycenter.h>

#include <file_io/ff_io.h>

#include <algorithm>
#include <cmath>
#include <string>

using namespace std;

int main(int argc, char **argv) {
    CLI::App app;
    string tri_path, cross_path, align_path;
    app.add_option("--tri", tri_path);
    app.add_option("--cross", cross_path);
    app.add_option("--align", align_path);
    CLI11_PARSE(app, argc, argv);

    Eigen::MatrixXd V, N, BC;
    Eigen::MatrixXi F;
    igl::readOBJ(tri_path, V, F);
    igl::per_face_normals(V, F, N);
    igl::barycenter(V, F, BC);
    const int nf = F.rows();

    Eigen::MatrixXi E;
    Eigen::VectorXi EF, K;
    igl::boundary_facets(F, E, EF, K);
    const int ne = E.rows();

    Eigen::MatrixXd FF1, FF2;
    zxh::file_io::load_ff(cross_path, FF1, FF2);

    Eigen::MatrixXd edges = V(E(Eigen::all, 0), Eigen::all) - V(E(Eigen::all, 1), Eigen::all);
    Eigen::MatrixXd edges_normal = N(EF, Eigen::all);

    vector<double> cost(90, 0.0);
    for (int ia = 0; ia < 90; ia++) {
        const double angle = M_PI / 180 * ia;
        for (int ie = 0; ie < ne; ie++) {
            Eigen::MatrixXd rot = Eigen::AngleAxis<double>(angle, edges_normal.row(ie)).toRotationMatrix();
            Eigen::Vector3d ff1 = FF1.row(EF(ie)),
                            ff2 = FF2.row(EF(ie));
            ff1 = rot * ff1;
            ff2 = rot * ff2;
            const double dot1 = fabs(ff1.dot(edges.row(ie)));
            const double dot2 = fabs(ff2.dot(edges.row(ie)));
            cost[ia] += min(dot1, dot2);
        }
    }

    auto it = std::min_element(cost.begin(), cost.end());
    const int min_angle = std::distance(cost.begin(), it);

    const double angle = M_PI / 180 * min_angle;
    Eigen::MatrixXd FF1_rot = FF1,
                    FF2_rot = FF2;
    for (int fi = 0; fi < nf; fi++) {
        Eigen::MatrixXd rot = Eigen::AngleAxis<double>(angle, N.row(fi)).toRotationMatrix();
        Eigen::Vector3d ff1 = FF1.row(fi),
                        ff2 = FF2.row(fi);
        FF1_rot.row(fi) = rot * ff1;
        FF2_rot.row(fi) = rot * ff2;
    }

    zxh::file_io::save_ff(align_path, BC, FF1_rot, FF2_rot);
}