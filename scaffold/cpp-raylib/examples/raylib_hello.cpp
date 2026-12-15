// raylib_hello: proves raylib links, opens a window and draws.
//
//   raylib_hello              runs until the window is closed or Escape
//   raylib_hello --frames 60  runs 60 frames and exits 0: the smoke check

#include <raylib.h>

#include <charconv>
#include <cmath>
#include <iostream>
#include <string_view>

namespace {

// -1 = run until closed.
int framesFromArgs(int argc, char** argv)
{
    for (int i = 1; i + 1 < argc; ++i) {
        if (std::string_view(argv[i]) == "--frames") {
            const std::string_view value(argv[i + 1]);
            int frames = -1;
            std::from_chars(value.data(), value.data() + value.size(), frames);
            return frames;
        }
    }
    return -1;
}

} // namespace

int main(int argc, char** argv)
{
    const int frames = framesFromArgs(argc, argv);

    SetTraceLogLevel(LOG_WARNING); // raylib logs every step of startup at INFO
    InitWindow(640, 360, "raylib_hello");
    if (!IsWindowReady()) {
        std::cerr << "raylib_hello: no window\n";
        return 1;
    }
    SetTargetFPS(60);

    int frame = 0;
    for (; !WindowShouldClose() && frame != frames; ++frame) {
        const float t = static_cast<float>(GetTime());
        BeginDrawing();
        ClearBackground(Color{24, 24, 32, 255});
        DrawCircleV(Vector2{320.f + 200.f * std::sin(t * 2.f), 180.f}, 40.f,
                    Color{230, 120, 40, 255});
        DrawText("raylib_hello", 16, 16, 20, RAYWHITE);
        EndDrawing();
    }
    CloseWindow();

    std::cout << "raylib_hello: " << frame << " frames, raylib " << RAYLIB_VERSION << '\n';
    return 0;
}
