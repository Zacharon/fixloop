---
title: Skills
description: One folder per thing worth watching
type: shelf
---

# Skills

A skill is one `SKILL.md`. The top block is what the engine runs. The text below it is what an agent reads when the standard fix fails.

| Field | Meaning |
| --- | --- |
| `check` | A command. Exit 0 means healthy. |
| `every` | Minutes between checks |
| `needs` | Skills that must be healthy first. This draws the graph. |
| `parked` | Optional. Exit 0 means switched off on purpose. |
| `fixes` | Named commands. This is the full menu for the agent. |
| `try` | Fixes to run first, in order, without an agent |
| `risk` | `auto`: fix it. `ask`: diagnose, then wait for a person. `report`: only tell. |
| `evidence` | Commands whose output the agent gets |
| `quiet` | `true` shows it on the board without a phone message |

**To add one:** copy a folder, change it, then run `fixloop review`, `fixloop approve NAME` and `fixloop run NAME`.
Or tell an agent: "add a fixloop skill that watches X".

`## Learned` at the end of a skill is written by the agent after a repair. Edit or delete it freely.
