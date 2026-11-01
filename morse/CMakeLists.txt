cmake_minimum_required(VERSION 3.16)
project(lss_morse LANGUAGES CXX)

set(default_build_type "Release")
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
  set(CMAKE_BUILD_TYPE "${default_build_type}" CACHE STRING "Build type" FORCE)
endif()

set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)
set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)

list(APPEND CMAKE_MODULE_PATH ${CMAKE_CURRENT_LIST_DIR}/cmake)

# TTK is required for Morse. The default is ON: a missing TTK fails find_package REQUIRED.
# -DLSS_WITH_MORSE=OFF skips the targets. That is not the behavior when TTK is missing.
option(LSS_WITH_MORSE "Build Morse–Smale extraction (requires TTK when ON)" ON)

if(NOT LSS_WITH_MORSE)
  message(STATUS "LSS_WITH_MORSE=OFF: skip Morse library and executables")
  return()
endif()

include(find_eigen3)
include(find_spdlog)
include(find_CLI11)
include(find_ttk)

if(NOT TARGET lss::file_io AND NOT TARGET zjucad::file_io)
  add_subdirectory(${CMAKE_CURRENT_LIST_DIR}/../file-io file-io)
endif()

if(TARGET lss::file_io)
  set(LSS_FILE_IO_TARGET lss::file_io)
elseif(TARGET zjucad::file_io)
  set(LSS_FILE_IO_TARGET zjucad::file_io)
else()
  message(FATAL_ERROR
    "file-io did not provide lss::file_io or zjucad::file_io. "
    "file-io/CMakeLists.txt must be present.")
endif()

add_subdirectory(source)

get_directory_property(LSS_MORSE_PARENT_DIR PARENT_DIRECTORY)
if(NOT LSS_MORSE_PARENT_DIR)
  set(LSS_MORSE_TOPLEVEL_PROJECT ON)
else()
  set(LSS_MORSE_TOPLEVEL_PROJECT OFF)
endif()

option(LSS_MORSE_BUILD_TOOLS "Build Morse extraction executables" ${LSS_MORSE_TOPLEVEL_PROJECT})

if(LSS_MORSE_BUILD_TOOLS)
  add_subdirectory(test)
endif()
