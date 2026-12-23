---
id: RV-342
title: '[INS-035] Release v0.3.0 and flip the repo public'
status: Done
assignee: []
created_date: '2026-12-21T19:23:00Z'
updated_date: '2026-12-23T23:05:12Z'
field_updated_at:
  status: '2026-12-23T23:05:12.941Z'
  content: '2026-12-23T23:05:12.941Z'
labels:
  - P1
  - size-S
  - lane-install
  - lane-human
milestone: m-10
dependencies:
  - RV-335
  - RV-336
  - RV-337
  - RV-339
  - RV-340
  - RV-341
  - RV-321
  - RV-343
  - RV-348
  - RV-351
  - RV-353
  - RV-354
  - RV-191
  - RV-195
  - RV-83
  - RV-358
  - RV-359
  - RV-360
priority: high
type: chore
ordinal: 339000
workflow_history:
  - at: '2026-12-23T23:05:12Z'
    from: In Progress
    status: Done
    checked: {ac: [4], dod: [3]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The last step before going public. RV-229 folds in here.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The damaged Unreleased bullet in framework/CHANGELOG.md is fixed
- [x] #2 Full git history is scanned for secrets and personal data, with the result recorded
- [x] #3 v0.3.0 is tagged and released (RV-229 criteria met)
- [x] #4 The human flips the repository to public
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

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. Coordinator, last, with nothing in flight. Install gitleaks (MIT) into ~/.local/bin and scan full history (author emails are noreply); fix the CHANGELOG bullet; push the v0.3.0 tag and create the GitHub release; then stop for the human to flip the repo public.

Folded in from RV-229 (RV-336): the release playbook or release plan output names the tag step before any further merge

2026-12-22 coordinator: criterion #1 done (a union merge had cut the last words of two Unreleased entries). First history scan for #2: gitleaks 8.30.1 (MIT, checksum verified) over 862 commits, all refs: no leaks. The project's private patterns over every diff, path, commit message and tag: no hits. No home paths of this machine; every author and committer email is GitHub noreply. Rescan just before the tag.

2026-12-23: v0.3.0 released (f599f7a). Only criterion #4 is open: the human's flip, with the ordered steps in CIR-0251 (docs/records/cir/0251-rv-342-release-v0-3-0-and-the-steps-before-the-public-flip.md). Correction to the 2026-12-22 scan note: the maintainer's first name is on every commit as author and committer; only the emails are noreply.

2026-12-23: the human accepted that the maintainer's first name stays as the author name in the public history. They also approved one force-push of main that replaced the first version of this record, whose text broke the leak check; the v0.3.0 tag did not move.

2026-12-23: v0.3.1 released (172d792) before the flip: the doctor npx notice, the wave playbook fix and the rewritten README and guide. check --full and hosted CI passed; a new install and an upgrade from v0.3.0 were tested from a clone. CI_RUNNER is deleted. Both self-hosted runners were unregistered but registered themselves again: they must be stopped or pointed at another repository on their machine before the flip.

2026-12-23: the human added RV-343 and six small slices (RV-353, 354, 348, then 351, 191, 195) and a new release before the flip.

2026-12-23: from the RV-27 migration report the human added RV-83, RV-358, RV-359 and RV-360 before the release. After the flip the human uploads the social preview image (GitHub allows it only on a public repo).

2026-12-23: the human made the repository public; v0.4.0 released right after (CIR-0262).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
ravdo is public. v0.3.0, v0.3.1 and v0.4.0 are released; the pre-flip steps are in CIR-0251, the flip, settings and v0.4.0 in CIR-0262. The hosted macOS job had not run on the v0.4.0 commit when it was published.
<!-- SECTION:FINAL_SUMMARY:END -->
