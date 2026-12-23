---
id: RV-339
title: >-
  [EN-012] Harden CI for outside contributors: hosted runners, every PR checked,
  macOS, pinned actions
status: Done
assignee:
  - '@rv339'
created_date: '2026-12-21 19:23'
updated_date: '2026-12-23 13:09'
labels:
  - P1
  - size-S
  - lane-core
milestone: m-10
dependencies: []
priority: high
type: chore
ordinal: 336000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
ci.yml has paths-ignore on pull_request (a required status check never reports on a docs-only PR, and the privacy scan is skipped), a self-hosted fallback via vars.CI_RUNNER, and actions pinned by tag.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Hosted runners only: the vars.CI_RUNNER fallback and its self-hosted comment are removed
- [x] #2 paths-ignore is dropped from pull_request (kept on push), so every PR runs the full check and privacy scan
- [x] #3 A macOS job runs the check; RV-150 closes
- [x] #4 Every action is pinned by commit SHA with the tag in a comment; Dependabot updates actions
- [ ] #5 Human steps listed in the handoff and done before the flip: unregister the self-hosted runner, delete CI_RUNNER, branch protection requiring check
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W4, sonnet medium. The worker may use the network to resolve action SHAs. The coordinator merges it just before RV-342; human steps before the flip: unregister the self-hosted runner, delete CI_RUNNER, branch protection requiring check.

RV-150 (macOS check of install.sh) closes when this adds macOS to CI (RV-336).

Launched rv339: provider claude, model sonnet, effort medium.

Criterion #5 stays open here: the steps are listed, but the human does them before the flip (RV-342).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0250 (docs/records/cir/0250-rv-339-ci-for-outside-contributors-hosted-runners-macos-pinned-actions.md). Follow-up: RV-354.
<!-- SECTION:FINAL_SUMMARY:END -->
