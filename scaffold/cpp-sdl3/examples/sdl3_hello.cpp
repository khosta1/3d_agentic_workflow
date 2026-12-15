// sdl3_hello: proves SDL3 links, opens a window and draws with its renderer.
//
//   sdl3_hello              runs until the window is closed or Escape
//   sdl3_hello --frames 60  runs 60 frames and exits 0: the smoke check
//
// SDL3, not SDL2: functions return bool (true = success), events are
// SDL_EVENT_*, SDL_main.h is optional. Most examples online are SDL2.

#include <SDL3/SDL.h>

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

    if (!SDL_Init(SDL_INIT_VIDEO)) {
        std::cerr << "sdl3_hello: SDL_Init: " << SDL_GetError() << '\n';
        return 1;
    }
    SDL_Window* window = nullptr;
    SDL_Renderer* renderer = nullptr;
    if (!SDL_CreateWindowAndRenderer("sdl3_hello", 640, 360, 0, &window, &renderer)) {
        std::cerr << "sdl3_hello: window: " << SDL_GetError() << '\n';
        SDL_Quit();
        return 1;
    }
    SDL_SetRenderVSync(renderer, 1);

    bool running = true;
    int frame = 0;
    for (; running && frame != frames; ++frame) {
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_EVENT_QUIT)
                running = false;
            else if (event.type == SDL_EVENT_KEY_DOWN && event.key.key == SDLK_ESCAPE)
                running = false;
        }
        const float t = static_cast<float>(SDL_GetTicks()) / 1000.f;
        const SDL_FRect dot{320.f + 200.f * std::sin(t * 2.f) - 40.f, 140.f, 80.f, 80.f};
        SDL_SetRenderDrawColor(renderer, 24, 24, 32, 255);
        SDL_RenderClear(renderer);
        SDL_SetRenderDrawColor(renderer, 230, 120, 40, 255);
        SDL_RenderFillRect(renderer, &dot);
        SDL_RenderPresent(renderer);
    }

    const int version = SDL_GetVersion();
    std::cout << "sdl3_hello: " << frame << " frames, SDL " << SDL_VERSIONNUM_MAJOR(version) << '.'
              << SDL_VERSIONNUM_MINOR(version) << '.' << SDL_VERSIONNUM_MICRO(version)
              << ", video " << SDL_GetCurrentVideoDriver() << ", renderer "
              << SDL_GetRendererName(renderer) << '\n';
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return 0;
}
