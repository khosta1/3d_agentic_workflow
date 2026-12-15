# SFML 3: window, input, 2D graphics, audio. Laid down by the cpp-sfml module;
# the contract every file here follows is cmake/deps/README.md.
#
# Pinned by content, not by tag: the release tarball and its SHA-256. A tag can
# be moved upstream; a hash cannot, and a download that differs fails here, at
# configure, instead of building something nobody tried. No git is needed for
# SFML itself (its audio and font libraries below still come by git).
include(FetchContent)

# On Linux SFML defaults to the system's FreeType, Vorbis, FLAC and Ogg, four
# -devel packages to install on every machine. OFF builds its bundled copies,
# as it does on Windows and macOS: then only X11, udev and GL come from the
# system. Set ON to use installed ones (smaller first build).
set(SFML_USE_SYSTEM_DEPS OFF CACHE BOOL "SFML: use the system's FreeType, Vorbis, FLAC, Ogg")
# Sockets and HTTP are not what a window library is chosen for; ON if needed.
set(SFML_BUILD_NETWORK OFF CACHE BOOL "SFML: build the Network module")

set(app_sfml_declare_opts SYSTEM) # its headers raise no warnings in our targets
if(CMAKE_VERSION VERSION_GREATER_EQUAL 3.28)
  list(APPEND app_sfml_declare_opts EXCLUDE_FROM_ALL) # build only what we link
endif()

FetchContent_Declare(SFML
  URL https://github.com/SFML/SFML/archive/refs/tags/3.0.2.tar.gz
  URL_HASH SHA256=0034e05f95509e5d3fb81b1625713e06da7b068f210288ce3fd67106f8f46995
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE
  ${app_sfml_declare_opts}
  # An installed SFML 3 (system, vcpkg) wins; SFML 2 does not match and is skipped.
  FIND_PACKAGE_ARGS 3 COMPONENTS Graphics Window System Audio)
FetchContent_MakeAvailable(SFML)

add_library(app_dep_sfml INTERFACE)
target_link_libraries(app_dep_sfml INTERFACE SFML::Graphics SFML::Window SFML::System SFML::Audio)
add_library(dep::sfml ALIAS app_dep_sfml)

# The proof that it links and opens a window: sfml_hello --frames 60 exits 0.
set(app_sfml_hello "${CMAKE_CURRENT_LIST_DIR}/../../examples/sfml_hello.cpp")
if(EXISTS "${app_sfml_hello}")
  add_executable(sfml_hello "${app_sfml_hello}")
  app_target_options(sfml_hello)
  target_link_libraries(sfml_hello PRIVATE dep::sfml)
endif()
