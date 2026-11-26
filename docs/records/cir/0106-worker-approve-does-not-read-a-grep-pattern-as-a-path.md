---
id: doc-cir-106
title: 'CIR-0106: Worker approve does not read a grep pattern as a path'
type: other
created_date: '2026-11-25'
---

# CIR-0106: Worker approve does not read a grep pattern as a path

Status: done 2026-11-25 · Tasks: RV-167 · Decisions: none · Commits: 57c941e, f726577

**Scope / outcome.** A quoted grep pattern that looks like a path no longer denies the command.
**Changes.** approvals.py (`grep_patterns`), tests, worker-approvals.md, CHANGELOG.
**Verification** RED then GREEN; final check passed (147s). Not verified: against real grep.
**Deviations.** Exemption off for glob or brace characters, `-f` and unknown options.
**Discoveries and limits.** Brace and variable expansions already pass the outside-path rule for any command. Reachable: yes.
**Follow-ups.** RV-174, RV-177.

## Implementation notes (worker)

## Integration notes (coordinator)
