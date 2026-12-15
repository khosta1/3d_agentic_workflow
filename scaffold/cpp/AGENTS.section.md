## C++

- **Build:** `{{BUILD_CMD}}` (fresh folder: `{{CONFIGURE_CMD}}` first). Who
  builds, which preset proves what, how a build is reported: the `build`
  skill. A change is not "done" until it built, or the report says plainly
  that it did not.
- **Presets:** `debug`, `asan`, `release` (LTO), `profile`, `release-native`
  (opt-in, this CPU only). Folder `build/<preset>/`, executables in its `bin/`.
  Options live in `cmake/options.cmake`, never as flags typed into a target.
- **Libraries:** one file each in `cmake/deps/`, linked as `dep::<lib>`; at most
  one window library. What each is for here: its own section below.
- **The first error, verbatim.** Everything after it is usually fallout.
- **Warnings are read, not rounded to clean.**
- **Speed is measured, not argued:** two numbers from the `profile` preset,
  before and after: `/cpp:perf`. Choosing or switching a library: `/cpp:stack`.
- Headers say what a type is for; the `.cpp` says how. A comment that restates
  the code is deleted.
