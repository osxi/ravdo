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

**ravdo enforces an operating-system sandbox on workers, on Linux and macOS.** It is on by default for Claude
workers, and a launch refuses when it cannot run; Codex workers run in Codex's own sandbox, with approvals off. macOS has
[limits of its own](framework/docs/process/worker-sandbox.md#on-macos): a worker can read and change
the temp files of Claude Code sessions that start after it. The opt-out, `[worker] sandbox = "off"`,
leaves only the best-effort rules below. Permission rules and `worker approve` are a
convenience, and a way around them is a known limitation, not a vulnerability; a way out of the
sandbox is a vulnerability
([ADR-0008](docs/records/adr/0008-the-os-sandbox-is-the-worker-boundary-permission-rules-and-worker-approve-are-convenience.md)).

| Mechanism | What it is | What it is not |
| --- | --- | --- |
| OS sandbox for Claude workers | **Enforced** by bubblewrap (Linux) or Seatbelt (macOS): a worker's commands write only in its worktree and temp folder, reach no network, cannot change git config or hooks, cannot move a git ref except in the Linux race below, and cannot read the listed credential files and folders (on macOS the Keychain files too), also when one is replaced. Matching deny rules hold the file tools, which run outside it. | It does not hold you: what you run on a worker's branch runs with your permissions. It does not hide the rest of your files. On Linux a write elsewhere in home or the main checkout may seem to work, but never reaches the disk. Its gaps are [listed](framework/docs/process/worker-sandbox.md#known-limitations). |
| Claude worker settings with `sandbox = "off"` (`.claude/settings.local.json`) | Allow, deny and ask rules for tool calls, plus `worker approve` answering prompts by policy. | Not a sandbox. A command the rules match runs with your permissions. The rules are written against known spellings; a line they do not read (a variable, a redirect, a shell form they do not model) may run unprompted. |
| Codex worker rules (`.codex/rules/worker.local.rules`) | `forbidden` rules for split commands (push, `gh`, remote, `git add`, `commit`, `rebase`, `merge`). They allow nothing, so a command runs inside Codex's own `workspace-write` sandbox. Launch passes `-a never`: what the sandbox refuses fails, and neither a prompt nor Codex's automatic reviewer can let it out. | The rules do not look inside a script (`git push 2>&1` matches none). The Codex sandbox, not the rules, then refuses the network and the git directory; it allows writes in the worktree and in `/tmp`, and it limits nothing a script reads. |
| `check`, `scan` and the privacy scan | Catch accidental secrets, home paths and drift. | Not a security scanner, and not a gate on what a diff does when run. |
| `worker approve` | Answers a worker's prompt from `[worker.approvals]` in `ravdo.toml`. | A convenience for a trusted worker, not a policy engine: it can answer yes to a command that runs code the worktree holds. |
| Human gates (push, publish, release, `needs-decision`) | The coordinator stops and asks. | Only as strong as the coordinator following them. |

Practical consequences:

- **The coordinator is outside the boundary.** `check`, `worker finish`, git hooks and your own
  session run a worker's code with your permissions. Read the diff first.
- **A plain `git status` or `git diff` in a worker's worktree can run its code**, through the config of
  a nested repository. `ravdo worker` commands avoid that; your own, your prompt and your editor do
  not. The [limitations](framework/docs/process/worker-sandbox.md#known-limitations) give safe forms.
- **A worker can damage the shared git objects.** Keep a pushed or second copy.
- **On Linux, a worker command that is running while you use git in the main checkout can change `HEAD`, the
  index or a packed ref**, because the sandbox holds a file only until git replaces it. `ravdo worker`
  commands [detect most of this and warn](framework/docs/process/worker-sandbox.md#changes-to-the-shared-git-files);
  they do not prevent it.
- **With `sandbox = "off"` a Claude worker runs with your permissions.** Its settings narrow what it
  asks for; they do not confine it. Use a machine and account where a mistaken agent can do little
  harm.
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
