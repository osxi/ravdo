<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/ravi-dark.png">
    <img src="docs/assets/ravi.png" width="192" height="192" title="Ravi" alt="Ravi, the ravdo mascot: a pixel-art crow cawing, with a git fork drawn on its wing">
  </picture>
</p>

<h1 align="center">ravdo</h1>

<p align="center"><strong>Run your coding agents like an engineering team.</strong></p>

<p align="center">
  <a href="https://github.com/osxi/ravdo/actions/workflows/ci.yml"><img src="https://github.com/osxi/ravdo/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
  <a href="framework/CHANGELOG.md"><img src="https://img.shields.io/github/v/tag/osxi/ravdo?sort=semver&amp;label=version" alt="Version"></a>
</p>

---

With ravdo, Claude Code and Codex work from written tasks that live in your repo. Each worker takes
one task in its own git worktree, and its branch merges only after a review and a passing check. You
approve every round before it starts.

ravdo is built with ravdo. Its board of more than 300 tasks, its [decisions](docs/records/README.md)
and its change records are all in this repo.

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

Several agents working at once can edit the same files, drift from what you asked, and each report
that all tests pass. Engineering teams handle this with tickets, branches, review and a shared set
of checks. ravdo has your agents work the same way, and keeps the tasks, decisions and results in
git.

## What you get

- A task board in your repo. Each task states its scope and how to tell when it is done.
- One command, `check`, for your lint, your tests and ravdo's own checks. Workers, the coordinator
  and CI can all run it.
- Decisions, handoffs and lessons saved as files, so a new session can pick up where the last one
  stopped. Handoffs stay on your machine; the rest is in git.
- Presets for Python, Node, Rails, Rust, Go and Godot 4. For anything else, set your own commands.

## Quickstart

You need Linux or macOS, Python 3.11+, git, and Claude Code or Codex. The default board also needs a
working Node.js: if `npx --version` fails, the board starts empty. With asdf, set a default Node.js
version first.

The sandbox for Claude workers runs only on Linux. On macOS `worker launch` refuses to start them
until you set `sandbox = "off"` under `[worker]` in `ravdo.toml`. They then run with your
permissions: no OS sandbox limits which files they change or what they reach on the network. The
permission rules that remain have gaps ([the worker sandbox](docs/guide.md#the-worker-sandbox)).

Clone ravdo once, then install it into a new or existing project:

```sh
git clone --depth 1 --branch v0.6.0 https://github.com/osxi/ravdo.git ravdo
ravdo/framework/ravdo init my-project --yes
cd my-project
.ravdo/ravdo doctor
```

`init` fetches that release once and commits its version and checksum, not its files. To commit
the files, or to install without a network, add `--framework committed`
([the difference](docs/guide.md#keep-ravdos-files-out-of-git)).

> **v0.6.0** still commits ravdo's files and does not know `--framework`. For the same result, run
> `.ravdo/ravdo framework pin` after `init`. From v0.7.0 on, `init` pins.

`doctor` should end with `doctor: clean`. Inside the project the command is always `.ravdo/ravdo`;
it is not on your `PATH`.

Now open your agent in the project and say **"run the kickoff"**. It interviews you in short rounds,
drafts the vision and the stack decision, and fills the board with small tasks for you to accept.

After that, `.ravdo/ravdo ready` lists real work, and `.ravdo/ravdo check` runs your lint and tests
plus ravdo's checks:

![Terminal: ravdo ready lists three tasks in a demo project, then ravdo check passes](docs/assets/demo.svg)

## Your first wave

A wave is one round of parallel work. Workers run in the background, so your agent and git are all
you need. To see them side by side, install [Herdr](https://herdr.dev), an app for running coding
agents, open your project in it and start your agent there; ravdo then [uses
it](docs/guide.md#with-or-without-herdr). Codex workers also need [one
setting](docs/guide.md#codex-workers).

**Approve.** Tell your agent "run a wave". It becomes the coordinator, picks tasks that do not
overlap, and waits for your yes on a table like this:

| Slice | Tier | Model | Effort | Provider | Evidence | Open questions |
| ----- | ---- | ----- | ------ | -------- | -------- | -------------- |
| AC-2 Save notes | cheap | haiku | low | claude | no history: guideline pick | none |
| AC-3 Add commands | standard | sonnet | medium | claude | no history: guideline pick | none |
| AC-4 CI | cheap | haiku | low | claude | no history: guideline pick | none |

**Work.** Each worker reads its task, writes a failing test, makes it pass and runs `check`. It
leaves a handoff that says what it did and what it could not verify. If a worker does not start, it
is probably waiting at a trust prompt; see [the fix](docs/guide.md#a-worker-did-not-start).

**Merge.** The coordinator reads each handoff and diff, then takes one task at a time: it merges it in
a temporary worktree and runs the full check there. Your main branch moves only when that passes, and
ravdo pushes nothing unless you turn that on. It does not open pull requests, so it does not fit a
project whose main branch accepts nothing else.

> **Workers are sandboxed on Linux; you are not.** The checks you run on a worker's branch run its
> code with your permissions. Read [SECURITY.md](SECURITY.md) before your first wave.

## Learn more

- [Guide](docs/guide.md): installing, waves, upgrades, troubleshooting and the FAQ
- [Vision](docs/product/vision.md): what ravdo is for, and what it will not do
- [Process docs](framework/docs/process): the playbooks your agents follow
- [Plugins](framework/docs/process/plugins.md): swap the board, check runner or worker launcher
- [Contributing](CONTRIBUTING.md): report a bug, or work on ravdo itself

## Status and license

ravdo (Reusable Agent Verification & Development Orchestration) is pre-1.0, so expect changes
between releases. Pin a release, and read the [changelog](framework/CHANGELOG.md) before you
[upgrade](docs/guide.md#upgrade).

MIT licensed. See [LICENSE](LICENSE) and [CREDITS](CREDITS.md).
