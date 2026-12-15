# Tracy in this project

Laid down by the baseline's `cpp-tracy` module, owned by the project from then
on: keep it true when the pin, the build or the code's use of it changes.
`AGENTS.md` carries the short form and points here.

- **Tracy 0.15.0** client: `#include <tracy/Tracy.hpp>`, `ZoneScoped` /
  `ZoneScopedN("name")` in functions, `FrameMark` once per frame; link
  `dep::tracy`. Proof: `tracy_hello --frames 60` exits 0.
- **Collected only in the `profile` preset** (`TRACY_ENABLE` follows
  `APP_PROFILE`), and only while the profiler is connected (`TRACY_ON_DEMAND`).
  In every other preset the macros are empty: leave zones in the code.
- **The profiler window** is a separate program of the same version (0.15.0):
  the Windows release from github.com/wolfpld/tracy, or built from its
  `profiler/` folder on Linux. A client and a profiler of different versions
  do not talk.
