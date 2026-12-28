---
title: Repair
description: Five stages from a failed check to a phone message
type: pipeline
---

# Repair

```mermaid
flowchart LR
  T[Every 10 min] --> D[01 detect]
  D -- healthy or parked --> T
  D -- failed twice --> W[03 wait first]
  W -- back by itself --> R
  W -- still broken --> F1[03 standard fix]
  F1 --> V[04 verify]
  V -- healthy --> R[05 report]
  V -- still broken --> A[02 agent diagnoses]
  A -- picks from the menu --> F2[03 agent's fix]
  F2 --> V2[04 verify] --> R
  A -- none --> R
  R --> L[lesson goes into SKILL.md] --> T
```

| Stage | Reads | Writes to the run folder |
| --- | --- | --- |
| [01_detect](01_detect/CONTEXT.md) | The skill | `01_detect.md` |
| [02_diagnose](02_diagnose/CONTEXT.md) | The skill's text and the evidence | `02_diagnose.md` |
| [03_fix](03_fix/CONTEXT.md) | The skill's `fixes` | `03_fix.md` |
| [04_verify](04_verify/CONTEXT.md) | The skill's `check` | `04_verify.md` |
| [05_report](05_report/CONTEXT.md) | All of the above | `05_report.md`, phone message, `## Learned` |
