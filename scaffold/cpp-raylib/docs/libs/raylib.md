# raylib in this project

Laid down by the baseline's `cpp-raylib` module, owned by the project from then
on: keep it true when the pin, the build or the code's use of it changes.
`AGENTS.md` carries the short form and points here.

- **raylib 6.2**: window, input, 2D and simple 3D drawing, audio, one small C
  API; the fastest way to a prototype, the least control over the frame.
  `cmake/deps/20-raylib.cmake` defines `dep::raylib`; link it. Proof:
  `raylib_hello --frames 60` exits 0.
- Its own GLFW is built in: a project with raylib never adds GLFW. On Linux it
  builds for X11 (Wayland through XWayland); `-DGLFW_BUILD_WAYLAND=ON` for native.
- In C++, colours and vectors are brace-initialised (`Color{r, g, b, a}`), and
  the `RAYWHITE`-style constants work as they are.
- **First configure downloads** raylib (pinned by hash). An installed raylib 6
  is used instead when CMake finds it.
- **Linux** dnf: `libX11-devel libXrandr-devel libXinerama-devel libXcursor-devel
  libXi-devel mesa-libGL-devel`; apt: `libx11-dev libxrandr-dev libxinerama-dev
  libxcursor-dev libxi-dev libgl1-mesa-dev`.
