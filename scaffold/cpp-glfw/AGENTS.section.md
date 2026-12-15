## GLFW + OpenGL (window library)

- **GLFW 3.5.1** + **glad** (OpenGL 4.6 core, generated in `third_party/glad/`,
  never edited). Link `dep::glfw`; proof: `glfw_hello --frames 60` exits 0.
  `<glad/gl.h>` before GLFW, `gladLoadGL(glfwGetProcAddress)` before any GL call.
  **Read `docs/libs/glfw.md` before writing GL code.**
