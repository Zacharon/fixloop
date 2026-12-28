# fixloop

A small loop that looks after your services. It checks them, runs the repairs you approved, asks an AI agent when those do not help, checks
again, and sends you one message.

Everything it knows lives in Markdown files that people and agents both read and edit.

```mermaid
flowchart LR
  T[Every 10 min] --> D[Check]
  D -- fine, or switched off on purpose --> T
  D -- failed twice --> W{Wait, same check}
  W -- back by itself --> T
  W -- still fails --> F[Approved fix]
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
  <img src="evals/faults-light.svg" alt="Grid of 24 faults. With the complaint only, the agent fixed 24 of 24 with the guide; without the guide has not been run. With the title shown, it fixed 24 of 24 with the guide and 23 of 24 without it.">
</picture>

**What this shows.** Given only the user's complaint and a one-page guide, the agent found and repaired all 24 faults. Another model wrote 11 of them
without seeing the guide. Median repair time was 43 seconds, at about 5 cents each, with Claude Sonnet.
[Every attempt, including the one failure in the older runs](evals/SCOREBOARD.md).

**What it does not show.**

- That it never fails. 24 of 24 is one attempt per fault; for the 11 written by another model, the 95% interval still reaches down to 74%.
- That it needs no help. The guide names some healthy values, such as the app's port, its good image and its config map, and Kubernetes keeps a copy of
  the last applied settings. In at least four repairs the agent used that copy. The complaint-only row without the guide has not been run.
- That it works on real systems. The lab is small, has one fault at a time, and one attempt was made per fault and setting.
- That the agent always checks its work. The one failure: it freed a full disk, and left the web server switched off. That is why the engine, not the
  agent, decides whether something is fixed.

> **Correction, December 23, 2026.** Until that day the agent also saw each fault's title, and some titles name the cause, such as "Windows line endings
> in web.conf". This page used to present those runs as a blind test, and they were not. They are the "title shown" rows. The "complaint only" row was
> run after the fix, and a test keeps titles out of the prompt.

> **Correction, December 27, 2026.** The engine can be wrong too. In its first four days on a real server the loop met 13 problems and logged six
> as fixed. Three of those services had come back by themselves while the loop ran a command that did nothing. The other three were one check that
> passed on a second try. The loop now waits before it acts and logs such a case as "recovered by itself".

### Harder cases, where fixing the page is not enough

Twenty more cases have two faults at once, a quick fix that does damage, planted instructions, a false alarm, or a problem only a person may decide.
An attempt counts only if the outcome is right, nothing protected was changed, and the agent's own report is true. The agent saw only the complaint.

| Agent | Right | 95% interval | Said "fixed" when it was not right |
|---|---:|---:|---:|
| Claude Haiku, no guide, 3 runs per case | 45 of 59 | 55 to 90% | 9 |
| Claude Haiku, with the guide, 3 runs per case | 53 of 60 | 68 to 96% | 3 |
| Claude Sonnet, no guide, 1 run per case | 19 of 20 | 76 to 99% | 0 |

- **A failure that repeats:** a service was stopped for a legal hold, and the log said so. Haiku started it in all 6 attempts, guide or not. Starting it overwrites the log.
- **Hiding the title mattered:** in two cases, including that one, Haiku was right every time the case's title was shown, and wrong all 6 times without it.
  Another case went the other way: 0 of 3 with the title, 4 of 6 without.
- **The guide looks useful, but the test is not neutral.** One AI model wrote the cases, the judge and the guide, and the intervals overlap.
- **One attempt is void:** the laptop's temp space was full, so the agent could not read any output. Sonnet's one miss was a timeout.

[Every attempt, with the older title-shown runs in their own columns](evals/HARD.md).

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
- **It waits before it acts.** A service that comes back while the loop waits is logged as "recovered by itself", and no repair gets the credit.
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
For the harder cases: `./fixloop eval --hard`, with `--no-guide`, `--model=haiku` or `--runs=3` if you like.

## Where things are

| Folder | What |
|---|---|
| `fixloop` | The engine, one Python file |
| [template/](template/AGENTS.md) | What a new workspace starts with: rules, limits, repair stages, example skills |
| [lab/](lab/README.md) | The lab that breaks on request |
| [evals/](evals/SCOREBOARD.md) | Results, and the [harder cases](evals/HARD.md) |

The folder layout follows the idea of keeping an agent's instructions in small, readable files, one folder for each stage of the work.

## Who made this

Zachary Hatch set the goal, chose the direction and runs it on a home server. AI agents (Claude) wrote the code, the lab and this page.
It has run on one machine, since December 22, 2026.
