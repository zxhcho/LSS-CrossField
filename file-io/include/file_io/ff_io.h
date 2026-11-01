#pragma once

#include <string>

#include <Eigen/Dense>

namespace zxh {
namespace file_io {

void save_ff(const std::string& path,
             const Eigen::MatrixXd& BC,
             const Eigen::MatrixXd& FF1,
             const Eigen::MatrixXd& FF2);

void load_ff(const std::string& path, Eigen::MatrixXd& FF1, Eigen::MatrixXd& FF2);

}  // namespace file_io
}  // namespace zxh
