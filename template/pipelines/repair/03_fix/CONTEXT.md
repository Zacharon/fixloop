---
title: Fix
description: Run approved commands only
type: stage
---

# Fix

The engine first waits `settle` seconds. If the check passes by then, nothing runs and the result is "recovered by itself".

After that it runs commands from the skill's `fixes`, first those in `try`, then the agent's choice. With `risk: ask` or `report`, nothing runs.
