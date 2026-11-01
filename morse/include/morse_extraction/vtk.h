#pragma once

#include <string>

#include <Eigen/Dense>

#include <vtkNew.h>
#include <vtkDataObject.h>
#include <vtkDataSet.h>
#include <vtkFloatArray.h>
#include <vtkCellArray.h>
#include <vtkOStreamWrapper.h>
#include <vtkPointData.h>
#include <vtkCellData.h>
#include <vtkPolyData.h>
#include <vtkPolyDataReader.h>
#include <vtkPolyDataWriter.h>
#include <vtkPolyDataMapper.h>
#include <vtkSmartPointer.h>
#include <vtkUnstructuredGridReader.h>
#include <vtkUnstructuredGrid.h>
#include <vtkProperty.h>
#include <vtkTriangle.h>

namespace zxh::morse_extraction {

vtkSmartPointer<vtkPolyData> construct_vtk_pcd(
    const Eigen::MatrixXd &V);

vtkSmartPointer<vtkPolyData> construct_vtk_mesh(
    const Eigen::MatrixXd &V,
    const Eigen::MatrixXi &F);

int append_vertex_property(
    vtkSmartPointer<vtkPolyData> mesh,
    const Eigen::VectorXd &P,
    const std::string name = "Property");

vtkSmartPointer<vtkPolyData> construct_vtk_mesh(
    const Eigen::MatrixXd &V,
    const Eigen::MatrixXi &F,
    const Eigen::VectorXd &P,
    const std::string name = "Property");

vtkSmartPointer<vtkPolyData> construct_vtk_pcd(
    const Eigen::MatrixXd &V,
    const Eigen::VectorXd &P,
    const std::string name = "Property");

} // namespace zxh::morse_extraction