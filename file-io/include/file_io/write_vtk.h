#pragma once

#include <string>

#include <Eigen/Dense>

namespace zxh {
namespace file_io {

void write_vtk(const std::string& path,
               const Eigen::MatrixXd& V,
               const Eigen::MatrixXi& F);

void write_vtk_with_attribute(const std::string& path,
                              const Eigen::MatrixXd& V,
                              const Eigen::MatrixXi& F,
                              const Eigen::VectorXd& P,
                              const char* name = "Property");

}  // namespace file_io
}  // namespace zxh
