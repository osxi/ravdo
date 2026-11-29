---
id: decision-cdr-14
title: 'CDR-0014: The acceptance record step runs whatever the changelog settings are'
date: '2026-11-29'
status: accepted
---

# CDR-0014: The acceptance record step runs whatever the changelog settings are

Status: accepted

**Context.** RV-257: `check` must name a `.ravdo-changelog.json` entry whose file is missing. The `changelog` step is absent with `[check] changelog_guard = false` (the opt-out the human asked for, RV-223; this repository uses it) and with `[project] changelog = ""`, and a script job judges only its own file. The coordinator's launch note asked to cover those settings where feasible; the human had not decided that.
**Decision.** A separate `acceptance record` step runs whenever `.ravdo-changelog.json` exists, whatever the changelog settings are. It fails on each path that accepts a version but is no file in the project, and on a record it cannot use. It reads no changelog and compares no sections.
**Consequences.** `changelog_guard = false` no longer silences every failure about the record, and no setting turns the step off. A project with a leftover path or an unusable record fails `check` after upgrading; the remedy is a hand edit of the record. Hand-written entries for a path outside the project fail too. A project without the record file sees no change. Alternatives not taken: report only in the `changelog` step (misses both settings and this repository); report from the guard script (misses a file whose job was removed); let `changelog_guard = false` turn the new step off too.
**Links.** RV-257, CIR-0181, RV-223 (CIR-0151), CIR-0163, RV-277. Evidence: `MissingFileEntryTest` and an installed-project test with the guard on and off.
**Acceptance.** Accepted as built by the human 2026-11-29 (interactive decision during batch 8); clears RV-257's review-debt. Follow-ups: RV-277.
