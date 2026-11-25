---
id: doc-cir-84
title: 'CIR-0084: Integration reads the post-push CI run; two shared lessons'
type: other
created_date: '2026-11-24'
---

# CIR-0084: Integration reads the post-push CI run; two shared lessons

Status: done 2026-11-24 · Tasks: RV-80 · Decisions: none · Commits: 856931b, 9f42770

**Scope / outcome.** integration.md has a "Post-push CI" section: after each push, read the newest hosted run for the commit; fix or revert a failure and never merge on top of a red run; treat a canceled run as superseded; skip the wait for a push that touches only backlog or docs paths. lessons.md has two new lessons: shared allowlist files conflict on merge, and keep the merge-time full check off the busiest stretch.

**Changes** (significant only). framework/docs/process/integration.md, framework/docs/process/lessons.md, tests/test_process_docs.py.

**Verification** Process-docs test pins both sections. `worker finish`: `check --full` All checks passed (180s).

**Deviations.** The lessons went to the framework's lessons.md, since they're about the process. "Docs paths" is left unlisted.

**Discoveries and limits.** The procedure is written down, but no tool enforces it. The coordinator couldn't follow it this wave, because the machine has no `gh` to read the hosted runs. RV-143 automates it and now also covers the docs-only skip.

**Follow-ups** (task ids). RV-143 (criterion added).

## Implementation notes (worker)

Worker: claude haiku effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, as docs in every install.
