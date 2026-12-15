<!-- covers: {{CODE_DIR}}/** -->

# Architecture

A map of the whole system: what the pieces are, which way the data flows, and
which rules everything obeys. Written to be read before touching anything.

Where a claim is a design rule rather than a description, it is marked
**RULE**. Where something is stated here but not built, it says so.

<!-- TEMPLATE: write sections 1-4 as the design settles, not ahead of it. A
     section that describes code which does not exist yet says so in its first
     sentence. Delete this block when section 1 is written. -->

---

## 1. What this is

## 2. The pieces

## 3. The joins

Where two pieces meet: what crosses, in which direction, in what form. This is
the part that goes wrong, so it is the part worth writing.

## 4. Data flow

---

## 5. Layers

Which part may import which. The block below is read by `arch_check.py`
(when the core plugin has it), which compares it with the real
imports; the prose around it says *why*.

Grammar: one layer per line, `name:  <paths, comma-separated>  may import:
<layers, or (nothing)>`; then any number of `forbid: <layer> -> <module, …>`
lines. Lines starting with `#` are comments.

<!-- layers
# core:  {{CODE_DIR}}/core/**     may import: (nothing)
# ui:    {{CODE_DIR}}/ui/**       may import: core
# forbid: core -> PySide6
-->

---

## 6. The invariants, in one place

Everything above, as the list every change is checked against
(`/core:invariants`). Short on purpose, so it can be read in full every time.
Each entry is here because breaking it once cost a day.

1. (none yet)

---

## 7. Where the seams are

What is not checked yet, and what it blocks. Dated: As of **{{DATE}}**.
