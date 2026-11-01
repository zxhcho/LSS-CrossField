#include <morse_extraction/vtk.h>

namespace zxh::morse_extraction {

vtkSmartPointer<vtkPolyData> construct_vtk_pcd(
    const Eigen::MatrixXd &V) {

    const int nv = V.rows();
    vtkSmartPointer<vtkPoints> points = vtkSmartPointer<vtkPoints>::New();
    for (int i = 0; i < nv; i++) {
        points->InsertNextPoint(V(i, 0), V(i, 1), V(i, 2));
    }

    vtkSmartPointer<vtkPolyData> mesh = vtkSmartPointer<vtkPolyData>::New();
    mesh->SetPoints(points);

    return mesh;
}

vtkSmartPointer<vtkPolyData> construct_vtk_mesh(
    const Eigen::MatrixXd &V,
    const Eigen::MatrixXi &F) {

    auto mesh = construct_vtk_pcd(V);

    const int nf = F.rows();
    vtkSmartPointer<vtkCellArray> cells = vtkSmartPointer<vtkCellArray>::New();
    for (int i = 0; i < nf; i++) {
        vtkSmartPointer<vtkTriangle> triangle = vtkSmartPointer<vtkTriangle>::New();
        triangle->GetPointIds()->SetId(0, F(i, 0));
        triangle->GetPointIds()->SetId(1, F(i, 1));
        triangle->GetPointIds()->SetId(2, F(i, 2));
        cells->InsertNextCell(triangle);
    }
    mesh->SetPolys(cells);

    return mesh;
}

int append_vertex_property(
    vtkSmartPointer<vtkPolyData> mesh,
    const Eigen::VectorXd &P,
    const std::string name) {

    vtkSmartPointer<vtkFloatArray> Property = vtkSmartPointer<vtkFloatArray>::New();
    Property->SetNumberOfComponents(1);
    for (int i = 0; i < P.size(); i++) {
        Property->InsertNextValue(P(i));
    }
    mesh->GetPointData()->SetScalars(Property);
    mesh->GetPointData()->GetScalars()->SetName(name.c_str());

    return 0;
}

vtkSmartPointer<vtkPolyData> construct_vtk_mesh(
    const Eigen::MatrixXd &V,
    const Eigen::MatrixXi &F,
    const Eigen::VectorXd &P,
    const std::string name) {

    auto mesh = construct_vtk_mesh(V, F);

    append_vertex_property(mesh, P, name);

    return mesh;
}

vtkSmartPointer<vtkPolyData> construct_vtk_pcd(
    const Eigen::MatrixXd &V,
    const Eigen::VectorXd &P,
    const std::string name) {
    auto mesh = construct_vtk_pcd(V);
    append_vertex_property(mesh, P, name);

    return mesh;
}

} // namespace zxh::morse_extraction