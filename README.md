# Multi-agent workflow

[繁體中文](README.zh-TW.md)

**Run many coding agents without them interrupting each other.**

When one agent directs several others, they tend to message it all the time. Every message interrupts its work and fills its context. This plugin gives them a shared task board instead: workers write down where they are, and the controller is woken only when something needs it.

```mermaid
flowchart LR
  U[You] -->|goal| M[Controller agent]
  M -->|open task, start worker| W1[Worker A]
  M --> W2[Worker B]
  W1 -->|post| B[(Board)]
  W2 -->|post| B
  B -->|only when something is pending| M
  M -->|reply, accept| B
```

It is one skill and one Python file. No server, no account, no packages.

## Install

Needs Python 3.9 or later, on macOS or Linux.

**Claude Code**

```sh
claude plugin marketplace add truenorth-lj/multi-agent-workflow
claude plugin install multi-agent-workflow@multi-agent-workflow
```

**Codex**

```sh
codex plugin marketplace add truenorth-lj/multi-agent-workflow
codex plugin add multi-agent-workflow@multi-agent-workflow
```

**Other agents that read `SKILL.md`**: copy `plugins/multi-agent-workflow/skills/multi-agent-workflow` into the agent's skills folder.

## Use

Say what you want, how to tell it is done, and what is off limits:

```text
Use the multi-agent-workflow skill.
Goal: export works for CSV and PDF, and the docs explain both.
Done when: both files download and open with the right content.
Do not: deploy.
```

In Claude Code you can also type `/multi-agent-workflow:multi-agent-workflow` followed by the goal.

The agent you are talking to becomes the controller. It splits the goal, starts the workers, answers their questions, checks the results and reports back. If one agent can do the job, it should say so and skip all this.

To see where things are, ask "show me the board".

## How the board works

| State | Meaning | Wakes the controller |
| --- | --- | --- |
| `working` | in progress | no |
| `blocked` | needs a decision | yes |
| `ready` / `done` | ready to check / finished | yes |
| `failed` | cannot be done | yes |

- **Reports are not lost.** A report stays until the controller marks it handled, even if the worker has moved on. If a worker posts while the controller is deciding, the controller has to look again.
- **Silence is noticed.** Every task has a due time. A worker that goes quiet shows up as overdue.
- **One owner per task.** The first worker to claim a task owns it. A replaced worker that had reported can no longer write to it.
- **Waiting is free.** A small script checks the board, not a model.

Data is plain JSON in `~/.multi-agent-workflow/`, or wherever `BOARD_ROOT` points. The full command list is in the [board reference](plugins/multi-agent-workflow/skills/multi-agent-workflow/references/board.md).

## Platforms

| Platform | Workers | How the controller is woken | Status |
| --- | --- | --- | --- |
| Claude Code | background subagents, or `claude --bg` | automatically, when the check ends | full run tested with subagents; `claude --bg` not tested |
| Codex | built-in subagents | not woken; it stays in its turn and waits | full run tested with `codex exec` |
| T3 Code | separate threads | automatically | the original version is in daily use; this packaged version is not tested there |
| Others | whatever the platform has | depends | not tested |

"Full run" means a small two-worker project: a worker asked a question, the controller answered on the board, both pieces were checked, merged and closed. Tested with Claude Code 2.1.358 and Codex CLI 0.180.0 on macOS.

## Limits

- One computer only. Agents on different machines cannot share a board.
- More agents use more tokens. It pays off when pieces of work can really run side by side.
- Names on the board prevent mistakes. They are not a security control, and workers have whatever permissions your agent platform gives them.
- No Windows support: the board uses POSIX file locks.

## Develop

```sh
./tests/run.sh
claude plugin validate . --strict
```

## License

[MIT](LICENSE)
