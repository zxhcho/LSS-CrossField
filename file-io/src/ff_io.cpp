#include <file_io/ff_io.h>
#include <file_io/read_vtk.h>
#include <file_io/write_vtk.h>

#include <stdexcept>
#include <string>

namespace zxh {
namespace file_io {

void save_ff(const std::string& path,
             const Eigen::MatrixXd& BC,
             const Eigen::MatrixXd& FF1,
             const Eigen::MatrixXd& FF2) {
  if (BC.cols() != 3 || FF1.cols() != 3 || FF2.cols() != 3) {
    throw std::runtime_error("BC, FF1, FF2 must have 3 columns");
  }
  if (BC.rows() != FF1.rows() || BC.rows() != FF2.rows()) {
    throw std::runtime_error("BC, FF1, FF2 must have the same number of rows");
  }

  const int nf = static_cast<int>(BC.rows());
  Eigen::MatrixXd V(5 * nf, 3);
  Eigen::MatrixXi F(4 * nf, 2);
  for (int i = 0; i < nf; ++i) {
    V.row(5 * i) = BC.row(i);
    V.row(5 * i + 1) = BC.row(i) + FF1.row(i);
    V.row(5 * i + 2) = BC.row(i) + FF2.row(i);
    V.row(5 * i + 3) = BC.row(i) - FF1.row(i);
    V.row(5 * i + 4) = BC.row(i) - FF2.row(i);
    F(4 * i, 0) = 5 * i;
    F(4 * i, 1) = 5 * i + 1;
    F(4 * i + 1, 0) = 5 * i;
    F(4 * i + 1, 1) = 5 * i + 2;
    F(4 * i + 2, 0) = 5 * i;
    F(4 * i + 2, 1) = 5 * i + 3;
    F(4 * i + 3, 0) = 5 * i;
    F(4 * i + 3, 1) = 5 * i + 4;
  }
  write_vtk(path, V, F);
}

void load_ff(const std::string& path, Eigen::MatrixXd& FF1, Eigen::MatrixXd& FF2) {
  Eigen::MatrixXd V;
  Eigen::MatrixXi F;
  read_vtk(path, V, F);
  if (V.rows() % 5 != 0) {
    throw std::runtime_error("cross-field VTK vertex count is not a multiple of 5: " +
                             path);
  }
  const int nf = static_cast<int>(V.rows() / 5);
  FF1.resize(nf, 3);
  FF2.resize(nf, 3);
  for (int i = 0; i < nf; ++i) {
    const Eigen::RowVector3d bc = V.row(5 * i);
    FF1.row(i) = V.row(5 * i + 1) - bc;
    FF2.row(i) = V.row(5 * i + 2) - bc;
  }
}

}  // namespace file_io
}  // namespace zxh
