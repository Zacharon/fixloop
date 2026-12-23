---
name: backup-age
description: The newest backup is less than 30 hours old.
every: 60
risk: auto
check: find ~/backups -name '*.tar.zst' -mmin -1800 | grep -q .
fixes:
  run-now: systemctl --user start backup.service
try: [run-now]
settle: 10
evidence:
  - systemctl --user status backup.service --no-pager -n 25
  - df -h ~
---

# Backup age

A full disk is the usual cause. If so, pick `none` and name the biggest folder. Never delete old backups to make room.
