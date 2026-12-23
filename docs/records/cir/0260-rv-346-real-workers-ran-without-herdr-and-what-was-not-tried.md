---
id: doc-cir-260
title: 'CIR-0260: RV-346: real workers ran without Herdr, and what was not tried'
type: other
created_date: '2026-12-23'
---

# CIR-0260: RV-346: real workers ran without Herdr, and what was not tried

Status: done 2026-12-23 · Tasks: RV-346, RV-367, RV-55, RV-366 · Decisions: CDR-0041 · Commits: 6de3384, ccfa468, 52bb954

**Scope / outcome.** The headless launcher was tried with real work before the release: three Claude workers (sonnet, medium) built RV-367, RV-55 and RV-366 with no Herdr pane. The pilot target, at most one escalation per worker-hour, was met with none.

**Verification.**

| Worker | Turns | Time | Escalations | Refused commands |
| --- | --- | --- | --- | --- |
| rv367 | 2 (one correction) | 419 s, 484 s | 0 | 0 |
| rv55 | 1 | 1511 s | 0 | 0 |
| rv366 | 1 | 681 s | 0 | 0 |

That is 0.86 worker-hours. The workers outlived the shell that launched them, `worker read` showed their progress, `worker send` was refused during a turn and continued the same session after it, and `worker finish RV-367` removed the worktree and the worker's folder.

Not verified: a real headless Codex worker, `worker resume` of a real headless worker, a machine without Herdr (the launcher was set in `ravdo.toml`), and a headless worker on macOS, where only the tests ran.

**Discoveries and limits.** macOS tells a process's start time in whole seconds. Two processes started within one second look alike there, which failed a test in hosted CI; it is harmless in use, because a pid does not return that soon. One escalation in several hours would not have shown in a pilot this short.

**Follow-ups.** None.
