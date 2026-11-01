#pragma once

#include <morse_extraction/vtk.h>

#include <string>

namespace zxh::morse_extraction {

vtkSmartPointer<vtkDataSet> extract_morse(
    vtkSmartPointer<vtkPolyData> mesh,
    const std::string name = "Property",
    const double threshold_smooth = 0.01);

vtkSmartPointer<vtkDataSet> extract_morse(
    const std::string fname,
    const std::string name = "Property",
    const double threshold_smooth = 0.01);

} // namespace zxh::morse_extraction