---
id: RV-343
title: >-
  [CORE-089] S1: workers run inside the OS sandbox (bubblewrap), the enforced
  boundary
status: Done
assignee:
  - '@rv343'
created_date: '2026-12-21 19:23'
updated_date: '2026-12-23 18:16'
labels:
  - P1
  - size-L
  - lane-core
milestone: m-11
dependencies: []
priority: high
type: feature
ordinal: 340000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Lands shortly after the flip. Starts with a spike: bubblewrap and socat are not installed on this machine.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Spike result recorded: bubblewrap and socat install and run here
- [x] #2 A --settings file outside the worktree sets enabled, failIfUnavailable and allowUnsandboxedCommands: false
- [x] #3 Edit/Write deny on .claude/** and .git; read deny on credential folders
- [x] #4 Writes allowed only to git objects, worktrees/<name> and the worker's own refs, never hooks/ or config
- [x] #5 Workers are offline after setup warms caches
- [x] #6 Tokens are scrubbed from the sandboxed shell only; the provider's own auth variable stays
- [x] #7 Acceptance: in a linked worktree under dontAsk, a worker runs check (with uvx ruff) and commits, and the narrowed git writes hold
- [x] #8 doctor runs a live bubblewrap probe on Linux
- [x] #9 SECURITY.md says the sandbox is enforced
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

2026-12-23: the human moved this ahead of the public flip. bubblewrap 0.12.0 and socat 1.8.0.3 are installed here and a first bwrap probe ran.

Spike 2026-12-23 (Claude Code 2.1.357, bubblewrap 0.12.0, socat 1.8.0.3, Debian 13), in throwaway repos with a linked worktree, `claude -p --permission-mode dontAsk --settings <file outside the worktree>`:
- Fast `check` passed inside the sandbox (76 modules, leak gate without its local patterns). It needed UV_TOOL_DIR inside the worktree; uvx otherwise writes ~/.local/share/uv/tools. `check --full` was not tried.
- denyWrite beats allowWrite, and a linked worktree gets the shared .git writable by default (hooks and config excepted). So refs cannot be narrowed by an allow list, and a list of named refs misses new ones.
- A detached worktree solves it: deny the whole of refs, logs, packed-refs, HEAD, info, objects/info, hooks, config, and worktrees/<name>/commondir and gitdir. add, commit, rebase and diff against main work; creating or moving any branch or tag fails.
- Do not deny a path that does not exist: it becomes an unreadable placeholder (a missing packed-refs broke commit). Create it or skip it.
- Inside the sandbox git status lists placeholder files (.bashrc, .gitconfig, .mcp.json, ...) and `git add -A` fails. Stage by path.
- Network is refused. AF_UNIX sockets are refused, so herdr is unreachable.
- ~/.claude/.credentials.json is hidden by default. gh, codex and npm credentials are not: Read(...) deny rules hid them from both the shell and the Read tool. CLAUDE_CODE_MESSAGING_TOKEN is visible until denied in sandbox.credentials.envVars. Do not use CLAUDE_CODE_SUBPROCESS_ENV_SCRUB: the docs say it turns off the default credential hiding on Linux.
- File tools run outside the sandbox. The shipped bare Edit/Write allow reaches outside the worktree; Edit(//<worktree>/**) and Write(//<worktree>/**) held, and .claude/** edits were denied.
- /tmp/claude-<uid> is writable and shared by all sessions. Starting claude with TMPDIR set to a per-worker folder moved it and the shared one became read-only.
- CPU sharing turns itself off because /tmp/ravdo-cpu-<uid> is read-only; with the directory in allowWrite, flock was shared with the host.

Human decisions 2026-12-23: worker launch refuses when the sandbox cannot run and says what to install; a documented ravdo.toml setting opts a project out on purpose (macOS needs it until tested there). Built by claude opus high.

Design to build:
1. Launch creates the worktree and branch as today, then detaches HEAD in the worktree. finish, close, refresh, watch and resume must find a detached worker worktree. Before finish merges, the coordinator side moves feat/<prefix>-N-slug to the worktree HEAD, only as a fast-forward of what launch recorded or after an explicit refresh; anything else stops.
2. The generated settings file lives outside every worker-writable path and is passed with --settings; settings in the worktree must not weaken it. Use the deny list from the spike. Under dontAsk an ask rule is a refusal, so do not carry the long ask list into the sandboxed profile.
3. Each worker gets its own TMPDIR. Allow the CPU share directory. A config key lists extra writable paths (Go, Cargo and similar caches).
4. Read denies for the credential folders cover the Read tool too. Hide provider-unneeded tokens with sandbox.credentials.envVars, never the provider's own auth variable.
5. Set UV_TOOL_DIR inside the worktree for this repo's ruff commands. Workers are offline after setup, so launch warms caches first ([commands].setup).
6. doctor runs a real bwrap probe on Linux. SECURITY.md, ADR-0008's consequence text (dated update line, never a rewrite), delegation.md, the guide and the worker contract say what was tested, on Linux only, and that a coordinator who runs worktree code (check, hooks) is outside the boundary. The contract tells workers to stage by path.
7. Tests use a fake launcher; a live probe test skips when bwrap is missing.
A deviation from this design that weakens the boundary is a CDR candidate, not a silent choice.

Launched rv343: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0259. Merged as aba6059; criterion 4 accepted as partly met in CDR-0035.
<!-- SECTION:FINAL_SUMMARY:END -->
