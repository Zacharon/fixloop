# fixloop

A small loop that looks after your services. It checks them, runs the repairs you approved, asks an AI agent when those do not help, proves
that the fix worked, and sends you one message.

Everything it knows lives in Markdown files that people and agents both read and edit.

```mermaid
flowchart LR
  T[Every 10 min] --> D[Check]
  D -- fine, or switched off on purpose --> T
  D -- failed twice --> F[Approved fix]
  F --> V{Same check}
  V -- passes --> R[One message]
  V -- still fails --> A[Agent reads the skill and the logs]
  A -- picks from the approved list --> F2[Run it] --> V2{Same check} --> R
  A -- nothing fits --> R
  R --> L[Lesson added to the skill] --> T
```

## Does the agent really fix things?

`fixloop eval` breaks a small Kubernetes and network lab, hands an agent the ticket, and lets the lab judge the result.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="evals/faults-dark.svg">
  <img src="evals/faults-light.svg" alt="Grid of 24 faults. With the title shown, the agent fixed 24 of 24 with the guide and 23 of 24 without it. With the complaint only, nothing has been run yet.">
</picture>

> **Correction, December 23, 2026.** These results are not a blind test. Until that day the agent also saw each fault's title, and some titles name the
> cause, such as "Windows line endings in web.conf". This page used to present those faults as ones the agent worked out by itself. New runs send the
> complaint alone, and a test keeps it that way. The blind rows stay empty until they have been run.

**What this shows.** Told roughly what is wrong, the agent finds the right place, makes the repair and gets past the lab's own check. Median repair
time was 15 to 38 seconds, at about 5 cents each, with Claude Sonnet. [Every attempt, including the failure](evals/SCOREBOARD.md).

**What it does not show.**

- That the agent can find an unknown cause. That is what the blind rows are for.
- That the guide helps. One fault of difference in 13 is not evidence.
- That it works on real systems. The lab is small, has one fault at a time, and one attempt was made per fault and setting.
- That the agent always checks its work. The one failure: it freed a full disk, and left the web server switched off. That is why the engine, not the
  agent, decides whether something is fixed.

## One skill, one file

```yaml
---
name: web-app
description: Example service in a container.
needs: [internet]                 # causes first: if this is down, web-app is left alone
every: 10                         # minutes
risk: auto                        # auto, ask or report
check: curl -fsS -m 8 -o /dev/null http://127.0.0.1:8000/healthz
fixes:                            # the only commands the agent can choose from
  start: docker start web-app
  restart: docker restart -t 20 web-app
try: [start, restart]             # tried first, without an agent
---
What a new colleague would need to know at 3 in the morning.
```

## What keeps it safe

- **The agent has no shell on your machine.** For a real service it gets masked logs and returns the name of one approved fix. The engine runs it.
- **Edited commands wait.** Anyone, including an agent, can change a skill. Changed commands do not run until `fixloop approve`.
- **It gives up.** A check must fail twice, repairs are limited per service, and agent calls and cost are capped per day.
- **Slow is not broken.** A check that does not answer in time is "unknown", and nothing is touched.
- **Faults written by a model are checked** before they run: lab commands only, no files, no other cluster or namespace.

Limits of that: anyone who can log in as you can also run `fixloop approve`. Masking catches common patterns, not every secret. Logs do go to the AI
provider, so set `risk: report` and `quiet: true` for services where that is not acceptable: then no agent is asked.

## Try it

Needs Linux with systemd, Python 3.12 with PyYAML, and [Claude Code](https://claude.com/claude-code) for the agent part. The lab also needs Docker,
`kubectl` and about 1.4 GB of free memory.

```sh
git clone https://github.com/Zacharon/fixloop && cd fixloop
./fixloop init ~/my-loop      # example skills to edit
./fixloop review              # read what would run
./fixloop approve all
./fixloop run                 # one pass
./fixloop on                  # every 10 minutes; "off" stops it
```

Phone messages go through [ntfy](https://ntfy.sh). Put `{"url": "...", "token_file": "..."}` in `~/.config/fixloop/notify.json`. Without it you get
a desktop message.

To test the agent: `./fixloop eval`, then `./fixloop eval --blind` and `./fixloop eval --blind --no-guide`.

## Where things are

| Folder | What |
|---|---|
| `fixloop` | The engine, one Python file |
| [template/](template/AGENTS.md) | What a new workspace starts with: rules, limits, repair stages, example skills |
| [lab/](lab/README.md) | The lab that breaks on request |
| [evals/](evals/SCOREBOARD.md) | Results |

The folder layout follows the idea of keeping an agent's instructions in small, readable files, one folder for each stage of the work.

## Who made this

Zachary Hatch set the goal, chose the direction and runs it on a home server. AI agents (Claude) wrote the code, the lab and this page.
It has run on one machine, since December 22, 2026.
