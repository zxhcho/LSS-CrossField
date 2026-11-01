cmake_minimum_required(VERSION 3.16)
project(lss_file_io LANGUAGES CXX)

if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
  set(_lss_file_io_toplevel ON)
else()
  set(_lss_file_io_toplevel OFF)
endif()

option(LSS_FILE_IO_BUILD_TESTS "Build file-io round-trip tests" ${_lss_file_io_toplevel})

if(NOT TARGET Eigen3::Eigen)
  find_package(Eigen3 QUIET NO_MODULE)
endif()

if(NOT TARGET Eigen3::Eigen)
  include(FetchContent)
  set(EIGEN_BUILD_DOC OFF CACHE BOOL "" FORCE)
  set(EIGEN_BUILD_TESTING OFF CACHE BOOL "" FORCE)
  FetchContent_Declare(
    eigen
    GIT_REPOSITORY https://gitlab.com/libeigen/eigen.git
    GIT_TAG 3.4.0
    GIT_SHALLOW TRUE
  )
  FetchContent_MakeAvailable(eigen)
  if(NOT TARGET Eigen3::Eigen)
    add_library(Eigen3::Eigen INTERFACE IMPORTED)
    set_target_properties(Eigen3::Eigen PROPERTIES
      INTERFACE_INCLUDE_DIRECTORIES "${eigen_SOURCE_DIR}")
  endif()
endif()

add_library(lss_file_io STATIC
  src/vtk_io.cpp
  src/ff_io.cpp
)
add_library(lss::file_io ALIAS lss_file_io)
add_library(zjucad::file_io ALIAS lss_file_io)

target_compile_features(lss_file_io PUBLIC cxx_std_17)
set_target_properties(lss_file_io PROPERTIES POSITION_INDEPENDENT_CODE ON)

target_include_directories(lss_file_io PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>
)

target_link_libraries(lss_file_io PUBLIC Eigen3::Eigen)

if(LSS_FILE_IO_BUILD_TESTS)
  add_executable(lss_file_io_roundtrip tests/test_roundtrip.cpp)
  target_link_libraries(lss_file_io_roundtrip PRIVATE lss::file_io)
  target_compile_features(lss_file_io_roundtrip PRIVATE cxx_std_17)
endif()
