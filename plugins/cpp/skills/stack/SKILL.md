---
name: stack
description: Choose a C++ project's libraries from its context - which window library (SFML, SDL3, GLFW, raylib) and which add-ons (ImGui, Tracy) - and propose the exact /add-module line. Use when a C++ project is new and has no window library yet, when the user asks which library to use, wants to switch library, or describes a game, tool or app and asks how to start it.
---

A window library owns the main loop, the events and the drawing context, so a
project has **exactly one** (the modules are one group; bootstrap refuses two).
Choosing it is a decision: make it from the context, write it down, and let the
user say yes. **Never add a module yourself**: end with the line to run.

## 1. Read the context first

`AGENTS.md`, `docs/decisions.md`, the roadmap, and code or reference code the
project builds on (`reference/`, an older project). Then the questions, in **one**
message, with what the context already answers filled in:

1. **2D or 3D**, and for 3D: a renderer of its own or just meshes on screen?
2. **Prototype or something to ship and maintain** for years?
3. **Platforms**: Windows and Linux only, or also macOS, web, mobile, consoles?
4. **Code it must live with**: existing code on one library wins unless it is
   the problem (porting is a project of its own).
5. **Debug UI and profiling**: almost always yes for a game or a tool.

## 2. The table

| the project | window module | why |
|---|---|---|
| 2D game or tool in C++, sprites, text, sound | `cpp-sfml` | One C++ library for window, 2D drawing, text and audio; the shortest road to a 2D game in idiomatic C++. 2D only in practice. |
| 2D or 3D, many platforms, gamepads, a modern GPU API | `cpp-sdl3` | The widest platform reach; `SDL_Renderer` for 2D and SDL_GPU (Vulkan, D3D12, Metal) for 3D, audio and input included. More to write than SFML for 2D. |
| A renderer of its own on OpenGL | `cpp-glfw` | Window, input and a GL context, nothing more; glad loads GL 4.6. All drawing is the project's code. |
| A prototype or jam: something on screen today | `cpp-raylib` | A small C API that draws, plays sound and loads models in a few lines. Least control over the frame; outgrown by large projects. |

| add-on | when |
|---|---|
| `cpp-imgui` | debug panels, tuning sliders, editors: any game or tool. Backend follows the window module. |
| `cpp-tracy` | anything whose speed matters: zones cost nothing outside the `profile` preset. The `perf` skill uses it. |

Ties go to what the team already knows, then to the smaller library.

## 3. Propose, then stop

Say the choice and its reason in two lines, against the questions, then:

```
/add-module cpp-sfml,cpp-imgui,cpp-tracy
```

Record it with `/core:decide` once the user agrees. **Switching** window
library later: `/remove-module` the old one, then `/add-module` the new one;
the code that uses the old API is the project's to port.
