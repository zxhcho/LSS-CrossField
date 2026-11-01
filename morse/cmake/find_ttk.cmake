# TTK's ttkAlgorithmModule.h includes vtkABINamespace.h (VTK 9.1+).
# If conda VTK 9.0 is found first, find_package(VTK) selects an install without that header.
# When VTK_DIR is unset, prefer a system VTK that provides vtkABINamespace.h.
if(NOT VTK_DIR)
  find_file(_LSS_VTK_ABI_HEADER
    NAMES vtkABINamespace.h
    PATHS
      /usr/include/vtk
      /usr/include/vtk-9.5
      /usr/include/vtk-9.4
      /usr/include/vtk-9.3
      /usr/local/include/vtk
    NO_DEFAULT_PATH)
  find_file(_LSS_VTK_CONFIG
    NAMES vtk-config.cmake
    PATHS
      /usr/lib/cmake/vtk
      /usr/lib64/cmake/vtk
      /usr/local/lib/cmake/vtk
    NO_DEFAULT_PATH)
  if(_LSS_VTK_CONFIG)
    get_filename_component(_LSS_VTK_DIR "${_LSS_VTK_CONFIG}" DIRECTORY)
    set(VTK_DIR "${_LSS_VTK_DIR}" CACHE PATH "VTK CMake package dir compatible with TTK")
    message(STATUS "${PROJECT_NAME} VTK_DIR=${VTK_DIR} (provides vtkABINamespace.h)")
    # System VTK needs Python3 development headers. A conda prefix can hide them from FindPython3.
    if(NOT Python3_ROOT_DIR AND EXISTS "/usr/include")
      set(Python3_ROOT_DIR "/usr" CACHE PATH "Python3 root for system VTK")
    endif()
  endif()
  unset(_LSS_VTK_ABI_HEADER)
  unset(_LSS_VTK_CONFIG)
  unset(_LSS_VTK_DIR)
endif()

find_package(TTKBase REQUIRED)
find_package(TTKVTK REQUIRED)
