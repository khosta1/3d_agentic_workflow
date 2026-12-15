# SDL3 in this project

Laid down by the baseline's `cpp-sdl3` module, owned by the project from then
on: keep it true when the pin, the build or the code's use of it changes.
`AGENTS.md` carries the short form and points here.

- **SDL 3.4.22**: window, input, audio, gamepads, a 2D renderer (`SDL_Renderer`)
  and **SDL_GPU** for 3D (Vulkan, D3D12, Metal behind one API).
  `cmake/deps/20-sdl3.cmake` defines `dep::sdl3`; link it. Proof:
  `sdl3_hello --frames 60` exits 0.
- **SDL3 is not SDL2**, and most code online is 2: functions return `bool`
  (true = success), events are `SDL_EVENT_*`, `SDL_CreateWindowAndRenderer`
  takes no renderer flags, `SDL_main.h` only when SDL must own `main`.
- **First configure downloads** SDL (pinned by hash) and builds it static.
  An installed SDL 3 is used instead when CMake finds it.
- **Linux**: SDL builds only the backends whose headers it finds, so a missing
  package means a missing feature, not an error. Full set, dnf:
  `libX11-devel libXext-devel libXrandr-devel libXcursor-devel libXi-devel
  libXfixes-devel libXScrnSaver-devel libXtst-devel wayland-devel
  wayland-protocols-devel libxkbcommon-devel libdecor-devel mesa-libEGL-devel
  mesa-libGL-devel mesa-libgbm-devel libdrm-devel alsa-lib-devel
  pulseaudio-libs-devel pipewire-devel dbus-devel ibus-devel libusbx-devel
  systemd-devel`; apt: the same names in `-dev` form (`libx11-dev`,
  `libwayland-dev`, `libpipewire-0.3-dev`, ...). A `wayland-scanner` older than
  SDL's protocol files prints "XML failed validation against built-in DTD"
  while building SDL: harmless, it is SDL's build and not our warnings.
