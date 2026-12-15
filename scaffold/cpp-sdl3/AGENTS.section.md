## SDL3 (window library)

- **SDL 3.4.22**: window, input, audio, gamepads, `SDL_Renderer` (2D), SDL_GPU
  (3D). Link `dep::sdl3`; proof: `sdl3_hello --frames 60` exits 0. **SDL3 is
  not SDL2** (most code online is): `bool` returns, `SDL_EVENT_*`.
  **Read `docs/libs/sdl3.md` before writing SDL code.**
