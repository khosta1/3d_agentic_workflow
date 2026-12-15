# raylib: window, input, 2D and simple 3D drawing, audio, behind one C API.
# Laid down by the cpp-raylib module; contract: cmake/deps/README.md. Pinned by
# release tarball + SHA-256: a tag can move, a hash cannot.
include(FetchContent)

# Its own GLFW, built in; X11 on Linux (Wayland sessions run it through
# XWayland). GLFW_BUILD_WAYLAND=ON adds native Wayland.
set(BUILD_EXAMPLES OFF CACHE BOOL "raylib: examples")

set(app_raylib_declare_opts SYSTEM)
if(CMAKE_VERSION VERSION_GREATER_EQUAL 3.28)
  list(APPEND app_raylib_declare_opts EXCLUDE_FROM_ALL)
endif()

FetchContent_Declare(raylib
  URL https://github.com/raysan5/raylib/archive/refs/tags/6.2.tar.gz
  URL_HASH SHA256=df7a13129b1bec9e73a6962efff170beba310ee6eab8f94cd000b7316b4db5ee
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE
  ${app_raylib_declare_opts}
  FIND_PACKAGE_ARGS 6 CONFIG)
FetchContent_MakeAvailable(raylib)

add_library(app_dep_raylib INTERFACE)
target_link_libraries(app_dep_raylib INTERFACE raylib)
add_library(dep::raylib ALIAS app_dep_raylib)

# The proof: raylib_hello --frames 60 exits 0.
set(app_raylib_hello "${CMAKE_CURRENT_LIST_DIR}/../../examples/raylib_hello.cpp")
if(EXISTS "${app_raylib_hello}")
  add_executable(raylib_hello "${app_raylib_hello}")
  app_target_options(raylib_hello)
  target_link_libraries(raylib_hello PRIVATE dep::raylib)
endif()
