// LEAKS IN SYSTEM LIBRARIES, NOT IN THIS PROJECT: what LeakSanitizer is told to
// ignore. Compiled into every executable of the asan preset by
// app_target_options (cmake/options.cmake), so every run uses it, by hand or
// by ctest, with no environment variable to remember.
//
// A line here hides real leaks in that library, so add one only for a library
// that is not ours, with the date and how it was found. A leak in our code is
// fixed, never listed.

extern "C" const char* __lsan_default_suppressions()
{
    return
        // 2026-12-15: fontconfig, loaded by libdecor for window decorations
        // under Wayland (GLFW). Its cache is never freed at exit.
        "leak:libfontconfig.so\n";
}
