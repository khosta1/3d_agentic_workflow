# Dear ImGui in this project

Laid down by the baseline's `cpp-imgui` module, owned by the project from then
on: keep it true when the pin, the build or the code's use of it changes.
`AGENTS.md` carries the short form and points here.

- **Dear ImGui**, for debug panels, tuning sliders and tools, not the game's
  own UI. `cmake/deps/30-imgui.cmake` defines `dep::imgui` with the window
  module's backend: SFML (imgui-sfml v3.0), SDL3 (SDL_Renderer and SDL_GPU),
  GLFW (OpenGL 3), raylib (rlImGui). Proof: `imgui_hello --frames 60` exits 0;
  its source shows each backend's init, frame and shutdown, in order.
- **Two pins, on purpose**: 1.91.9b with SFML (imgui-sfml v3.0 accepts only
  1.91.x), 1.93.1 with the others (rlImGui needs 1.92+). Raise the SFML pin
  only together with imgui-sfml, from tarball + SHA-256.
- **SFML: close the window before `ImGui::SFML::Shutdown()`.** Shutdown frees
  the cursors the open window still uses; on X11 that ends in `BadCursor`, exit 1.
- `imgui.ini` (window layout) is written to the working folder and ignored by
  git; set `ImGui::GetIO().IniFilename = nullptr` where a run must leave no file.
