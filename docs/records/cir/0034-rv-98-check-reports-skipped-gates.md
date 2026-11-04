---
id: doc-cir-34
title: 'CIR-0034: RV-98 check reports skipped gates'
type: other
created_date: '2026-11-04'
---

# CIR-0034: RV-98 check reports skipped gates

Status: done 2026-11-04 · Tasks: RV-98 · Decisions: None · Commits: merge of feat/rv-98-gates-skipped

**Scope / outcome.** When a check job is not configured, the success line names it: `Checks passed; not configured: lint, test.` instead of an unconditional `All checks passed.` The plain line stays when nothing was skipped. Exit status and the result.json schema are unchanged.

**Changes** (significant only). check.py (collect unconfigured jobs in order, once each), AGENTS.md and the agents block (explain both lines), test_check.py, install and upgrade tests (fresh projects expect the qualified line).

**Verification** check --full green (44s) after merge. Worker: codex gpt-6.1-sol medium.

**Deviations.** Custom unconfigured jobs are reported with the same loop as lint and test.

**Discoveries and limits.** The worker again used a stale ruff under /tmp/rv96-tools; that path may disappear.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

## Integration notes (coordinator)

Task-file merge conflict resolved by keeping the worker frontmatter.
