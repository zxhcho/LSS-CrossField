cmake_minimum_required(VERSION 3.16)
project(lss_trivial_connection LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
  set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)
set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)

list(APPEND CMAKE_MODULE_PATH ${CMAKE_CURRENT_LIST_DIR}/cmake)

include(find_spdlog)
include(find_eigen3)
include(find_libigl)
include(find_Directional)

if(NOT TARGET lss::file_io AND NOT TARGET zjucad::file_io)
  if(NOT EXISTS "${CMAKE_CURRENT_LIST_DIR}/../file-io/CMakeLists.txt")
    message(FATAL_ERROR
      "file-io/ is not a CMake project yet. Apply OpenSpec change lss-file-io first, then reconfigure trivial-connection.")
  endif()
  set(LSS_FILE_IO_BUILD_TESTS OFF CACHE BOOL "Build file-io round-trip tests" FORCE)
  add_subdirectory(${CMAKE_CURRENT_LIST_DIR}/../file-io file-io)
endif()

if(TARGET lss::file_io)
  set(LSS_FILE_IO_TARGET lss::file_io)
elseif(TARGET zjucad::file_io)
  set(LSS_FILE_IO_TARGET zjucad::file_io)
else()
  message(FATAL_ERROR "file-io CMake target lss::file_io / zjucad::file_io not found.")
endif()

add_library(lss_tc STATIC
  src/topology.cpp
  src/cycles.cpp
  src/index.cpp
  src/singularity.cpp
  src/poincare_hopf.cpp
)
add_library(lss::tc ALIAS lss_tc)
target_include_directories(lss_tc PUBLIC ${CMAKE_CURRENT_LIST_DIR}/include)
target_link_libraries(lss_tc
  PUBLIC
    Eigen3::Eigen
    igl::core
    Directional::Directional
    spdlog::spdlog
    ${LSS_FILE_IO_TARGET}
)

include(find_CLI11)

function(add_lss_tc_app target_name)
  add_executable(${target_name} apps/${target_name}.cpp)
  target_link_libraries(${target_name}
    PUBLIC
      CLI11::CLI11
      Eigen3::Eigen
      spdlog::spdlog
      igl::core
      ${LSS_FILE_IO_TARGET}
      lss::tc
  )
endfunction()

add_lss_tc_app(index_prescription)
add_lss_tc_app(cross_align_to_boundary)
add_lss_tc_app(singularity_to_cross_with_multi_boundary)

enable_testing()
add_test(
  NAME ph_gate_closed_illegal
  COMMAND bash ${CMAKE_CURRENT_LIST_DIR}/tests/test_ph_gate.sh
    $<TARGET_FILE:index_prescription>
    ${CMAKE_CURRENT_LIST_DIR}/fixtures
)
