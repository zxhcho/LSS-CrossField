add_library(morse_extraction_utils STATIC
  morse.cpp
  vtk.cpp
)
add_library(zjucad::morse_extraction_utils ALIAS morse_extraction_utils)
add_library(lss::morse_extraction ALIAS morse_extraction_utils)

target_include_directories(morse_extraction_utils
  PUBLIC
  ${PROJECT_SOURCE_DIR}/include
)

target_compile_features(morse_extraction_utils PUBLIC cxx_std_17)

# Link only the two filters this code uses. ttk::vtk::ttkAll also pulls
# dimensionReduction (libpython3.12) and planarGraphLayout (libcgraph.so.6).
# Without those libraries the binary exits 127.
if(NOT TARGET VTK::IOLegacy)
  find_package(VTK REQUIRED COMPONENTS IOLegacy)
endif()

target_link_libraries(morse_extraction_utils
  PUBLIC
  Eigen3::Eigen
  ttk::vtk::ttkMorseSmaleComplex
  ttk::vtk::ttkTopologicalSimplificationByPersistence
  VTK::IOLegacy
)
