cmake_minimum_required(VERSION 3.25)
project({{TARGET}} LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD {{CXX_STANDARD}})
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# Build options (warnings, sanitizers, LTO, profiling): set by the presets in
# CMakePresets.json. Included before the libraries so the global ones reach them.
include(cmake/options.cmake)

# Libraries: one file per library in cmake/deps/, laid down by a cpp-<lib>
# module (or written by hand to the same contract, see cmake/deps/README.md).
# Each defines dep::<lib>; nothing is linked until it is named below.
file(GLOB app_deps CONFIGURE_DEPENDS "${CMAKE_CURRENT_SOURCE_DIR}/cmake/deps/*.cmake")
list(SORT app_deps)
foreach(dep_file IN LISTS app_deps)
  include("${dep_file}")
endforeach()

# Every source file is listed: a file not here is a file the compiler never saw.
add_executable({{TARGET}}
  {{CODE_DIR}}/main.cpp
)
app_target_options({{TARGET}})
# target_link_libraries({{TARGET}} PRIVATE dep::sfml dep::imgui)

enable_testing()
add_test(NAME smoke COMMAND {{TARGET}})
