---
name: testing-guidelines
description: Read before writing or changing code or tests. Tests come first
metadata:
  type: feedback
  updated: 2026-12-25T00:00:00Z
  covers: []
---

Write a failing test first, then the code that makes it pass. Don't edit an existing test to make new code pass: if the test itself is wrong, say why before changing it.

Before calling work done, run the tests, then check the change the way a user would: real clicks and typing in the running app, not only scripted calls.
