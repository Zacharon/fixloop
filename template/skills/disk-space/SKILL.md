---
name: disk-space
description: The disk has at least 10 percent free.
every: 60
risk: ask
check: '[ $(df --output=pcent / | tail -1 | tr -dc 0-9) -lt 90 ]'
fixes:
  drop-unused-images: docker image prune -f
evidence:
  - df -h /
  - docker system df
  - du -xh --max-depth=1 ~ 2>/dev/null | sort -rh | head -12
---

# Disk space

Risk is `ask`: deleting is never automatic. Name the largest thing that is safe to remove and give the command.
Never suggest volumes, backups or anything a project owns.
