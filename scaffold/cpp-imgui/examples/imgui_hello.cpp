// imgui_hello: proves Dear ImGui links and draws through the window module's
// backend.
//
//   imgui_hello              runs until the window is closed
//   imgui_hello --frames 60  runs 60 frames and exits 0: the smoke check
//
// One backend per window module; the build defines APP_IMGUI_<BACKEND>. Each
// block below is the whole lifecycle for its backend: init, a frame, shutdown,
// in the order the backend needs.

#include <imgui.h>

#include <charconv>
#include <iostream>
#include <string_view>

#if defined(APP_IMGUI_SFML)
#include <SFML/Graphics.hpp>
#include <imgui-SFML.h>
#include <optional>
#elif defined(APP_IMGUI_SDL3)
#include <SDL3/SDL.h>
#include <imgui_impl_sdl3.h>
#include <imgui_impl_sdlrenderer3.h>
#elif defined(APP_IMGUI_GLFW)
#include <glad/gl.h> // before GLFW
#include <GLFW/glfw3.h>
#include <imgui_impl_glfw.h>
#include <imgui_impl_opengl3.h>
#elif defined(APP_IMGUI_RAYLIB)
#include <raylib.h>
#include <rlImGui.h>
#else
#error "imgui_hello: no backend for this window module yet"
#endif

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

// The same panel on every backend.
void panel(int frame, float& value)
{
    ImGui::Begin("imgui_hello");
    ImGui::Text("frame %d", frame);
    ImGui::SliderFloat("value", &value, 0.f, 1.f);
    ImGui::End();
}

} // namespace

int main(int argc, char** argv)
{
    const int frames = framesFromArgs(argc, argv);
    float value = 0.5f;
    int frame = 0;

#if defined(APP_IMGUI_SFML)
    sf::RenderWindow window(sf::VideoMode({800u, 500u}), "imgui_hello");
    window.setFramerateLimit(60);
    if (!ImGui::SFML::Init(window)) {
        std::cerr << "imgui_hello: ImGui::SFML::Init failed\n";
        return 1;
    }
    ImGui::GetIO().IniFilename = nullptr; // a smoke check leaves no imgui.ini behind
    sf::Clock delta;
    for (; window.isOpen() && frame != frames; ++frame) {
        while (const std::optional event = window.pollEvent()) {
            ImGui::SFML::ProcessEvent(window, *event);
            if (event->is<sf::Event::Closed>())
                window.close();
        }
        ImGui::SFML::Update(window, delta.restart());
        panel(frame, value);
        window.clear(sf::Color(24, 24, 32));
        ImGui::SFML::Render(window);
        window.display();
    }
    // Close the window BEFORE Shutdown: Shutdown frees imgui-sfml's cursors,
    // and a window still open keeps using one; on X11 its destructor then
    // fails with BadCursor and the program exits 1.
    window.close();
    ImGui::SFML::Shutdown();

#elif defined(APP_IMGUI_SDL3)
    if (!SDL_Init(SDL_INIT_VIDEO))
        return 1;
    SDL_Window* window = nullptr;
    SDL_Renderer* renderer = nullptr;
    if (!SDL_CreateWindowAndRenderer("imgui_hello", 800, 500, 0, &window, &renderer))
        return 1;
    SDL_SetRenderVSync(renderer, 1);
    ImGui::CreateContext();
    ImGui::GetIO().IniFilename = nullptr;
    ImGui_ImplSDL3_InitForSDLRenderer(window, renderer);
    ImGui_ImplSDLRenderer3_Init(renderer);
    bool running = true;
    for (; running && frame != frames; ++frame) {
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            ImGui_ImplSDL3_ProcessEvent(&event);
            if (event.type == SDL_EVENT_QUIT)
                running = false;
        }
        ImGui_ImplSDLRenderer3_NewFrame();
        ImGui_ImplSDL3_NewFrame();
        ImGui::NewFrame();
        panel(frame, value);
        ImGui::Render();
        SDL_SetRenderDrawColor(renderer, 24, 24, 32, 255);
        SDL_RenderClear(renderer);
        ImGui_ImplSDLRenderer3_RenderDrawData(ImGui::GetDrawData(), renderer);
        SDL_RenderPresent(renderer);
    }
    ImGui_ImplSDLRenderer3_Shutdown();
    ImGui_ImplSDL3_Shutdown();
    ImGui::DestroyContext();
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();

#elif defined(APP_IMGUI_GLFW)
    if (!glfwInit())
        return 1;
    glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3);
    glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 3);
    glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE);
    glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, GLFW_TRUE);
    GLFWwindow* window = glfwCreateWindow(800, 500, "imgui_hello", nullptr, nullptr);
    if (!window)
        return 1;
    glfwMakeContextCurrent(window);
    glfwSwapInterval(1);
    if (gladLoadGL(glfwGetProcAddress) == 0)
        return 1;
    ImGui::CreateContext();
    ImGui::GetIO().IniFilename = nullptr;
    ImGui_ImplGlfw_InitForOpenGL(window, true);
    ImGui_ImplOpenGL3_Init("#version 330");
    for (; !glfwWindowShouldClose(window) && frame != frames; ++frame) {
        glfwPollEvents();
        ImGui_ImplOpenGL3_NewFrame();
        ImGui_ImplGlfw_NewFrame();
        ImGui::NewFrame();
        panel(frame, value);
        ImGui::Render();
        int width = 0, height = 0;
        glfwGetFramebufferSize(window, &width, &height);
        glViewport(0, 0, width, height);
        glClearColor(24 / 255.f, 24 / 255.f, 32 / 255.f, 1.f);
        glClear(GL_COLOR_BUFFER_BIT);
        ImGui_ImplOpenGL3_RenderDrawData(ImGui::GetDrawData());
        glfwSwapBuffers(window);
    }
    ImGui_ImplOpenGL3_Shutdown();
    ImGui_ImplGlfw_Shutdown();
    ImGui::DestroyContext();
    glfwDestroyWindow(window);
    glfwTerminate();

#elif defined(APP_IMGUI_RAYLIB)
    SetTraceLogLevel(LOG_WARNING);
    InitWindow(800, 500, "imgui_hello");
    if (!IsWindowReady())
        return 1;
    SetTargetFPS(60);
    rlImGuiSetup(true);
    ImGui::GetIO().IniFilename = nullptr;
    for (; !WindowShouldClose() && frame != frames; ++frame) {
        BeginDrawing();
        ClearBackground(Color{24, 24, 32, 255});
        rlImGuiBegin();
        panel(frame, value);
        rlImGuiEnd();
        EndDrawing();
    }
    rlImGuiShutdown();
    CloseWindow();
#endif

    std::cout << "imgui_hello: " << frame << " frames, ImGui " << IMGUI_VERSION << '\n';
    return 0;
}
