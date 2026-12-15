# SDL3: window, input, audio, gamepads, a 2D renderer and SDL_GPU (Vulkan,
# D3D12, Metal behind one API). Laid down by the cpp-sdl3 module; contract:
# cmake/deps/README.md. Pinned by release tarball + SHA-256: a tag can move, a
# hash cannot.
include(FetchContent)

# Static, so nothing ships beside the executable; no test library.
set(SDL_SHARED OFF CACHE BOOL "SDL: build the shared library")
set(SDL_STATIC ON CACHE BOOL "SDL: build the static library")
set(SDL_TEST_LIBRARY OFF CACHE BOOL "SDL: build SDL3_test")

set(app_sdl3_declare_opts SYSTEM)
if(CMAKE_VERSION VERSION_GREATER_EQUAL 3.28)
  list(APPEND app_sdl3_declare_opts EXCLUDE_FROM_ALL)
endif()

FetchContent_Declare(SDL3
  URL https://github.com/libsdl-org/SDL/archive/refs/tags/release-3.4.22.tar.gz
  URL_HASH SHA256=57f2e10625fcc9190e3393d1c28dc9162e86c72414c50fff679d3e3c3519c349
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE
  ${app_sdl3_declare_opts}
  # An installed SDL 3 (system, vcpkg) wins; SDL2 has another name and is never taken.
  FIND_PACKAGE_ARGS 3 CONFIG COMPONENTS SDL3)
FetchContent_MakeAvailable(SDL3)

add_library(app_dep_sdl3 INTERFACE)
target_link_libraries(app_dep_sdl3 INTERFACE SDL3::SDL3)
add_library(dep::sdl3 ALIAS app_dep_sdl3)

# The proof: sdl3_hello --frames 60 exits 0.
set(app_sdl3_hello "${CMAKE_CURRENT_LIST_DIR}/../../examples/sdl3_hello.cpp")
if(EXISTS "${app_sdl3_hello}")
  add_executable(sdl3_hello "${app_sdl3_hello}")
  app_target_options(sdl3_hello)
  target_link_libraries(sdl3_hello PRIVATE dep::sdl3)
endif()
