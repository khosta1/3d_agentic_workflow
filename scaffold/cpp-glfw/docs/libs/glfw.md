# GLFW + OpenGL in this project

Laid down by the baseline's `cpp-glfw` module, owned by the project from then
on: keep it true when the pin, the build or the code's use of it changes.
`AGENTS.md` carries the short form and points here.

- **GLFW 3.5.1** (window, input, GL context) and **glad** (OpenGL 4.6 core
  loader, generated into `third_party/glad/`, no extensions).
  `cmake/deps/20-glfw.cmake` defines `dep::glfw` (both); link it. Proof:
  `glfw_hello --frames 60` exits 0.
- **Include `<glad/gl.h>` before `<GLFW/glfw3.h>`**, and call
  `gladLoadGL(glfwGetProcAddress)` once the context is current: every GL call
  before it crashes. A core profile draws nothing without a bound VAO.
- **glad is generated, never edited.** To add extensions or change the version,
  regenerate it (`third_party/glad/README.md`).
- **First configure downloads** GLFW (pinned by hash). An installed GLFW 3.4+ is
  used instead when CMake finds it.
- **Linux** builds both X11 and Wayland; dnf: `libX11-devel libXrandr-devel
  libXinerama-devel libXcursor-devel libXi-devel wayland-devel
  wayland-protocols-devel libxkbcommon-devel mesa-libGL-devel`; apt:
  `libx11-dev libxrandr-dev libxinerama-dev libxcursor-dev libxi-dev
  libwayland-dev wayland-protocols libxkbcommon-dev libgl1-mesa-dev`. An old
  system xkbcommon may print `unrecognized keysym "dead_hamza"` at start under
  Wayland: harmless, the Compose file is newer than the library.
