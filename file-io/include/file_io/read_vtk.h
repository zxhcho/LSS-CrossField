#pragma once

#include <string>

#include <Eigen/Dense>

namespace zxh {
namespace file_io {

void read_vtk(const std::string& path, Eigen::MatrixXd& V, Eigen::MatrixXi& F);

void read_vtk_with_attribute(const std::string& path,
                             Eigen::MatrixXd& V,
                             Eigen::MatrixXi& F,
                             Eigen::VectorXd& P);

}  // namespace file_io
}  // namespace zxh
