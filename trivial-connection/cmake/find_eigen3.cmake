set(EIGEN3_VERSION 3.4.0)
find_package(Eigen3 ${EIGEN3_VERSION} QUIET)

if(NOT TARGET Eigen3::Eigen)
  message(STATUS "${PROJECT_NAME} Fetch Eigen3 ${EIGEN3_VERSION} from GitLab")
  include(FetchContent)
  FetchContent_Declare(
    eigen3
    GIT_REPOSITORY https://gitlab.com/libeigen/eigen.git
    GIT_TAG ${EIGEN3_VERSION}
    GIT_SHALLOW TRUE
    UPDATE_COMMAND ""
  )
  option(EIGEN_BUILD_DOC "Build doc target for Eigen3 project" OFF)
  option(EIGEN_BUILD_TESTING "Enable creation of Eigen tests." OFF)
  FetchContent_MakeAvailable(eigen3)
else()
  message(STATUS "${PROJECT_NAME} Eigen3 ${EIGEN3_VERSION} FOUND")
endif()
