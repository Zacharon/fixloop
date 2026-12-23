---
name: web-app
description: Example service in a container. Copy this folder for each of yours.
needs: [internet]
every: 10
risk: auto
check: curl -fsS -m 8 -o /dev/null http://127.0.0.1:8000/healthz
fixes:
  start: docker start web-app
  restart: docker restart -t 20 web-app
try: [start, restart]
settle: 60
evidence:
  - docker inspect -f '{{json .State}}' web-app
  - docker logs --tail 60 web-app
---

# Web app

Write what a new colleague would need to know at 3 in the morning:

- What it does, and who notices when it is down.
- Failures that happened before, and what really fixed them.
- When a restart does **not** help. Then the agent should pick `none`.
