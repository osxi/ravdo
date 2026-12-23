---
id: doc-cir-262
title: 'CIR-0262: RV-342: ravdo is public, with v0.4.0'
type: other
created_date: '2026-12-23'
---

# CIR-0262: RV-342: ravdo is public, with v0.4.0

Status: done 2026-12-23 · Tasks: RV-342 · Decisions: ADR-0008, CDR-0040 to CDR-0043 · Commits: d87f900

**Scope / outcome.** The human made the repository public on 2026-12-23, and v0.4.0 was released right after it. The steps before the flip are in CIR-0251.

**Verification.**

- Before the flip: the leak check over all files and history was clean, every author and committer email was a GitHub noreply address, and the repository had no issue, secret, variable or registered runner.
- The release commit passed `check --full` on Linux in 226 s. A new install and an upgrade from v0.3.1 worked from a local clone, and again from the public repository.
- Hosted CI on the release commit: both Linux jobs passed. **The macOS job had not run when v0.4.0 was published:** GitHub had no machine for it in 15 minutes, and the human chose to publish. The merge before it (554d794) passed on macOS; after that only the board, records, managed blocks, suite limits and version changed.

**Settings since the flip.** `main` needs the `check` job, with an admin bypass; a ruleset blocks force pushes and deletion for everyone. Private vulnerability reporting, secret scanning, push protection and immutable releases are on. Workflows from outside contributors wait for approval. The Projects tab is off.

**Discoveries and limits.** Hosted macOS is the weak point of a release: twice on this day it found a timing fault that Linux did not, and it can have no machine free. On a private repository its minutes count for more than one each, and the month's included minutes ran out just before the release; standard runners are free on a public one.

**Follow-ups.** RV-344, RV-364, RV-345 and RV-368. The human uploads the social preview image.
