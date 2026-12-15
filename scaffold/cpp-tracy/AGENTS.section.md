## Tracy (profiler)

- `#include <tracy/Tracy.hpp>`, `ZoneScoped` in functions, `FrameMark` per
  frame; link `dep::tracy`. Collected only in the `profile` preset, empty
  elsewhere: leave zones in. The profiler window must be the same version
  (0.15.0). **Details: `docs/libs/tracy.md`.**
