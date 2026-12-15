## Dear ImGui (debug UI)

- Debug panels and tools, not the game's UI. Link `dep::imgui` (backend from
  the window module); proof: `imgui_hello --frames 60` exits 0, and its source
  is each backend's init/frame/shutdown in order. Two ImGui pins on purpose.
  **Read `docs/libs/imgui.md` before changing a pin or the shutdown order.**
