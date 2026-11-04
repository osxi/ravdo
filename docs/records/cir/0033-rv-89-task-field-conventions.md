---
id: doc-cir-33
title: 'CIR-0033: RV-89 task field conventions'
type: other
created_date: '2026-11-04'
---

# CIR-0033: RV-89 task field conventions

Status: done 2026-11-04 · Tasks: RV-89 · Decisions: None · Commits: merge of feat/rv-89-field-conventions

**Scope / outcome.** Creating a task derives `priority` from its P-label (explicit priority wins), and field problems are reported as advisory board warnings: missing priority or type, and unchecked Definition of Done items on Done tasks. Existing boards still pass.

**Changes** (significant only). task_fields.py (new), backlog_md.py and board.py (derive on create, warnings in snapshot and validate), task.md template, test_task_fields.py.

**Verification** check --full green (44s) after merge. Not verified: against the real board's create path (synthetic fixtures and mocked CLI writes). Worker: codex gpt-6.1-sol medium.

**Deviations.** Warnings are advisory, not errors, so the historical backlog keeps passing. Type and DoD parsing stays in the Backlog.md backend. Conflicting P-labels take the most urgent. Archived tasks are exempt.

**Discoveries and limits.** The warnings make the existing debt visible; RV-112 clears it. The worker's network ruff install was declined and it used the main repo .venv.

**Follow-ups** (task ids). RV-112.

## Implementation notes (worker)

## Integration notes (coordinator)

Task-file merge conflict resolved by keeping the worker frontmatter.
