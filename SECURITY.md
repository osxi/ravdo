# Security

ravdo is a workflow tool: it runs your project's commands, git, and AI coding agents on your
machine. This page says what it protects against, and what it does not.

## Reporting a vulnerability

Use GitHub private vulnerability reporting: on the repository page, open **Security**, then
**Report a vulnerability**. Please do not open a public issue or pull request for a vulnerability.
Include the ravdo version (`.ravdo/ravdo version`), what you did, and what happened. This is
a small project: expect an acknowledgment, not a service-level promise. Fixes ship in the next
release and are named in `framework/CHANGELOG.md`.

## Threat model

ravdo assumes **you trust the project you run it in, and the people who can change it**. Its
commands run the project's own `ravdo.toml` commands (`test`, `check`, hooks, build steps) with
your permissions. ravdo does not read a repository for malice before it runs it.

What ravdo tries to stop is a **well-meaning agent doing something you did not ask for**: pushing,
adding a remote, calling `gh`, reaching outside its worktree, rewriting history, or changing a
released changelog. It is a guard rail for an agent that makes mistakes, not a wall against code
that is written to escape.

Out of scope: a malicious dependency, a hostile contributor whose diff you run without reading, a
compromised machine, and a prompt-injected agent working around a permission rule it can reach.

## What is and is not a boundary

**ravdo enforces no operating-system boundary on a worker today.** Treat everything below as best
effort. An OS sandbox for workers is planned ([task RV-343](backlog/tasks/rv-343%20-%20CORE-089-S1-workers-run-inside-the-OS-sandbox-bubblewrap-the-enforced-boundary.md)) and will be
the real boundary. Permission rules and `worker approve` are a convenience, and a way around them is
a known limitation, not a vulnerability
([ADR-0008](docs/records/adr/0008-the-os-sandbox-is-the-worker-boundary-permission-rules-and-worker-approve-are-convenience.md)).

| Mechanism | What it is | What it is not |
| --- | --- | --- |
| Claude worker settings (`.claude/settings.local.json`) | Allow, deny and ask rules for tool calls, plus `worker approve` answering prompts by policy. | Not a sandbox. A command the rules match runs with your permissions. The rules are written against known spellings; a line they do not read (a variable, a redirect, a shell form they do not model) may run unprompted. |
| Codex worker rules (`.codex/rules/worker.local.rules`) | `forbidden` rules for split commands (push, `gh`, remote, `git add`, `commit`, `rebase`, `merge`). They allow nothing, so a command runs inside Codex's own `workspace-write` sandbox. | The rules do not look inside a script (`git push 2>&1` matches none). The Codex sandbox, not the rules, then refuses the network and the git directory; it allows writes in the worktree and in `/tmp`, and it limits nothing a script reads. |
| `check`, `scan` and the privacy scan | Catch accidental secrets, home paths and drift. | Not a security scanner, and not a gate on what a diff does when run. |
| `worker approve` | Answers a worker's prompt from `[worker.approvals]` in `ravdo.toml`. | A convenience for a trusted worker, not a policy engine: it can answer yes to a command that runs code the worktree holds. |
| Human gates (push, publish, release, `needs-decision`) | The coordinator stops and asks. | Only as strong as the coordinator following them. |
| OS sandbox for workers | **Planned, not shipped.** It will make the sandbox, not a rule list, the enforced boundary. | Not enforced today. |

Practical consequences today:

- **Claude workers run with your permissions.** Their settings narrow what they ask for; they do
  not confine them. Run waves on a machine and account where a mistaken agent can do little harm.
- **Codex commits go through the coordinator.** A Codex worker leaves its changes uncommitted. The
  coordinator reads the diff, then commits and runs the check outside the worker, because a Codex
  `allow` rule would run the worktree's code outside Codex's sandbox.
- **A diff from outside is untrusted until read.** Read a contributor's branch, and a Codex
  worker's diff, before `worker finish`, `check`, `test` or a hook runs its code, and get a human
  yes before pushing it. See the "Outside diffs" gate in `framework/docs/process/delegation.md`.
- **Git hooks, `ravdo.toml` command lines, the `.ravdo/` copy and agent settings files are code.**
  A change to any of them in a diff deserves the closest reading.

## Supported versions

Only the latest release gets fixes. ravdo is pre-1.0: pin a release with `upgrade --to vX.Y.Z` and
read the changelog before moving.
