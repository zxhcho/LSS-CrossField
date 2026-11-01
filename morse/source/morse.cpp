#include <morse_extraction/morse.h>

#include <ttkAlgorithm.h>
#include <ttkMorseSmaleComplex.h>
#include <ttkTopologicalSimplificationByPersistence.h>

namespace zxh::morse_extraction {

vtkSmartPointer<vtkDataSet> extract_morse(
    vtkSmartPointer<vtkPolyData> mesh,
    const std::string name,
    const double threshold_smooth) {

    vtkSmartPointer<ttkTopologicalSimplificationByPersistence> simplification = vtkSmartPointer<ttkTopologicalSimplificationByPersistence>::New();
    simplification->SetPersistenceThreshold(threshold_smooth);
    simplification->SetInputData(mesh);
    simplification->SetInputArrayToProcess(0, 0, 0, vtkDataObject::FIELD_ASSOCIATION_POINTS, name.c_str());
    simplification->Update();

    vtkSmartPointer<ttkMorseSmaleComplex> msc = vtkSmartPointer<ttkMorseSmaleComplex>::New();
    msc->SetInputData(simplification->GetOutput());
    msc->SetInputArrayToProcess(0, 0, 0, vtkDataObject::FIELD_ASSOCIATION_POINTS, name.c_str());
    msc->Update();

    vtkSmartPointer<vtkDataSet> dataset = msc->GetOutput();
    return dataset;
}

vtkSmartPointer<vtkDataSet> extract_morse(
    const std::string fname,
    const std::string name,
    const double threshold_smooth) {

    vtkSmartPointer<vtkUnstructuredGridReader> reader = vtkSmartPointer<vtkUnstructuredGridReader>::New();
    reader->SetFileName(fname.c_str());
    reader->Update();

    vtkSmartPointer<ttkTopologicalSimplificationByPersistence> simplification = vtkSmartPointer<ttkTopologicalSimplificationByPersistence>::New();
    simplification->SetPersistenceThreshold(threshold_smooth);
    simplification->SetInputConnection(reader->GetOutputPort());
    simplification->SetInputArrayToProcess(0, 0, 0, vtkDataObject::FIELD_ASSOCIATION_POINTS, name.c_str());
    simplification->Update();

    vtkSmartPointer<ttkMorseSmaleComplex> msc = vtkSmartPointer<ttkMorseSmaleComplex>::New();
    msc->SetInputConnection(simplification->GetOutputPort());
    msc->SetInputArrayToProcess(0, 0, 0, vtkDataObject::FIELD_ASSOCIATION_POINTS, name.c_str());
    msc->Update();

    vtkSmartPointer<vtkDataSet> dataset = msc->GetOutput();

    return dataset;
}

} // namespace zxh::morse_extraction