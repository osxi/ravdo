---
id: doc-cir-35
title: 'CIR-0035: RV-104 worker approve for approval prompts'
type: other
created_date: '2026-11-04'
---

# CIR-0035: RV-104 worker approve for approval prompts

Status: done 2026-11-04 · Tasks: RV-104 · Decisions: None · Commits: merge of feat/rv-104-approval-prompts

**Scope / outcome.** `ravdo worker approve <agent>` reads a worker parked on an approval prompt, classifies the command against allow and deny lists, and answers or escalates it. Exit 0 answered, 3 escalated with nothing sent. The BLOCKED watch line now carries the parsed command, the verdict and the exact command to run. Folder-trust prompts always escalate.

**Changes** (significant only). approvals.py (new), optional `read` and `answer` launcher verbs in launcher.py and launcher_herdr.py, worker.py and cli.py dispatch, worker-approvals.md, test_approvals.py with 11 fixture panes.

**Verification** check --full green (45s) after merge. Not verified: key presses against a live Claude or Codex prompt, `auto = true` in a real watch. Fixtures are hand-written from remembered prompt text. Worker: claude sonnet high.

**Deviations.** `auto` is off by default, so the watch reports the verdict and the coordinator runs `worker approve`. Allow and deny lists live in code, and `[worker.approvals]` is optional. The `read` and `answer` verbs are optional so BYO launchers stay valid. A multi-line command is parsed from its first line only; `$(`, backticks, heredocs and `git -C` escalate.

**Discoveries and limits.** The merge conflicted in cli.py and worker.py against RV-33's `finish` dispatch; resolved by keeping both. The worker again borrowed a stale ruff from /tmp/rv96-tools.

**Follow-ups** (task ids). RV-114, RV-115, RV-116, RV-117.

## Implementation notes (worker)

## Integration notes (coordinator)

Task-file merge conflict resolved by keeping the worker frontmatter. Real conflicts in cli.py and worker.py were unions of the two sides.
