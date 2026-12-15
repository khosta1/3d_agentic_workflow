---
name: build
description: How to build {{PROJECT_NAME}}, who is allowed to build it, how to read a failure and what "done" may claim. Use whenever a change is about to be called finished, when a build or compile is requested, or when a build fails and the error needs reading.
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

A fresh or broken build folder: `{{CONFIGURE_CMD}}`, then build.

<!-- TEMPLATE: the trap of this project's build, if it has one: what goes wrong
     when the command is bypassed, and the repair. Example: a bare configure
     without the package-manager toolchain file finds no dependencies and the
     error blames the dependency, not the cache. Delete this block when done. -->

## Why building is expected, and why it is not testing

The compiler is the cheapest verifier there is: on a large change it
enumerates what is missing instead of leaving it to be guessed. It proves the
code is well-formed; it proves nothing about behaviour. So no benchmark, probe
program or test written for the occasion without asking first.

## Reading a failure

1. The **first** error, not the last.
2. Quote the actual text, with file and line. Not a paraphrase.

## The report

- **Built clean** — say so, with what was compiled.
- **Built with warnings** — quote them.
- **Failed** — first error verbatim, where, and the intended fix.
- **Not built** — say it explicitly and what stays unverified. Never let "not
  built" read as "built".

Then, before calling it finished: `/core:invariants`.
