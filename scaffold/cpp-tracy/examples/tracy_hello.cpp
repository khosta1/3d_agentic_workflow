// tracy_hello: proves the Tracy client links and that zones compile on and off.
//
//   tracy_hello --frames 60   60 frames of fake work, then exit 0: the smoke check
//   tracy_hello               runs until killed: connect the Tracy profiler to see it
//
// Zones are collected only in the profile preset (TRACY_ENABLE); elsewhere
// ZoneScoped and FrameMark compile to nothing.

#include <tracy/Tracy.hpp>

#include <charconv>
#include <chrono>
#include <cmath>
#include <iostream>
#include <string_view>
#include <thread>

namespace {

// -1 = run until killed.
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

double simulate(int frame)
{
    ZoneScopedN("simulate");
    double sum = 0.0;
    for (int i = 0; i < 20000; ++i)
        sum += std::sin(frame * 0.01 + i * 0.001);
    return sum;
}

} // namespace

int main(int argc, char** argv)
{
    const int frames = framesFromArgs(argc, argv);
    double total = 0.0;
    int frame = 0;
    for (; frame != frames; ++frame) {
        total += simulate(frame);
        std::this_thread::sleep_for(std::chrono::milliseconds(16));
        FrameMark;
    }
#ifdef TRACY_ENABLE
    const char* zones = "collected";
#else
    const char* zones = "compiled out";
#endif
    std::cout << "tracy_hello: " << frame << " frames, zones " << zones << " (checksum "
              << static_cast<long long>(total) << ")\n";
    return 0;
}
