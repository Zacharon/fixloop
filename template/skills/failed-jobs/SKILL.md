---
name: failed-jobs
description: Scheduled jobs of this account that ended in an error.
every: 30
risk: auto
check: '! systemctl --user list-units --failed --plain --no-legend | grep -q .'
fixes:
  rerun: for u in $(systemctl --user list-units --failed --plain --no-legend | awk '{print $1}' | grep -E '^backup'); do systemctl --user reset-failed "$u"; systemctl --user start "$u"; done
  clear: systemctl --user reset-failed
try: [rerun]
settle: 5
evidence:
  - systemctl --user list-units --failed --plain --no-legend
  - for u in $(systemctl --user list-units --failed --plain --no-legend | awk '{print $1}' | head -4); do echo "== $u"; journalctl --user -u "$u" -n 25 --no-pager -o cat; done
---

# Failed scheduled jobs

`rerun` only touches jobs whose name starts with `backup`, because those are safe to run twice. Change the pattern to fit yours.
`clear` hides a failure without fixing it. Pick it only when the log shows a one-time cause such as a shutdown.
