---
id: doc-cir-144
title: 'CIR-0144: RV-212: a slice entry cannot silently land in a released changelog section'
type: other
created_date: '2026-11-27'
---

# CIR-0144: RV-212: a slice entry cannot silently land in a released changelog section

Status: done 2026-11-27 · Tasks: RV-212 · Decisions: CDR candidates in the handoff · Commits: 9bc4fa2

**Scope / outcome.** The `changelog` step fails when a version section has a line its release tag
does not, covering the RV-188 blind spots for tagged releases.

**Changes** (significant only). `changelog_check.report`; tests; checks.md, CONTRIBUTING, README,
CHANGELOG. No ravdo.toml key changed.

**Verification.** RED 18 failures, then 15 related modules `test --full` OK; `check --jobs 4`:
All checks passed. (340s). Not verified: CI, downstream changelogs, non-Linux, partial clones.

**Deviations.** Failure, never a move; strict comparison without override; no release step.

**Discoveries and limits.** Untagged or unfetched releases are not compared; a tag made after a
late merge freezes the entry in; only headings that start with the version (`## 1.2.0`,
`## v1.2.0`, `## [1.2.0]`) are recognized, others are skipped without a note.

**Follow-ups** (task ids). PRC-083, PRC-084 (coordinator files them). Reachable: `check` in this repo and in installed projects.

## Implementation notes (worker)

## Integration notes (coordinator)
Merged with worker finish; check --full green, first pass. Two CDR candidates (tag baseline, strict lines) accepted for now and labeled review-debt; this takes the gate to 3/3. Not verified: real downstream changelogs, partial clones, hosted CI. Reachable: check in any project with a tagged release. Follow-ups: RV-228 RV-229 .
