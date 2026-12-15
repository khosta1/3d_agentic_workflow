# Tracy, the frame profiler: its client library. Laid down by the cpp-tracy
# module; contract: cmake/deps/README.md. Pinned by release tarball + SHA-256.
#
# Collected only where APP_PROFILE is on (the profile preset). Everywhere else
# TRACY_ENABLE is off and every ZoneScoped / FrameMark compiles to nothing, so
# the zones stay in the code and cost nothing in debug or release.
include(FetchContent)

set(TRACY_ENABLE ${APP_PROFILE} CACHE BOOL "Tracy: collect zones (on in the profile preset)")
# Collect only while the profiler is connected: a profile build left running
# without it does not grow a buffer of events nobody reads.
set(TRACY_ON_DEMAND ON CACHE BOOL "Tracy: collect only while the profiler is connected")

set(app_tracy_declare_opts SYSTEM)
if(CMAKE_VERSION VERSION_GREATER_EQUAL 3.28)
  list(APPEND app_tracy_declare_opts EXCLUDE_FROM_ALL)
endif()

# "Tracy", capitalised: an install provides TracyConfig.cmake, and the name
# here is the name find_package looks for. Tracy writes no version file, so an
# installed one is taken whatever its version: the profiler must match it.
FetchContent_Declare(Tracy
  URL https://github.com/wolfpld/tracy/archive/refs/tags/v0.15.0.tar.gz
  URL_HASH SHA256=3d57da54aa67d7875da1e8fecd0bd5957675cef73c27dd52bffb6ab8d290a5e6
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE
  ${app_tracy_declare_opts}
  FIND_PACKAGE_ARGS CONFIG)
# Without LTO: under CMAKE_INTERPROCEDURAL_OPTIMIZATION Tracy builds an OBJECT
# library, whose objects CMake links only into targets that name it directly -
# not through dep::tracy below, so the link fails (undefined tracy::rpmalloc).
# A plain static client costs nothing that matters: LTO is for our code.
set(app_tracy_saved_ipo ${CMAKE_INTERPROCEDURAL_OPTIMIZATION})
set(CMAKE_INTERPROCEDURAL_OPTIMIZATION OFF)
FetchContent_MakeAvailable(Tracy)
set(CMAKE_INTERPROCEDURAL_OPTIMIZATION ${app_tracy_saved_ipo})

add_library(app_dep_tracy INTERFACE)
target_link_libraries(app_dep_tracy INTERFACE Tracy::TracyClient)
add_library(dep::tracy ALIAS app_dep_tracy)

# The proof: tracy_hello --frames 60 exits 0, with zones on or off. No window.
set(app_tracy_hello "${CMAKE_CURRENT_LIST_DIR}/../../examples/tracy_hello.cpp")
if(EXISTS "${app_tracy_hello}")
  add_executable(tracy_hello "${app_tracy_hello}")
  app_target_options(tracy_hello)
  target_link_libraries(tracy_hello PRIVATE dep::tracy)
endif()
