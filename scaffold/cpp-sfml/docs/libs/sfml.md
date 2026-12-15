# SFML in this project

Laid down by the baseline's `cpp-sfml` module, owned by the project from then
on: keep it true when the pin, the build or the code's use of it changes.
`AGENTS.md` carries the short form and points here.

- **SFML 3.0.2**: window, input, 2D drawing, audio. `cmake/deps/20-sfml.cmake`
  defines `dep::sfml`; link it: `target_link_libraries(<target> PRIVATE dep::sfml)`.
  Proof it works here: `sfml_hello --frames 60` exits 0.
- **SFML 3 is not SFML 2**, and most code online is 2. Events:
  `while (const std::optional e = window.pollEvent())`, then `e->is<sf::Event::Closed>()`
  / `e->getIf<sf::Event::KeyPressed>()`. Vectors brace-initialised:
  `sf::VideoMode({w, h})`, `setPosition({x, y})`. Keys: `sf::Keyboard::Scancode`.
- **First configure downloads** SFML (pinned by hash) and, by git, its FreeType,
  Ogg, Vorbis and FLAC (`SFML_USE_SYSTEM_DEPS=OFF`): a few minutes, once per
  build folder. Linked statically: nothing to ship beside the executable.
  An installed SFML 3 is used instead when CMake finds it (shared by default;
  a static install needs `-DSFML_STATIC_LIBRARIES=ON`).
- **Linux needs** X11, udev and GL headers. dnf: `libX11-devel libXrandr-devel
  libXcursor-devel libXi-devel mesa-libGL-devel systemd-devel`; apt:
  `libx11-dev libxrandr-dev libxcursor-dev libxi-dev libgl1-mesa-dev libudev-dev`.
  The window runs on X11 (Wayland through XWayland) and needs a display.
