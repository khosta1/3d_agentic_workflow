---
paths:
  - "**/*.h"
  - "**/*.hpp"
  - "**/*.cpp"
  - "**/*.cc"
  - "**/CMakeLists.txt"
  - "**/*.cmake"
---

# C++ rules

- Match the standard and warning level the build already sets; never lower a
  warning level to get a clean build.
- Prefer value types and RAII; a raw `new` needs a reason in a comment.
- A new file is added to the build in the same change (CMakeLists.txt), or the
  compile that "passed" did not see it.
- Do not reformat code you did not otherwise change: it hides the real diff.
- Include what you use; do not rely on a header pulling in another.
- A library comes in through `cmake/deps/` (a `cpp-<lib>` module, or a file to
  its contract), never by a `FetchContent` dropped into `CMakeLists.txt`.

## Hot paths (per frame, per element)

- No allocation, no exception thrown, no lock taken per frame without a
  reason in a comment. Reserve, reuse, or allocate before the loop.
- Data layout before micro-tweaks: contiguous arrays first; split hot fields
  from cold ones when a loop reads one of them.
- "Faster" is said only with two numbers, before and after, measured in the
  `profile` preset. A guess about speed is labelled a guess.
