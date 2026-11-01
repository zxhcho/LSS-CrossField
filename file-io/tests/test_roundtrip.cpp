#include <file_io/ff_io.h>
#include <file_io/read_vtk.h>
#include <file_io/write_vtk.h>

#include <filesystem>
#include <iostream>
#include <string>

namespace fs = std::filesystem;
using zxh::file_io::load_ff;
using zxh::file_io::read_vtk;
using zxh::file_io::read_vtk_with_attribute;
using zxh::file_io::save_ff;
using zxh::file_io::write_vtk;
using zxh::file_io::write_vtk_with_attribute;

constexpr double kTol = 1e-9;

static int g_failures = 0;

static void expect(bool cond, const char* msg) {
  if (!cond) {
    std::cerr << "FAIL: " << msg << '\n';
    ++g_failures;
  }
}

static bool matrices_close(const Eigen::MatrixXd& a, const Eigen::MatrixXd& b, double tol) {
  if (a.rows() != b.rows() || a.cols() != b.cols()) {
    return false;
  }
  return (a - b).cwiseAbs().maxCoeff() <= tol;
}

static bool vectors_close(const Eigen::VectorXd& a, const Eigen::VectorXd& b, double tol) {
  if (a.size() != b.size()) {
    return false;
  }
  return (a - b).cwiseAbs().maxCoeff() <= tol;
}

static void test_triangle_mesh_roundtrip(const fs::path& dir) {
  Eigen::MatrixXd V(4, 3);
  V << 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 1.0, 0.0, 0.0, 1.0, 0.0;
  Eigen::MatrixXi F(2, 3);
  F << 0, 1, 2, 0, 2, 3;

  Eigen::VectorXd cell_attr(2);
  cell_attr << 0.5, 0.5;
  const fs::path cell_path = dir / "tri_cell.vtk";
  write_vtk_with_attribute(cell_path.string(), V, F, cell_attr, "geodesic");
  Eigen::MatrixXd Vr;
  Eigen::MatrixXi Fr;
  Eigen::VectorXd Pr;
  read_vtk_with_attribute(cell_path.string(), Vr, Fr, Pr);
  expect(matrices_close(V, Vr, kTol), "triangle CELL_DATA points");
  expect(Fr.rows() == F.rows() && Fr.cols() == F.cols() && Fr == F,
         "triangle CELL_DATA faces");
  expect(vectors_close(cell_attr, Pr, kTol), "triangle CELL_DATA scalars");

  Eigen::VectorXd point_attr(4);
  point_attr << 0.0, 1.0, 2.0, 3.0;
  const fs::path point_path = dir / "tri_point.vtk";
  write_vtk_with_attribute(point_path.string(), V, F, point_attr, "index");
  read_vtk_with_attribute(point_path.string(), Vr, Fr, Pr);
  expect(matrices_close(V, Vr, kTol), "triangle POINT_DATA points");
  expect(Fr.rows() == F.rows() && Fr.cols() == F.cols() && Fr == F,
         "triangle POINT_DATA faces");
  expect(vectors_close(point_attr, Pr, kTol), "triangle POINT_DATA scalars");

  const fs::path mesh_path = dir / "tri_mesh.vtk";
  write_vtk(mesh_path.string(), V, F);
  read_vtk(mesh_path.string(), Vr, Fr);
  expect(matrices_close(V, Vr, kTol), "triangle mesh-only points");
  expect(Fr.rows() == F.rows() && Fr.cols() == F.cols() && Fr == F,
         "triangle mesh-only faces");
}

static void test_vertex_and_edge_cells(const fs::path& dir) {
  Eigen::MatrixXd V(2, 3);
  V << 1.0, 0.0, 0.0, -1.0, 0.0, 0.0;
  Eigen::MatrixXi F(2, 1);
  F << 0, 1;
  Eigen::VectorXd P(2);
  P << 2.0, -1.0;
  const fs::path sing_path = dir / "sing.vtk";
  write_vtk_with_attribute(sing_path.string(), V, F, P, "index");
  Eigen::MatrixXd Vr;
  Eigen::MatrixXi Fr;
  Eigen::VectorXd Pr;
  read_vtk_with_attribute(sing_path.string(), Vr, Fr, Pr);
  expect(matrices_close(V, Vr, kTol), "vertex-cell points");
  expect(Fr.rows() == F.rows() && Fr.cols() == F.cols() && Fr == F, "vertex-cell faces");
  expect(vectors_close(P, Pr, kTol), "vertex-cell scalars");

  Eigen::MatrixXi E(1, 2);
  E << 0, 1;
  const fs::path edge_path = dir / "edge.vtk";
  write_vtk(edge_path.string(), V, E);
  read_vtk(edge_path.string(), Vr, Fr);
  expect(matrices_close(V, Vr, kTol), "edge-cell points");
  expect(Fr.rows() == E.rows() && Fr.cols() == E.cols() && Fr == E, "edge-cell faces");
}

static void test_cross_field_roundtrip(const fs::path& dir) {
  Eigen::MatrixXd verts(4, 3);
  verts << 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 1.0, 1.0, 0.0, 0.0, 1.0, 0.0;
  Eigen::MatrixXi faces(2, 3);
  faces << 0, 1, 2, 0, 2, 3;
  Eigen::MatrixXd BC(2, 3);
  for (int i = 0; i < 2; ++i) {
    BC.row(i) = (verts.row(faces(i, 0)) + verts.row(faces(i, 1)) + verts.row(faces(i, 2))) /
                3.0;
  }
  const double arm = 0.1;
  Eigen::MatrixXd FF1(2, 3);
  Eigen::MatrixXd FF2(2, 3);
  FF1.row(0) << arm, 0.0, 0.0;
  FF1.row(1) << arm, 0.0, 0.0;
  FF2.row(0) << 0.0, arm, 0.0;
  FF2.row(1) << 0.0, arm, 0.0;

  const fs::path ff_path = dir / "ff.vtk";
  save_ff(ff_path.string(), BC, FF1, FF2);

  Eigen::MatrixXd V;
  Eigen::MatrixXi F;
  read_vtk(ff_path.string(), V, F);
  expect(V.rows() == 10 && V.cols() == 3, "cross-field 5 points per face");
  expect(F.rows() == 8 && F.cols() == 2, "cross-field 4 line cells per face");
  expect(matrices_close(V.row(0), BC.row(0), kTol), "face0 barycenter");
  expect(matrices_close(V.row(1), BC.row(0) + FF1.row(0), kTol), "face0 +u");
  expect(matrices_close(V.row(2), BC.row(0) + FF2.row(0), kTol), "face0 +v");
  expect(matrices_close(V.row(3), BC.row(0) - FF1.row(0), kTol), "face0 -u");
  expect(matrices_close(V.row(4), BC.row(0) - FF2.row(0), kTol), "face0 -v");
  expect(F(0, 0) == 0 && F(0, 1) == 1, "line [5i, 5i+1]");
  expect(F(1, 0) == 0 && F(1, 1) == 2, "line [5i, 5i+2]");
  expect(F(2, 0) == 0 && F(2, 1) == 3, "line [5i, 5i+3]");
  expect(F(3, 0) == 0 && F(3, 1) == 4, "line [5i, 5i+4]");

  Eigen::MatrixXd U;
  Eigen::MatrixXd W;
  load_ff(ff_path.string(), U, W);
  expect(matrices_close(FF1, U, kTol), "load_ff FF1 within 1e-9");
  expect(matrices_close(FF2, W, kTol), "load_ff FF2 within 1e-9");

  const fs::path ff2_path = dir / "ff_rt.vtk";
  Eigen::MatrixXd BC2(2, 3);
  for (int i = 0; i < 2; ++i) {
    BC2.row(i) = V.row(5 * i);
  }
  save_ff(ff2_path.string(), BC2, U, W);
  Eigen::MatrixXd U2;
  Eigen::MatrixXd W2;
  load_ff(ff2_path.string(), U2, W2);
  expect(matrices_close(FF1, U2, kTol), "second save/load FF1 within 1e-9");
  expect(matrices_close(FF2, W2, kTol), "second save/load FF2 within 1e-9");
}

int main(int argc, char** argv) {
  fs::path out_dir;
  if (argc >= 2) {
    out_dir = argv[1];
  } else {
    out_dir = fs::temp_directory_path() / "lss_file_io_roundtrip";
  }
  fs::create_directories(out_dir);

  try {
    test_triangle_mesh_roundtrip(out_dir);
    test_vertex_and_edge_cells(out_dir);
    test_cross_field_roundtrip(out_dir);
  } catch (const std::exception& ex) {
    std::cerr << "FAIL: exception: " << ex.what() << '\n';
    return 1;
  }

  if (g_failures != 0) {
    std::cerr << g_failures << " check(s) failed\n";
    return 1;
  }
  std::cout << "lss_file_io_roundtrip: ok (tolerance " << kTol << ")\n";
  return 0;
}
