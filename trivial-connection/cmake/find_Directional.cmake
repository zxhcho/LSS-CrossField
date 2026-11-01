set(DIRECTIONAL_VERSION 2.0.0)
find_package(Directional ${DIRECTIONAL_VERSION} QUIET)

if(NOT TARGET Directional::Directional)
  message(STATUS "${PROJECT_NAME} Fetch Directional ${DIRECTIONAL_VERSION} from GitHub")
  include(FetchContent)
  # SOURCE_SUBDIR skips Directional's own CMake (examples / optional CoMISo).
  FetchContent_Declare(
    Directional
    GIT_REPOSITORY https://github.com/avaxman/Directional.git
    GIT_TAG v${DIRECTIONAL_VERSION}
    GIT_SHALLOW TRUE
    UPDATE_COMMAND ""
    SOURCE_SUBDIR cmake-skip-add-subdirectory
  )
  FetchContent_MakeAvailable(Directional)

  add_library(Directional INTERFACE)
  add_library(Directional::Directional ALIAS Directional)
  target_include_directories(Directional INTERFACE
    ${directional_SOURCE_DIR}/include
    ${directional_SOURCE_DIR}/external/SaddlePoint/include
  )
else()
  message(STATUS "${PROJECT_NAME} Directional ${DIRECTIONAL_VERSION} FOUND")
endif()
