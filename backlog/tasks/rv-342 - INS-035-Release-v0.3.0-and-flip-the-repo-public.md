---
id: RV-342
title: '[INS-035] Release v0.3.0 and flip the repo public'
status: To Do
assignee: []
created_date: '2026-12-21 19:23'
updated_date: '2026-12-22 23:19'
labels:
  - P1
  - size-S
  - lane-install
milestone: m-10
dependencies:
  - RV-335
  - RV-336
  - RV-337
  - RV-339
  - RV-340
  - RV-341
  - RV-321
priority: high
type: chore
ordinal: 339000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The last step before going public. RV-229 folds in here.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The damaged Unreleased bullet in framework/CHANGELOG.md is fixed
- [ ] #2 Full git history is scanned for secrets and personal data, with the result recorded
- [ ] #3 v0.3.0 is tagged and released (RV-229 criteria met)
- [ ] #4 The human flips the repository to public
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. Coordinator, last, with nothing in flight. Install gitleaks (MIT) into ~/.local/bin and scan full history (author emails are noreply); fix the CHANGELOG bullet; push the v0.3.0 tag and create the GitHub release; then stop for the human to flip the repo public.

Folded in from RV-229 (RV-336): the release playbook or release plan output names the tag step before any further merge

2026-12-22 coordinator: criterion #1 done (a union merge had cut the last words of two Unreleased entries). First history scan for #2: gitleaks 8.30.1 (MIT, checksum verified) over 862 commits, all refs: no leaks. The project's private patterns over every diff, path, commit message and tag: no hits. No home paths of this machine; every author and committer email is GitHub noreply. Rescan just before the tag.
<!-- SECTION:NOTES:END -->
