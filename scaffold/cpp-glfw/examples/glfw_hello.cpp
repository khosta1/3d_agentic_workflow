// glfw_hello: proves GLFW opens a window with an OpenGL 3.3 core context and
// that glad loads modern GL: it compiles a shader and draws a triangle.
//
//   glfw_hello              runs until the window is closed or Escape
//   glfw_hello --frames 60  runs 60 frames and exits 0: the smoke check
//
// 3.3 core is asked for because every desktop driver has it (macOS stops at
// 4.1); glad is generated for 4.6, so a project can ask for more.

#include <glad/gl.h> // before GLFW, so GLFW does not include the system GL header
#include <GLFW/glfw3.h>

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

const char* const kVertex = R"(#version 330 core
uniform float u_shift;
const vec2 corners[3] = vec2[](vec2(-0.3, -0.3), vec2(0.3, -0.3), vec2(0.0, 0.35));
void main() { gl_Position = vec4(corners[gl_VertexID] + vec2(u_shift, 0.0), 0.0, 1.0); }
)";
const char* const kFragment = R"(#version 330 core
out vec4 colour;
void main() { colour = vec4(0.90, 0.47, 0.16, 1.0); }
)";

GLuint compile(GLenum type, const char* source)
{
    const GLuint shader = glCreateShader(type);
    glShaderSource(shader, 1, &source, nullptr);
    glCompileShader(shader);
    GLint ok = GL_FALSE;
    glGetShaderiv(shader, GL_COMPILE_STATUS, &ok);
    if (ok != GL_TRUE) {
        char log[512] = {};
        glGetShaderInfoLog(shader, sizeof log, nullptr, log);
        std::cerr << "glfw_hello: shader: " << log << '\n';
    }
    return shader;
}

} // namespace

int main(int argc, char** argv)
{
    const int frames = framesFromArgs(argc, argv);

    glfwSetErrorCallback([](int code, const char* text) {
        std::cerr << "glfw_hello: GLFW error " << code << ": " << text << '\n';
    });
    if (!glfwInit())
        return 1;
    glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3);
    glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 3);
    glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE);
    glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, GLFW_TRUE); // required on macOS
    GLFWwindow* window = glfwCreateWindow(640, 360, "glfw_hello", nullptr, nullptr);
    if (!window) {
        glfwTerminate();
        return 1;
    }
    glfwMakeContextCurrent(window);
    glfwSwapInterval(1);
    if (gladLoadGL(glfwGetProcAddress) == 0) {
        std::cerr << "glfw_hello: glad could not load OpenGL\n";
        glfwTerminate();
        return 1;
    }

    const GLuint program = glCreateProgram();
    const GLuint vs = compile(GL_VERTEX_SHADER, kVertex);
    const GLuint fs = compile(GL_FRAGMENT_SHADER, kFragment);
    glAttachShader(program, vs);
    glAttachShader(program, fs);
    glLinkProgram(program);
    glDeleteShader(vs);
    glDeleteShader(fs);
    GLuint vao = 0;
    glGenVertexArrays(1, &vao); // core profile draws nothing without one
    const GLint shift = glGetUniformLocation(program, "u_shift");

    int frame = 0;
    for (; !glfwWindowShouldClose(window) && frame != frames; ++frame) {
        glfwPollEvents();
        if (glfwGetKey(window, GLFW_KEY_ESCAPE) == GLFW_PRESS)
            glfwSetWindowShouldClose(window, GLFW_TRUE);
        int width = 0, height = 0;
        glfwGetFramebufferSize(window, &width, &height);
        glViewport(0, 0, width, height);
        glClearColor(24 / 255.f, 24 / 255.f, 32 / 255.f, 1.f);
        glClear(GL_COLOR_BUFFER_BIT);
        glUseProgram(program);
        glUniform1f(shift, 0.6f * static_cast<float>(std::sin(glfwGetTime() * 2.0)));
        glBindVertexArray(vao);
        glDrawArrays(GL_TRIANGLES, 0, 3);
        glfwSwapBuffers(window);
    }

    const bool clean = glGetError() == GL_NO_ERROR;
    std::cout << "glfw_hello: " << frame << " frames, GLFW " << glfwGetVersionString()
              << ", OpenGL " << reinterpret_cast<const char*>(glGetString(GL_VERSION))
              << (clean ? "" : ", GL ERROR") << '\n';
    glDeleteVertexArrays(1, &vao);
    glDeleteProgram(program);
    glfwDestroyWindow(window);
    glfwTerminate();
    return clean ? 0 : 1;
}
