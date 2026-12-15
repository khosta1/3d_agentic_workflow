# cmake/deps/

One file per library, read by `CMakeLists.txt` in name order. A `cpp-<lib>`
module of the baseline lays one down; a library added by hand follows the
same contract.

## The contract

- File name `<nn>-<lib>.cmake`. `nn` orders them: 10 math, 20 the window
  library, 30 what needs the window (imgui), 40 tools (tracy).
- It makes the library available and defines **`dep::<lib>`**, an alias the
  project links: `target_link_libraries(<target> PRIVATE dep::<lib>)`.
- It links nothing into the project's own targets by itself.
- `find_package` is tried first, then the pinned source is fetched
  (`FetchContent_Declare(... FIND_PACKAGE_ARGS ...)`): a system or vcpkg
  install wins, and with neither the first configure downloads the library
  into the build folder. To share downloads between build folders, configure
  with `-DFETCHCONTENT_BASE_DIR=<a cache folder>`.
- Its module also lays down `docs/libs/<lib>.md` (versions, traps, Linux
  packages) and a short AGENTS.md section pointing to it.
- If `examples/<lib>_hello.cpp` exists, it adds `<lib>_hello`: opens a window
  (or calls the library), runs `--frames N` frames and exits 0. Delete the
  example and the target goes with it.

## Why a folder read by a glob

A module can then add or remove a library without editing `CMakeLists.txt`,
which is the project's own file, edited by hand.
