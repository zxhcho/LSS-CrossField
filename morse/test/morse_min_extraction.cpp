#include <CLI/App.hpp>
#include <CLI/Formatter.hpp>
#include <CLI/Config.hpp>
#include <spdlog/spdlog.h>

#include <string>

#include <Eigen/Dense>

#include <morse_extraction/vtk.h>
#include <morse_extraction/morse.h>

#include <file_io/write_vtk.h>

#include <ttkAlgorithm.h>
#include <ttkMorseSmaleComplex.h>
#include <ttkTopologicalSimplificationByPersistence.h>

using namespace std;

int main(int argc, char **argv) {
    CLI::App app{"Extract Singularity from Vertex Curl Field"};
    string curl_file, sing_file, prop_name = "curl";
    double smooth = 0.01, threshold = 0.1;
    // int target_n = 8;
    app.add_option("--curl", curl_file);
    app.add_option("--sing", sing_file);
    app.add_option("--prop", prop_name);
    auto *smooth_opt = app.add_option("--smooth", smooth, "Smoothing Threshold for Persistence Diagram");
    // app.add_option("--target", target_n, "Target Number of Singularities");
    app.add_option("--threshold", threshold, "threshold for filtering");
    CLI11_PARSE(app, argc, argv);
    if (smooth_opt->count() == 0) {
        spdlog::info("persistence 1e-2");
    }

    vtkSmartPointer<vtkUnstructuredGridReader> reader = vtkSmartPointer<vtkUnstructuredGridReader>::New();
    reader->SetFileName(curl_file.c_str());
    reader->Update();

    vtkSmartPointer<ttkTopologicalSimplificationByPersistence> simplification = vtkSmartPointer<ttkTopologicalSimplificationByPersistence>::New();
    simplification->SetPersistenceThreshold(smooth);
    simplification->SetInputConnection(reader->GetOutputPort());
    simplification->SetInputArrayToProcess(0, 0, 0, vtkDataObject::FIELD_ASSOCIATION_POINTS, prop_name.c_str());
    simplification->Update();

    vtkSmartPointer<ttkMorseSmaleComplex> msc = vtkSmartPointer<ttkMorseSmaleComplex>::New();
    msc->SetInputConnection(simplification->GetOutputPort());
    msc->SetInputArrayToProcess(0, 0, 0, vtkDataObject::FIELD_ASSOCIATION_POINTS, prop_name.c_str());
    msc->Update();

    vtkSmartPointer<vtkDataSet> dataset = msc->GetOutput();

    vtkSmartPointer<vtkPointData> point_data = dataset->GetPointData();
    const int n_feat = dataset->GetNumberOfPoints();
    std::vector<double> singularity, props;
    for (int i = 0; i < n_feat; i++) {
        const int cellDimension = point_data->GetArray("CellDimension")->GetVariantValue(i).ToInt();
        const double curl = point_data->GetArray(prop_name.c_str())->GetVariantValue(i).ToDouble();
        const int isOnBoundary = point_data->GetArray("IsOnBoundary")->GetVariantValue(i).ToInt();
        const int manifoldSize = point_data->GetArray("ManifoldSize")->GetVariantValue(i).ToInt();
        if (cellDimension == 0 && isOnBoundary == 0 && fabs(curl) < threshold && manifoldSize > 100) {
            double point[3];
            dataset->GetPoint(i, point);
            singularity.push_back(point[0]);
            singularity.push_back(point[1]);
            singularity.push_back(point[2]);
            props.push_back(curl);
        }
    }

    Eigen::MatrixXd location = Eigen::Map<Eigen::MatrixXd>(singularity.data(), 3, singularity.size() / 3).transpose();
    const int nv = location.rows();
    Eigen::MatrixXi F = Eigen::MatrixXi::Zero(nv, 1);
    for (int i = 0; i < nv; i++) {
        F(i, 0) = i;
    }
    auto curl_vec = Eigen::Map<Eigen::VectorXd>(props.data(), props.size());
    zxh::file_io::write_vtk_with_attribute(sing_file, location, F, curl_vec, prop_name.c_str());
}