## C++

- **Build:** `{{BUILD_CMD}}` (fresh folder: `{{CONFIGURE_CMD}}` first). Who
  builds and how a build is reported: the `build` skill. A change is not
  "done" until it built, or the report says plainly that it did not.
- **The first error, verbatim.** Everything after it is usually fallout.
- **Warnings are read, not rounded to clean.**
- Headers say what a type is for; the `.cpp` says how. A comment that restates
  the code is deleted.
