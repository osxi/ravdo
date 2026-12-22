# ravdo

[![CI](https://github.com/osxi/ravdo/actions/workflows/ci.yml/badge.svg)](https://github.com/osxi/ravdo/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/github/license/osxi/ravdo)](LICENSE)
[![Version](https://img.shields.io/github/v/tag/osxi/ravdo?sort=semver&label=version)](framework/CHANGELOG.md)

**Run several coding agents at once, and still know what they did.**

You already use Claude Code or Codex. ravdo gives them a shared way of working that lives in your
repo: tasks as contracts, one worktree per worker, one check that decides what is done, and your yes
before anything starts.

```mermaid
flowchart LR
    T[Task<br/>the contract] --> A{Approval table<br/>you say yes}
    A --> W1[Worker 1<br/>own worktree]
    A --> W2[Worker 2<br/>own worktree]
    A --> W3[Worker 3<br/>own worktree]
    W1 --> C[Review<br/>and check]
    W2 --> C
    W3 --> C
    C -->|one at a time| M[Merge]
```

## Why

One agent is easy to follow. Three are not. They edit the same files, drift from what you asked, and
each says "all tests pass" in its own window. Close the terminal and the plan is gone.

ravdo treats this as a teamwork problem. A small engineering team would write the task down, split
the work, review it and run the same checks every time. ravdo has your agents do that, and keeps
the evidence in git.

## What you get

- **Tasks that are contracts.** Scope and acceptance criteria live on a board in your repo, not in
  a chat window.
- **Parallel workers.** Each gets its own git worktree, its own branch and one task.
- **One gate.** `check` runs your lint and tests plus ravdo's own checks. Workers and the
  coordinator run the same command, and CI can too.
- **You stay in charge.** You approve the model, effort and cost tier of every worker, and nothing
  is pushed unless you turn that on.
- **A memory.** Decisions, handoffs and lessons are files, so a new session picks up where the last
  one stopped.
- **Presets for your stack.** Python, Node, Rails, Rust, Go and Godot 4, or bring your own commands.

![Terminal: ravdo ready lists three tasks in a demo project, then ravdo check passes](docs/assets/demo.svg)

## Quickstart

You need Python 3.11+, git, and Claude Code or Codex. The default board also needs Node.js.

Clone ravdo once, then install it into a new or existing project:

```sh
git clone https://github.com/osxi/ravdo.git ravdo
ravdo/framework/ravdo init my-project --yes
cd my-project
.ravdo/ravdo doctor
```

`doctor` should end with `doctor: clean`. From now on, type `.ravdo/ravdo` inside the project: ravdo
is not on your `PATH`.

Now open your agent in the project and say **"run the kickoff"**. It interviews you in short rounds,
drafts the vision and the stack decision, and fills the board with small tasks. You answer and
accept.

When it is done, `.ravdo/ravdo ready` lists real work:

```text
  AC-2  high   core           [CORE-001] Save notes to a JSON file
  AC-3  high   cli            [CLI-001] Add the list and add commands
  AC-4  medium core           [EN-002] Run check in CI
3 ready, 0 in progress, 1/4 done
```

## Your first wave

A wave is one round of parallel work. It needs [Herdr](docs/guide.md#what-you-need), the terminal
multiplexer the workers run in. Herdr is required for now; a headless launcher follows.

**Approve.** Tell your agent "run a wave". It becomes the coordinator, picks tasks that do not
overlap, and shows you a table. Nothing starts until you say yes.

| Slice | Tier | Model | Effort | Provider | Evidence | Open questions |
| ----- | ---- | ----- | ------ | -------- | -------- | -------------- |
| AC-2 Save notes | cheap | haiku | low | claude | no history: guideline pick | none |
| AC-3 Add commands | standard | sonnet | medium | claude | no history: guideline pick | none |
| AC-4 CI | cheap | haiku | low | claude | no history: guideline pick | none |

**Work.** Each worker reads its task, writes a failing test first, makes it pass, and leaves a
handoff that says what it did and what it could not verify. Before handing off, it runs `check`,
which ends like this:

```text
== 2 job(s), at most 4 at once (logs in reports/check)
ok      lint (0s)
ok      test (0s)
All checks passed. (1s)
```

**Merge.** The coordinator reads each handoff and diff, merges one task at a time and runs the full
check on each. Then it records what was learned, and you pick the next wave.

> **Workers run with your permissions.** Rules narrow what they do, but ravdo does not enforce an
> operating-system sandbox today. Read [SECURITY.md](SECURITY.md) before your first wave.

## Learn more

- [Guide](docs/guide.md): install details, waves, upgrades, known limitations and the FAQ
- [Vision](docs/product/vision.md): what ravdo is for, and what it will not do
- [Process docs](framework/docs/process): the playbooks your agents follow
- [Plugins](framework/docs/process/plugins.md): swap the board, check runner or worker launcher
- [Contributing](CONTRIBUTING.md): work on ravdo itself, which is built with ravdo

## Status and license

ravdo (Reusable Agent Verification & Development Orchestration) is pre-1.0 and develops itself: its
own board, decisions and waves are in this repo. Pin a release, and read the
[changelog](framework/CHANGELOG.md) before you [upgrade](docs/guide.md#upgrade).

MIT licensed. See [LICENSE](LICENSE) and [CREDITS](CREDITS.md).
