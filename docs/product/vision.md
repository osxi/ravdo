# Vision

This is the design intent. The current plan is on the board (`.ravdo/ravdo backlog board`).

## Purpose
ravdo (Reusable Agent Verification & Development Orchestration) is for building software with AI
coding agents the way a small engineering team would. Each task on the backlog is a contract, and
every change has to pass the same `check` command. A coordinator hands slices to workers, and a
person approves the plan, the cost and anything that is a matter of taste. Decisions, changes and
lessons are written down as they happen. It works for games, CLIs, web apps and libraries.

## Users and their jobs
- **A person starting or inheriting a project** who wants an agent-ready repo in one command: an
  empty directory, a fresh `git init`, or an existing codebase.
- **A person running agents day to day** who wants to fill a backlog, run waves of work with
  Claude or Codex workers, and keep a green main. Workers run in Herdr panes or, without Herdr, as
  background processes.
- **A person with several projects** who wants framework fixes and process lessons to reach all of
  them, and model/effort choices that improve with evidence instead of habit.

## Pillars
1. **The task is the contract.** Scope, acceptance criteria and verification live on the board,
   not in anyone's head or context window.
2. **One gate.** `check` is the only definition of green; workers, the coordinator and CI run the
   same command.
3. **State lives in files, not in a chat.** All of it survives a `/clear` or a crashed agent. The
   board with its claims, the records and the lessons are in git, so once pushed they reach a new
   machine too. Handoffs (`reports/`) and telemetry (`telemetry/`) are ignored by git and stay on the
   machine that made them.
4. **Humans decide the human things.** Cost, scope, release and anything about feel or taste go
   through an explicit table, gate or `needs-decision` task.
5. **Framework and project stay separate.** ravdo owns `.ravdo/` and marked blocks; the project owns
   everything else. Upgrades never touch project files.
6. **It builds itself.** ravdo is a ravdo project: its board, records, checks and waves are the
   proof that the process works.

## Core loop
Install → kickoff (vision, ADRs, milestones, seeded tasks) → wave (pick ready slices, approve the
model/effort table, delegate, review, integrate, `check --full`) → record (Final Summary, any CIR, follow-ups, lessons,
telemetry) → gate when due → upgrade ravdo when a new version ships.

## Non-goals
- Not an agent runtime or a model router: it never picks a model on its own; telemetry only
  informs the table a human approves.
- Not a replacement for Backlog.md, Herdr, Claude Code or Codex; it composes them.
- No hosted service or accounts. ravdo's own network calls are few: an explicit `upgrade` or
  `prices` fetch; `doctor` asking the install source for a newer release (`git ls-remote`, skipped
  with `--offline`); `npx` fetching the pinned Backlog.md on first use; the tools a stack preset
  downloads; and, in a project that pins ravdo, which `init` does by default, git fetching that
  release once per version.
- No project content (code, tests, assets, stories) is ever part of the framework.
