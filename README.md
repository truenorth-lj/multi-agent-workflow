# Multi-agent workflow

[繁體中文](README.zh-TW.md)

![Three small robots pin notes on a task board while the controller robot calmly drinks coffee](docs/images/banner.en.svg)

When one agent directs several others, they tend to message it all the time. Every message interrupts its work and fills its context. This plugin gives them a shared task board instead: workers write down where they are, and the controller deals with them only when something needs it.

![Without a board, worker messages overwhelm the controller. With a board, it stays calm.](docs/images/compare.en.svg)

## Why we built this

We ran a real software project this way for about nine days in December 2026: one controller, many long-running agents, and a habit of messaging each other. Then we went through the session logs.

| What we counted | Result |
| --- | --- |
| Messages that landed in agent sessions | 11,199, not counting each worker's first brief |
| Sent by one agent to another | 3,495, about 31% |
| Typed by the human | 963, about 9% |
| Agent-to-agent messages that needed attention right away | 50–56% of a sample of 240 |
| Could have waited, or need not have been sent | 44–50% of the same sample |
| Estimated cost of the turns that agent messages started | about 26% of the total |
| Times a session filled up and had to be compacted | 305 |

The text of a message is short. The expensive part is what it sets off: the agent stops, reads its whole context again, decides, and often answers, which interrupts someone else.

So we stopped sending "still working" and "got it". State goes on a board, and only a question, a result or a missed deadline wakes the controller.

These are numbers from **before** the board, from one project. Cost is estimated from token counts and relative prices, and some of those turns did useful work, so 26% is not what you would save. We do not have a fair after comparison yet, and will add it here when we do.

## Why not just use native subagents?

For short jobs, you should. If you need one answer within minutes, a native subagent is simpler and better.

This plugin does not replace them either. On Claude Code and Codex the workers **are** native subagents. What it replaces is how they report. With several of them working for a long time, relying on native reporting alone causes these problems:

| Problem | Native subagents alone | With the board |
| --- | --- | --- |
| **Results pile up in the controller** | Each result returns to the main conversation. [Claude Code's docs](https://code.claude.com/docs/en/sub-agents) warn that many detailed results can use a lot of context | A short row: state, link, question. Details stay in a file until needed |
| **Questions have no fixed place** | A worker guesses, stops early, or sends a message that competes with everything else | `blocked` with the question. It stays until answered, and the worker waits for the reply |
| **Silence looks like progress** | We found no due time for subagents in either platform's docs. A stuck worker is easy to miss | Every task has a due time and shows up as overdue |
| **The plan lives in one conversation** | Who does what, and what was decided, is in the controller's context. Compaction or a new session can lose it | It is on disk. A new controller can take over the board |
| **Two workers on one task** | If you replace a worker you thought was dead, both may report | One owner. Once a worker that has reported is replaced, its reports are refused |
| **Every platform differs** | Different tools, limits and messages | The same board and rules everywhere |

**What it does not fix**

- Workers that edit the same files still conflict. Give each its own worktree; the skill tells the controller to.
- Workers that are native subagents still belong to their session. If it ends, the board remembers the tasks, but new workers must be started.
- On Claude Code, a subagent that ends still wakes the controller once. The skill keeps that message to one line.
- It does not save tokens by itself. More agents cost more.

**Claude Code agent teams** are the closest native feature: they have a shared task list and messages between agents. They are [experimental and off by default](https://code.claude.com/docs/en/agent-teams), and work only in Claude Code. If they fit your work, use them. This plugin adds due times, reports that stay until handled, takeover by a new session, and the same method in Codex.

Based on the official docs as of December 2026. These features change quickly; please open an issue if something is out of date.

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

**OpenClaw**

Download this repo and copy `skills/multi-agent-workflow` into the `skills` folder of your OpenClaw workspace.

**Hermes Agent**

```sh
hermes skills install truenorth-lj/multi-agent-workflow/skills/multi-agent-workflow
```

**Gemini CLI**

```sh
gemini extensions install https://github.com/truenorth-lj/multi-agent-workflow
```

**Cursor and other agents that read `SKILL.md`**

```sh
npx skills add truenorth-lj/multi-agent-workflow
```

Or copy `skills/multi-agent-workflow` into the agent's skills folder.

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

Data is plain JSON in `~/.multi-agent-workflow/`, or wherever `BOARD_ROOT` points. The full command list is in the [board reference](skills/multi-agent-workflow/references/board.md).

## Platforms

| Platform | Workers | How the controller is woken | Status |
| --- | --- | --- | --- |
| Claude Code | background subagents, or `claude --bg` | automatically, when the check ends | full run tested with subagents; `claude --bg` not tested |
| Codex | built-in subagents | not woken; it stays in its turn and waits | full run tested with `codex exec` |
| T3 Code | separate threads | automatically | the original version is in daily use; this packaged version is not tested there |
| OpenClaw | `sessions_spawn` | by an event, when the check ends | written from its docs; no full run yet |
| Hermes Agent | `delegate_task` | by a notification, when the check ends | written from its docs; no full run yet |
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
