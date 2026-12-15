// sfml_hello: proves SFML links, opens a window, draws and plays nothing.
//
//   sfml_hello              runs until the window is closed or Escape
//   sfml_hello --frames 60  runs 60 frames (one second) and exits 0: the smoke check
//
// SFML 3, not 2: events are std::optional and read with is<>/getIf<>,
// vectors are brace-initialised ({w, h}). Most examples online are SFML 2.

#include <SFML/Audio.hpp>
#include <SFML/Graphics.hpp>

#include <charconv>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <optional>
#include <string_view>
#include <vector>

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

    // Audio is linked and used without opening a device, so the check also
    // passes on a machine with no sound card.
    const std::vector<std::int16_t> silence(441, 0);
    sf::SoundBuffer buffer;
    if (!buffer.loadFromSamples(silence.data(), silence.size(), 1, 44100,
                                {sf::SoundChannel::Mono})) {
        std::cerr << "sfml_hello: audio buffer failed\n";
        return 1;
    }

    sf::RenderWindow window(sf::VideoMode({640u, 360u}), "sfml_hello");
    window.setFramerateLimit(60);

    sf::CircleShape dot(40.f);
    dot.setOrigin({40.f, 40.f});
    dot.setFillColor(sf::Color(230, 120, 40));
    const sf::Clock clock;

    int frame = 0;
    for (; window.isOpen() && frame != frames; ++frame) {
        while (const std::optional event = window.pollEvent()) {
            if (event->is<sf::Event::Closed>())
                window.close();
            else if (const auto* key = event->getIf<sf::Event::KeyPressed>();
                     key && key->scancode == sf::Keyboard::Scancode::Escape)
                window.close();
        }
        const float t = clock.getElapsedTime().asSeconds();
        dot.setPosition({320.f + 200.f * std::sin(t * 2.f), 180.f});
        window.clear(sf::Color(24, 24, 32));
        window.draw(dot);
        window.display();
    }

    std::cout << "sfml_hello: " << frame << " frames, SFML " << SFML_VERSION_MAJOR << '.'
              << SFML_VERSION_MINOR << '.' << SFML_VERSION_PATCH << '\n';
    return 0;
}
