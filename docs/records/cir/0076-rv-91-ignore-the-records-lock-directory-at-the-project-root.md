---
id: doc-cir-76
title: 'CIR-0076: RV-91 Ignore the .records.lock directory at the project root'
type: other
created_date: '2026-11-24'
---

# CIR-0076: RV-91 Ignore the .records.lock directory at the project root

Status: done 2026-11-24 · Tasks: RV-91 · Decisions: none · Commits: 31b32ad

**Scope / outcome.** The records store's `.records.lock` directory at the project root could show up as untracked. The managed `.gitignore` block now has `/.records.lock/` (the human's answer: ignore it, don't move it), so install adds it and upgrade brings it into older blocks.

**Changes** (significant only). framework/templates/blocks/gitignore.txt, .gitignore, tests/test_install.py, tests/test_upgrade.py (new test: an older block gains the line), framework/docs/process/records.md, framework/CHANGELOG.md.

**Verification** Install and upgrade suites: 46 OK. Worker `check --jobs 4`: All checks passed (128s). `worker finish` stopped on the expected conflict in CHANGELOG Unreleased. The coordinator kept both entries, committed the merge, and ran `check --full`: All checks passed (95s), then `worker close`.

**Deviations.** RED/GREEN ran with `python3 -m unittest` rather than through `.ravdo/ravdo`. The pattern is root-anchored and matches directories only.

**Discoveries and limits.** `worker close` failed at agent exit once: the worker had a background monitor still running, so Claude's /exit asked for confirmation. The coordinator confirmed in the pane and re-ran close.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Reachable: yes, on `init` and on the next `upgrade` of any project.
