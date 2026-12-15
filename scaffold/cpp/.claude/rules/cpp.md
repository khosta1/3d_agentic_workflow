---
paths:
  - "**/*.h"
  - "**/*.hpp"
  - "**/*.cpp"
  - "**/*.cc"
  - "**/CMakeLists.txt"
---

# C++ rules

- Match the standard and warning level the build already sets; never lower a
  warning level to get a clean build.
- Prefer value types and RAII; a raw `new` needs a reason in a comment.
- A new file is added to the build in the same change (CMakeLists.txt), or the
  compile that "passed" did not see it.
- Do not reformat code you did not otherwise change: it hides the real diff.
- Include what you use; do not rely on a header pulling in another.
