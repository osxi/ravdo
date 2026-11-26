---
id: RV-185
title: '[PRE-020] Node and Rails setup install frozen when a lockfile exists'
status: Done
assignee:
  - '@rv185'
created_date: '2026-11-26 17:48'
updated_date: '2026-11-26 19:27'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-3
dependencies: []
priority: medium
type: feature
ordinal: 182000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-120 and RV-18 (CDR-0007, CDR-0008; human 2026-11-26): setup must not rewrite a committed lockfile and dirty a worker worktree. With a lockfile: npm ci, pnpm install --frozen-lockfile, yarn install --immutable (berry) or --frozen-lockfile (classic), bun install --frozen-lockfile, BUNDLE_FROZEN=true bundle install. Without one: the plain install as today.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 With a lockfile present, node-tool setup runs the manager's frozen install and rails-tool setup runs bundle install frozen
- [x] #2 Without a lockfile, both run the plain install and create one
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
Approved 2026-11-26 (batch of 12, wave 2): claude sonnet medium. Human: worker may run bundle install / npm installs and rails new in its worktree (asdf ruby 4.0.10) to verify on a real app.

Launched rv185: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0119. node-tool and new rails-tool setup run the frozen install with a lockfile (yarn flag by binary version), plain install without; verified on real npm, pnpm, bun, yarn 1/4 and Bundler 4/Rails 8.1. Follow-ups RV-190, RV-191. Reachable: ravdo setup in a Node or Rails project.
<!-- SECTION:FINAL_SUMMARY:END -->
