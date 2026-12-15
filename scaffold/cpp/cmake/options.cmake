# Build options for the whole project, set by the presets (CMakePresets.json);
# a configure without a preset gets them all off and a Debug build.
#
# Global options (sanitizers, LTO, profiling, -march) are set here, before
# cmake/deps/ is read, so the libraries are built the same way: half a program
# with ASan or LTO is a build that lies. Warnings are per target
# (app_target_options), so a library's own warnings never fail our build.
#
# The generator is left to CMake: Visual Studio on Windows (works from any
# shell, no developer prompt needed), Makefiles elsewhere. For Ninja, set the
# environment variable CMAKE_GENERATOR=Ninja before the first configure.

option(APP_WARNINGS_AS_ERRORS "Treat warnings in our targets as errors (CI)" OFF)
option(APP_SANITIZE "AddressSanitizer (everything) + UBSan (our targets) outside MSVC" OFF)
option(APP_LTO "Link-time optimisation" OFF)
option(APP_PROFILE "Profiling: symbols, frame pointers, APP_PROFILE=1 for profiler zones" OFF)
option(APP_NATIVE "Tune for this machine's CPU (the binary may not run on another)" OFF)
option(APP_UNITY "Unity build of our targets (faster full builds, hides missing includes)" OFF)
option(APP_CCACHE "Use ccache or sccache when one is installed" ON)

get_property(app_multi_config GLOBAL PROPERTY GENERATOR_IS_MULTI_CONFIG)
if(NOT app_multi_config AND NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Debug CACHE STRING "Build type" FORCE)
endif()

# Executables land in build/<preset>/bin/ with every generator ($<0:> stops
# Visual Studio adding a Debug/ or Release/ folder).
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin/$<0:>")

if(APP_CCACHE AND NOT MSVC)
  find_program(APP_CACHE_PROGRAM NAMES ccache sccache)
  if(APP_CACHE_PROGRAM)
    set(CMAKE_C_COMPILER_LAUNCHER "${APP_CACHE_PROGRAM}")
    set(CMAKE_CXX_COMPILER_LAUNCHER "${APP_CACHE_PROGRAM}")
  endif()
endif()

if(APP_SANITIZE)
  # The asan preset is optimised (RelWithDebInfo), which defines NDEBUG:
  # undefine it, so asserts check what the sanitizer runs.
  if(MSVC)
    add_compile_options(/UNDEBUG)
  else()
    add_compile_options(-UNDEBUG)
  endif()
  if(MSVC)
    # Run from a shell where the MSVC ASan runtime DLL is on PATH (a VS
    # developer prompt), or the program will not start.
    add_compile_options(/fsanitize=address)
    add_link_options(/INCREMENTAL:NO)
  else()
    # ASan on everything, libraries included: an overflow of our buffer inside
    # a library is ours to find. UBSan only on our own targets
    # (app_target_options): UB inside a library is the library's, and GCC's
    # UBSan on a big generated function (SFML's GL loader) took over 30 minutes
    # for one file. Linked everywhere, so our targets find its runtime.
    add_compile_options(-fsanitize=address -fno-omit-frame-pointer)
    add_link_options(-fsanitize=address,undefined)
  endif()
endif()

if(APP_LTO)
  include(CheckIPOSupported)
  check_ipo_supported(RESULT app_ipo OUTPUT app_ipo_why LANGUAGES C CXX)
  if(app_ipo)
    set(CMAKE_INTERPROCEDURAL_OPTIMIZATION ON)
  else()
    message(WARNING "APP_LTO: link-time optimisation not available here: ${app_ipo_why}")
  endif()
endif()

if(APP_PROFILE)
  add_compile_definitions(APP_PROFILE=1)
  if(MSVC)
    set(CMAKE_MSVC_DEBUG_INFORMATION_FORMAT ProgramDatabase)
    add_link_options(/DEBUG /OPT:REF /OPT:ICF)
  else()
    add_compile_options(-g -fno-omit-frame-pointer)
  endif()
endif()

if(APP_NATIVE)
  if(MSVC)
    add_compile_options(/arch:AVX2)
  else()
    add_compile_options(-march=native)
  endif()
endif()

# Our own targets: warnings, the build type as a string, unity build.
function(app_target_options target)
  if(MSVC)
    target_compile_options(${target} PRIVATE /W4 /permissive- /Zc:__cplusplus /utf-8
      $<$<BOOL:${APP_WARNINGS_AS_ERRORS}>:/WX>)
  else()
    target_compile_options(${target} PRIVATE -Wall -Wextra -Wpedantic -Wshadow
      -Wnon-virtual-dtor -Woverloaded-virtual -Wimplicit-fallthrough
      $<$<BOOL:${APP_WARNINGS_AS_ERRORS}>:-Werror>)
    if(APP_SANITIZE)
      target_compile_options(${target} PRIVATE -fsanitize=undefined -fno-sanitize-recover=undefined)
      # Leaks of system libraries LeakSanitizer must not fail us on: one
      # definition per executable (a library would define it twice).
      get_target_property(app_target_type ${target} TYPE)
      if(app_target_type STREQUAL "EXECUTABLE")
        target_sources(${target} PRIVATE "${CMAKE_CURRENT_FUNCTION_LIST_DIR}/lsan_suppressions.cpp")
      endif()
    endif()
  endif()
  target_compile_definitions(${target} PRIVATE APP_BUILD_TYPE="$<CONFIG>")
  set_target_properties(${target} PROPERTIES UNITY_BUILD ${APP_UNITY})
endfunction()
