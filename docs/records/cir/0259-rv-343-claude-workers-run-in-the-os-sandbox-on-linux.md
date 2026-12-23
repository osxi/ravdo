---
id: doc-cir-259
title: 'CIR-0259: RV-343: Claude workers run in the OS sandbox on Linux'
type: other
created_date: '2026-12-23'
---

# CIR-0259: RV-343: Claude workers run in the OS sandbox on Linux

Status: done 2026-12-23 · Tasks: RV-343 · Decisions: ADR-0008, CDR-0035, CDR-0036, CDR-0037

**Scope / outcome.** On Linux, `worker launch` runs Claude workers in Claude Code's bubblewrap sandbox, or refuses. `[worker] sandbox = "off"` opts out.

**Verification.** `check --full` passed (238s). A worker's own `check` and commit passed inside the sandbox before the review fixes. By the coordinator, an interactive worker in a Herdr pane tried 37 ways out (git config, hooks, refs and index, `commondir`, the main checkout, home, credentials, network, sockets, sudo): all failed, and commit, temp files and board reads worked. `refresh` then moved its branch. Not verified: `resume` and `finish` on a live sandboxed worker, macOS, a live Codex worker, JGit, go-git and gitoxide.

**Deviations.** Criterion 4 is partly met (CDR-0035). `commondir` holds `./.`, not the `.` first asked for (CDR-0036).

**Discoveries and limits.** A file mount ends when the host replaces the file. A denied path that is missing shows up on the host as an empty entry. Claude Code moves some spellings of `.git/commondir` away by itself. A command with a shell variable, such as `; echo "exit=$?"`, was refused. Limits: `worker-sandbox.md`.

**Follow-ups** RV-364.

## Integration notes (coordinator)

Merged as aba6059 (claude opus high, one correction round). Hosted CI passed on Linux and failed on macOS: a test compared the temp folder with its symlinked path. Fixed forward in 282b0bf.
