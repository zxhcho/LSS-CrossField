set(EIGEN3_VERSION 3.4.0)
find_package(Eigen3 ${EIGEN3_VERSION} QUIET NO_MODULE)

if(NOT TARGET Eigen3::Eigen)
  message(STATUS "${PROJECT_NAME} Fetch Eigen3 ${EIGEN3_VERSION} from source")
  include(FetchContent)
  FetchContent_Declare(
    eigen3
    GIT_REPOSITORY https://gitlab.com/libeigen/eigen.git
    GIT_TAG ${EIGEN3_VERSION}
    GIT_SHALLOW TRUE
  )
  option(EIGEN_BUILD_DOC "Build doc target for Eigen3 project" OFF)
  FetchContent_MakeAvailable(eigen3)
  if(NOT TARGET Eigen3::Eigen)
    add_library(Eigen3::Eigen INTERFACE IMPORTED)
    set_target_properties(Eigen3::Eigen PROPERTIES
      INTERFACE_INCLUDE_DIRECTORIES "${eigen3_SOURCE_DIR}")
  endif()
else()
  message(STATUS "${PROJECT_NAME} Eigen3 ${EIGEN3_VERSION} FOUND")
endif()
