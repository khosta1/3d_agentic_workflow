## SFML (window library)

- **SFML 3.0.2**: window, input, 2D, text, audio. Link `dep::sfml`; proof:
  `sfml_hello --frames 60` exits 0. **SFML 3 is not SFML 2** (most code online
  is): events are `std::optional`, vectors brace-initialised.
  **Read `docs/libs/sfml.md` before writing SFML code.**
