function(add_morse_target target_name)
  add_executable(${target_name} ${target_name}.cpp)
  target_link_libraries(${target_name}
    PUBLIC
    CLI11::CLI11
    spdlog::spdlog
    Eigen3::Eigen
    zjucad::morse_extraction_utils
    ${LSS_FILE_IO_TARGET}
  )
  target_compile_features(${target_name} PUBLIC cxx_std_17)
endfunction()

add_morse_target("morse_min_extraction")
add_morse_target("morse_min_extraction_with_index")
