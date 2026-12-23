# My repair loop

A fixloop workspace: it checks what is listed in `skills/`, fixes what it may, asks an agent when stuck, and tells the phone.

| Task | Where |
| --- | --- |
| Rules that always apply | [_shared/rules.md](_shared/rules.md) |
| Limits: tries, agent calls, cost | [_shared/limits.yaml](_shared/limits.yaml) |
| Add or change a check | [skills/CONTEXT.md](skills/CONTEXT.md) |
| How a repair runs | [pipelines/repair/CONTEXT.md](pipelines/repair/CONTEXT.md) |
| What happened | `runs/<time>-<skill>/`, or `fixloop log` |

After any edit run `fixloop review`. Leave `fixloop approve` to the owner unless they told
you to do it. Never put addresses, tokens or host names in this repo: they live in `~/.config/fixloop/notify.json`.
