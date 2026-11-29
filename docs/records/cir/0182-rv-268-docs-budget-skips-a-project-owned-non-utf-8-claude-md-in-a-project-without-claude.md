---
id: doc-cir-182
title: 'CIR-0182: RV-268: docs budget skips a project-owned non-UTF-8 CLAUDE.md in a project without claude'
type: other
created_date: '2026-11-29'
---

# CIR-0182: RV-268: docs budget skips a project-owned non-UTF-8 CLAUDE.md in a project without claude

Worker: claude sonnet medium.

Status: done 2026-11-29 · Tasks: RV-268 · Decisions: None · Commits: 76ce07b

**Scope / outcome.** In a project whose agents do not include claude, `docs-budget` (also in
`check`) skips a non-UTF-8 `CLAUDE.md` without a ravdo begin marker. Before, it failed on it
(the limit noted in CIR-0172).

**Changes** (significant only). `docs_budget._own_claude_md`; checks.md; CHANGELOG; tests in
`test_docs_budget`.

**Verification.** RED: 2 failures. GREEN: 4 modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (364s)`. Not verified: Windows, macOS.

**Deviations.** Follows the human decision: a readable `CLAUDE.md` still counts; a marked or
unreadable one and other unreadable documents still fail. The skip is silent.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: `.ravdo/ravdo docs-budget` or `check` in a project whose `[project] agents` omits claude, fresh installs included; existing installs get it through an upgrade to a release with this change.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (233s); pushed. Hosted CI passed. Follows the human's decision (batch 8 approval). No CDR candidate.
