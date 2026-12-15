---
name: build
description: How to build {{PROJECT_NAME}}, who is allowed to build it, which preset proves what, how to read a failure and what "done" may claim. Use whenever a change is about to be called finished, when a build or compile is requested, or when a build fails and the error needs reading.
---

# Building {{PROJECT_NAME}}

## Who builds

Set at bootstrap: **{{BUILDER}}**.
- `agent`: build after every change that touches code, and report the result.
- `user`: **do not run the build** (something such as live coding holds the
  binary, and a background build collides with it). Say the change is
  unbuilt, and what is unverified because of it.

<!-- TEMPLATE: if the reason is specific to this project, write it in one line
     here, then delete this block. -->

## The command

```
{{BUILD_CMD}}
```

A fresh or broken build folder: `{{CONFIGURE_CMD}}`, then build. Executables
land in `build/<preset>/bin/`; tests: `ctest --preset debug`.

<!-- TEMPLATE: the trap of this project's build, if it has one: what goes wrong
     when the command is bypassed, and the repair. Delete this block when done. -->

## Which preset proves what

Each preset is a build folder of its own (`build/<preset>/`): switching costs
nothing after the first configure.

| preset | build it when | it proves |
|---|---|---|
| `debug` | every change | it compiles, links, and runs under a debugger |
| `asan` | ownership, lifetimes, raw buffers or indices changed | no memory error (anywhere) or undefined behaviour (in our code) **on the paths that ran** |
| `release` | before calling a change to optimised code done | it builds with LTO; warnings that only appear when optimised |
| `profile` | any claim about speed | the timings: release code with symbols and frame pointers |
| `release-native` | only when asked | nothing to ship: it may not run on another CPU |

A sanitizer finds only what runs: an `asan` build that was not run with the
changed code exercised proves nothing.

## Why building is expected, and why it is not testing

The compiler is the cheapest verifier there is: on a large change it
enumerates what is missing instead of leaving it to be guessed. It proves the
code is well-formed; it proves nothing about behaviour. So no benchmark, probe
program or test written for the occasion without asking first.

## Reading a failure

1. The **first** error, not the last.
2. Quote the actual text, with file and line. Not a paraphrase.
3. A configure error naming a library is usually the network (first download)
   or missing system packages: the library's section in AGENTS.md lists them.
4. `asan` failing at link with `cannot find ...libasan...` (or `libubsan`):
   the compiler's sanitizer runtime is not installed (Fedora / RHEL family:
   `libasan libubsan`; Debian and Ubuntu ship it with gcc). Not a code error.
5. `asan` exiting 1 with `detected memory leaks`: read the stacks. A leak
   ending in our code is a bug to fix. One ending only in a system library
   (not ours) may go in `cmake/lsan_suppressions.cpp`, dated, with how it was
   found: say so in the report, never add it silently.

## The report

- **Built clean**: say so, with the preset and what was compiled.
- **Built with warnings**: quote them.
- **Failed**: first error verbatim, where, and the intended fix.
- **Not built**: say it explicitly and what stays unverified. Never let "not
  built" read as "built".

Then, before calling it finished: `/core:invariants`.
