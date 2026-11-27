---
id: doc-cir-142
title: 'CIR-0142: RV-211: check guards the headings of the project''s changelog'
type: other
created_date: '2026-11-27'
---

# CIR-0142: RV-211: check guards the headings of the project's changelog

Title: RV-211: check guards the changelog headings downstream

Worker: claude sonnet medium.

Status: done · Tasks: RV-211 · Decisions: none (CDR candidates in the handoff) · Commits: 5a02ea7 on feat/rv-211-changelog-guard-downstream

**Scope / outcome.** `check` has a built-in `changelog` step that runs the RV-188 heading guard on `[project] changelog`, so a project made by `init` fails on a second Unreleased heading.

**Changes** (significant only). `check.py` quick step; `changelog_check.guard`; README, checks.md, CONTRIBUTING, CHANGELOG; tests.

**Verification.** RED 8 failures, then GREEN; 11 related modules `test --full` OK; `check --jobs 4`: All checks passed. (171s). Init and `--sync-agents` path run end to end with a fake board CLI. Not verified: tagged-release upgrade, non-Linux.

**Deviations.** Missing file and unusable value pass with a message; this repo keeps its older `changelog` job too.

**Discoveries and limits.** All three rules apply downstream, so some existing changelogs may newly fail; headings in fences and comments count; the RV-188 blind spots remain (RV-212).

**Follow-ups** (task ids). PRC-080, PRC-081, PRC-082 (coordinator files them). RV-212 changes `changelog_check.problems` or `report`, which both the step and the script use.

## Implementation notes (worker)

## Integration notes (coordinator)
Merged with worker finish; check --full green, first pass. Two CDR candidates (all rules downstream; built-in step) accepted for now and labeled review-debt; no downstream project exists yet. Not verified: upgrade across a tagged release, real downstream changelogs, non-Linux. Reachable: check in any project made by ravdo init or upgraded. Follow-ups: RV-222 RV-223 RV-224 .
