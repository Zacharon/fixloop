---
name: internet
description: Can the laptop reach the internet at all?
every: 10
risk: report
quiet: true
check: ping -c1 -W3 1.1.1.1 || ping -c1 -W3 9.9.9.9
fixes: {}
---

# Internet

The root of the graph. When this fails, everything that needs it shows "blocked" and is left alone. It is quiet because
an alert could not leave the house anyway.
