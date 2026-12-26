---
name: feedback-ranges
description: Read before reporting any measured result (accuracy, cost, latency, profit) in a message, a memory or a doc
metadata:
  type: feedback
  updated: 2026-12-25T00:00:00Z
  covers: []
---

Every number that is not exact comes with its range, formatted so it reads at a glance. The range must come from a stated reason, never a guess.

**Why:** single numbers like "92% accurate" read as more certain than they are.

**How to apply:**
- Noise: the 90% range over 2,000 bootstrap resamples of the independent unit (items, or the group that moves together, such as a day or a page). Say "90% range" and the count.
- Cost: give both ends when it depends on input size or on a price that may change, and name the price's source and date.
- Write it as "accuracy 91% (90% range 87 to 94, 300 items)".
- Exact things (a count, a setting, a date) need no range.
