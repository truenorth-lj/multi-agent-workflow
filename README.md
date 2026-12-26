# Multi-agent workflow

[繁體中文](README.zh-TW.md)

![Three small robots pin notes on a task board while the controller robot calmly drinks coffee](docs/images/banner.en.svg)

When one agent directs several others, they tend to message it all the time. Every message interrupts its work and fills its context. This plugin gives them a shared task board instead: workers write down where they are, and the controller deals with them only when something needs it.

![Without a board, worker messages overwhelm the controller. With a board, it stays calm.](docs/images/compare.en.svg)

## Workflow

![Five steps: you set the goal, the controller splits it, workers build, the board calls when needed, the controller checks and reports](docs/images/steps.en.svg)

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

## Example

You ask for CSV and PDF export plus docs. The controller opens three tasks and starts three workers. A little later the board looks like this (shortened):

![Example board: the CSV task is ready to check, the PDF task asks a question, the docs task is in progress](docs/images/example.en.svg)

The controller handles both items in one go:

1. **csv** is ready. It runs the checks itself, merges the pull request if you allowed that, and closes the task.
2. **pdf** has a question. It answers on the board, and the worker reads the answer and carries on:

   ```console
   $ board ack export pdf --rev 1 --reply "A4. Most of our users are in Europe."
   $ board wait-reply export pdf        # run by the worker
   reply: A4. Most of our users are in Europe.
   ```

3. **docs** is still in progress, so nobody disturbs it.

You hear from the controller when everything is done, or when a decision is really yours.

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
