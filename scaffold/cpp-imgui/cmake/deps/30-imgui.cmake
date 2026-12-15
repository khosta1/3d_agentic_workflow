# Dear ImGui, with a backend for the window library already read from
# cmake/deps/ (20-*). Laid down by the cpp-imgui module; contract:
# cmake/deps/README.md. Pinned by release tarball + SHA-256: a tag can move,
# a hash cannot.
#
# TWO ImGui versions, chosen by the backend, and the reason is one library:
# imgui-sfml v3.0 accepts only ImGui >= 1.91.1 and < 1.92.0, while rlImGui
# (raylib) needs 1.92's texture API. So SFML gets 1.91.9b and every other
# backend the current release. Raise the SFML pin only with imgui-sfml.
include(FetchContent)

set(app_imgui_declare_opts SYSTEM)
if(CMAKE_VERSION VERSION_GREATER_EQUAL 3.28)
  list(APPEND app_imgui_declare_opts EXCLUDE_FROM_ALL)
endif()

# ImGui has no CMake project: these fetch the sources, and a backend target
# compiles them.
macro(app_imgui_fetch_191)
  FetchContent_Declare(imgui
    URL https://github.com/ocornut/imgui/archive/refs/tags/v1.91.9b.tar.gz
    URL_HASH SHA256=8e1bbc76c71d74fef2fb85db7e7ca8eba13d6a86623c54992b60162db554ffdb
    DOWNLOAD_EXTRACT_TIMESTAMP TRUE
    ${app_imgui_declare_opts})
  FetchContent_MakeAvailable(imgui)
endmacro()
macro(app_imgui_fetch_current)
  FetchContent_Declare(imgui
    URL https://github.com/ocornut/imgui/archive/refs/tags/v1.93.1.tar.gz
    URL_HASH SHA256=ab054563b427b32d3096a1bd975813d355aaabecfeb537f13cfda9d1dedfe2af
    DOWNLOAD_EXTRACT_TIMESTAMP TRUE
    ${app_imgui_declare_opts})
  FetchContent_MakeAvailable(imgui)
endmacro()

# ImGui's core plus the given backend sources, as one static library.
function(app_imgui_library)
  add_library(app_imgui STATIC
    "${imgui_SOURCE_DIR}/imgui.cpp" "${imgui_SOURCE_DIR}/imgui_draw.cpp"
    "${imgui_SOURCE_DIR}/imgui_tables.cpp" "${imgui_SOURCE_DIR}/imgui_widgets.cpp"
    "${imgui_SOURCE_DIR}/imgui_demo.cpp" ${ARGN})
  target_include_directories(app_imgui SYSTEM PUBLIC
    "${imgui_SOURCE_DIR}" "${imgui_SOURCE_DIR}/backends")
endfunction()

add_library(app_dep_imgui INTERFACE)
add_library(dep::imgui ALIAS app_dep_imgui)
set(app_imgui_backend "")

if(TARGET dep::sfml)
  # An installed ImGui-SFML 3 (vcpkg) wins; otherwise ImGui and imgui-sfml are
  # fetched and imgui-sfml is handed the SFML targets already defined.
  find_package(ImGui-SFML 3 QUIET)
  if(NOT ImGui-SFML_FOUND)
    app_imgui_fetch_191()
    set(IMGUI_DIR "${imgui_SOURCE_DIR}")
    set(IMGUI_SFML_FIND_SFML OFF CACHE BOOL "imgui-sfml: SFML comes from cmake/deps/20-sfml.cmake")
    FetchContent_Declare(ImGui-SFML
      URL https://github.com/SFML/imgui-sfml/archive/refs/tags/v3.0.tar.gz
      URL_HASH SHA256=561a04407dcc913b8f1c25a164ad4907852b51fb4f11907d1ab9db6351af911b
      DOWNLOAD_EXTRACT_TIMESTAMP TRUE
      ${app_imgui_declare_opts})
    FetchContent_MakeAvailable(ImGui-SFML)
  endif()
  target_link_libraries(app_dep_imgui INTERFACE ImGui-SFML::ImGui-SFML)
  set(app_imgui_backend SFML)
elseif(TARGET dep::sdl3)
  # SDL3 for input; SDL_Renderer (2D) and SDL_GPU both, the project picks one.
  app_imgui_fetch_current()
  app_imgui_library(
    "${imgui_SOURCE_DIR}/backends/imgui_impl_sdl3.cpp"
    "${imgui_SOURCE_DIR}/backends/imgui_impl_sdlrenderer3.cpp"
    "${imgui_SOURCE_DIR}/backends/imgui_impl_sdlgpu3.cpp")
  target_link_libraries(app_imgui PUBLIC dep::sdl3)
  target_link_libraries(app_dep_imgui INTERFACE app_imgui)
  set(app_imgui_backend SDL3)
elseif(TARGET dep::glfw)
  # GLFW for input, OpenGL 3 for drawing (its own small loader, beside glad).
  app_imgui_fetch_current()
  app_imgui_library(
    "${imgui_SOURCE_DIR}/backends/imgui_impl_glfw.cpp"
    "${imgui_SOURCE_DIR}/backends/imgui_impl_opengl3.cpp")
  target_link_libraries(app_imgui PUBLIC dep::glfw)
  target_link_libraries(app_dep_imgui INTERFACE app_imgui)
  set(app_imgui_backend GLFW)
elseif(TARGET dep::raylib)
  # rlImGui: ImGui drawn through raylib. Pinned to its tag for raylib 6.
  app_imgui_fetch_current()
  FetchContent_Declare(rlimgui
    URL https://github.com/raylib-extras/rlImGui/archive/refs/tags/Raylib_6_0.tar.gz
    URL_HASH SHA256=2d2385f42595ca1f5fd10434c1d34b4392994ba28105454ab88bc808a9bafd33
    DOWNLOAD_EXTRACT_TIMESTAMP TRUE
    ${app_imgui_declare_opts})
  FetchContent_MakeAvailable(rlimgui)
  app_imgui_library("${rlimgui_SOURCE_DIR}/rlImGui.cpp")
  target_include_directories(app_imgui SYSTEM PUBLIC "${rlimgui_SOURCE_DIR}")
  target_link_libraries(app_imgui PUBLIC dep::raylib)
  target_link_libraries(app_dep_imgui INTERFACE app_imgui)
  set(app_imgui_backend RAYLIB)
else()
  # No window module: ImGui's core alone (drawing is then the project's job,
  # through ImGui::GetDrawData()).
  app_imgui_fetch_current()
  app_imgui_library()
  target_link_libraries(app_dep_imgui INTERFACE app_imgui)
  message(STATUS "cpp-imgui: no window module with a backend; ImGui core only")
endif()

# The proof: imgui_hello --frames 60 exits 0. Only with a backend to draw through.
set(app_imgui_hello "${CMAKE_CURRENT_LIST_DIR}/../../examples/imgui_hello.cpp")
if(app_imgui_backend AND EXISTS "${app_imgui_hello}")
  add_executable(imgui_hello "${app_imgui_hello}")
  app_target_options(imgui_hello)
  target_link_libraries(imgui_hello PRIVATE dep::imgui)
  target_compile_definitions(imgui_hello PRIVATE APP_IMGUI_${app_imgui_backend}=1)
endif()
