set(IGL_VERSION 2.4.0)
find_package(LIBIGL ${IGL_VERSION} QUIET)

if(NOT TARGET igl::core)
  message(STATUS "${PROJECT_NAME} fetch libigl ${IGL_VERSION} from GitHub")
  include(FetchContent)
  FetchContent_Declare(
    libigl
    GIT_REPOSITORY https://github.com/libigl/libigl.git
    GIT_TAG v${IGL_VERSION}
    GIT_SHALLOW TRUE
    UPDATE_COMMAND ""
    GIT_SUBMODULES ""
  )
  # Default MUST NOT enable CoMISo (original FramefieldToQuad set this ON).
  set(LIBIGL_COPYLEFT_COMISO OFF CACHE BOOL "Build target igl_copyleft::comiso" FORCE)
  option(LIBIGL_GLFW "Build target igl::glfw" OFF)
  option(LIBIGL_IMGUI "Build target igl::imgui" OFF)
  option(LIBIGL_OPENGL "Build target igl::opengl" OFF)
  option(LIBIGL_PNG "Build target igl::png" OFF)
  option(LIBIGL_PREDICATES "Build target igl::predicates" OFF)
  option(LIBIGL_XML "Build target igl::xml" OFF)
  option(LIBIGL_COPYLEFT_CGAL "Build target igl_copyleft::cgal" OFF)
  option(LIBIGL_COPYLEFT_TETGEN "Build target igl_copyleft::tetgen" OFF)
  option(LIBIGL_RESTRICTED_MATLAB "Build target igl_restricted::matlab" OFF)
  option(LIBIGL_RESTRICTED_MOSEK "Build target igl_restricted::mosek" OFF)
  option(LIBIGL_RESTRICTED_TRIANGLE "Build target igl_restricted::triangle" OFF)
  FetchContent_MakeAvailable(libigl)
else()
  message(STATUS "${PROJECT_NAME} igl ${IGL_VERSION} FOUND")
endif()

if(TARGET igl_copyleft::comiso)
  message(FATAL_ERROR "CoMISo is enabled (igl_copyleft::comiso). Default TC build requires LIBIGL_COPYLEFT_COMISO=OFF.")
endif()
