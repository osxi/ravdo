---
id: RV-321
title: >-
  [DOC-003] README that grabs attention, says what ravdo is and does, and gets a
  developer started fast
status: Done
assignee:
  - '@rv321'
created_date: '2026-12-21 16:33'
updated_date: '2026-12-22 21:06'
labels:
  - P2
  - size-M
  - lane-docs
milestone: m-3
dependencies:
  - RV-336
priority: medium
type: docs
ordinal: 318000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The README is 1,755 words and opens with install mechanics. Rewrite it for developers who already use Claude Code or Codex and feel the chaos of running agents in parallel. It should hook them, say plainly what ravdo is and does, and get them to a first wave fast. Move today's detail (install edge cases, wave mechanics, presets, upgrade) to docs/guide.md, losing nothing. Writing style (human's words): paragraphed for easy reading, succinct, human-friendly. Shape: one-line hook and a 2-3 line pitch; a diagram; Why; What you get; Quickstart; Your first wave; Learn more; Status and license.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A one-line hook and a short pitch open the README, aimed at developers already using coding agents
- [x] #2 Sections in order: Why, What you get (5-6 bullets), Quickstart (clone, init, doctor, "run the kickoff"), Your first wave (approval table, workers, merge), Learn more, Status and license
- [x] #3 Every detail the old README held lives in docs/guide.md (or an existing doc), and every link to a moved README anchor still resolves
- [x] #4 A Mermaid diagram shows task, approval table, parallel workers, check, merge
- [x] #5 Short sample output blocks (ready, the approval table, check) come from a real run in a synthetic demo project
- [x] #6 A terminal screenshot or GIF of a synthetic demo project, with no home paths, names or emails; the recording tool is license-allowlisted and credited, or a static screenshot is used when none is available
- [x] #7 CI, license and version badges sit at the top
- [x] #8 Prose is short paragraphs, succinct and readable; the README stays within the docs budget and check passes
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
Filed 2026-12-21 from the human's answers (AskUserQuestion): audience = devs already using agents; short README, detail moved to docs; all four visuals; schedule after batch 12, worker drafts (opus medium proposed), lands with the review-debt label so the human judges tone and the hook.

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W2, opus medium, after RV-336; lands with review-debt. The worker may use the network only to install vhs (MIT) into ~/.local/bin for the GIF; credit it. Style: short paragraphs, succinct, human-friendly.

Launched rv321: provider claude, model opus, effort medium.

The human approved the README (hook, tone, rendering) on 2026-12-22.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0243 (docs/records/cir/0243-rv-321-the-readme-is-a-short-pitch-and-quickstart-and-the-detail-moves-to-a-guide.md). Review-debt: hook, tone and rendering on GitHub. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
