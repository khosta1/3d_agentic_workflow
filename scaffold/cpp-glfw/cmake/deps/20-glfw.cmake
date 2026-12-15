# GLFW: window, input and an OpenGL context; plus glad, the loader that makes
# OpenGL past 1.1 callable (third_party/glad/, generated once, no extensions).
# Laid down by the cpp-glfw module; contract: cmake/deps/README.md. Pinned by
# release tarball + SHA-256: a tag can move, a hash cannot.
include(FetchContent)

set(GLFW_BUILD_EXAMPLES OFF CACHE BOOL "GLFW: examples")
set(GLFW_BUILD_TESTS OFF CACHE BOOL "GLFW: tests")
set(GLFW_BUILD_DOCS OFF CACHE BOOL "GLFW: documentation")
set(GLFW_INSTALL OFF CACHE BOOL "GLFW: install rules")

set(app_glfw_declare_opts SYSTEM)
if(CMAKE_VERSION VERSION_GREATER_EQUAL 3.28)
  list(APPEND app_glfw_declare_opts EXCLUDE_FROM_ALL)
endif()

# "glfw3": the name an install's config file carries (glfw3Config.cmake).
FetchContent_Declare(glfw3
  URL https://github.com/glfw/glfw/archive/refs/tags/3.5.1.tar.gz
  URL_HASH SHA256=5234f4f29473e9a06bc7847d8371858dd135d38466eeeaa652fdc9f8f9ff0c20
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE
  ${app_glfw_declare_opts}
  FIND_PACKAGE_ARGS 3.4 CONFIG)
FetchContent_MakeAvailable(glfw3)

set(app_glad_dir "${CMAKE_CURRENT_LIST_DIR}/../../third_party/glad")
add_library(app_glad STATIC "${app_glad_dir}/src/gl.c")
target_include_directories(app_glad SYSTEM PUBLIC "${app_glad_dir}/include")

add_library(app_dep_glfw INTERFACE)
target_link_libraries(app_dep_glfw INTERFACE glfw app_glad)
add_library(dep::glfw ALIAS app_dep_glfw)

# The proof: glfw_hello --frames 60 exits 0.
set(app_glfw_hello "${CMAKE_CURRENT_LIST_DIR}/../../examples/glfw_hello.cpp")
if(EXISTS "${app_glfw_hello}")
  add_executable(glfw_hello "${app_glfw_hello}")
  app_target_options(glfw_hello)
  target_link_libraries(glfw_hello PRIVATE dep::glfw)
endif()
