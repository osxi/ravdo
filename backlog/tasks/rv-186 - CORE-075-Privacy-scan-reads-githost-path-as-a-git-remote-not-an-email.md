---
id: RV-186
title: '[CORE-075] Privacy scan reads git@host:path as a git remote, not an email'
status: Done
assignee:
  - '@rv186'
created_date: '2026-11-26 17:48'
updated_date: '2026-11-26 19:57'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 183000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-18 (CDR-0008; human 2026-11-26): rails new writes a GitHub SSH remote (user git, host github.com) into .kamal/hooks/pre-deploy.sample, so the Rails preset skips that path. The scanner should treat an SSH remote (user git, a host, a colon and owner/repo) as not an email for every project; then the Rails preset drops its skip_prefixes entry.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 An SSH remote to github.com (user git, path owner/repo.git) is not reported as an email while a real address still is
- [x] #2 The Rails preset has no privacy skip and a fresh rails new app still passes check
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
Approved 2026-11-26 (batch of 12, wave 3): claude sonnet medium. Human: AC2 may run rails new / bundle install in the worktree (asdf ruby 4.0.10).

Launched rv186: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0122. git@host:owner/repo (or git@host: then a quote) is not reported as an email; every address on a line is now checked. Rails preset privacy skip removed (CDR-0008 part 1 ended); real rails new app passes check. Follow-ups RV-192, RV-193.
<!-- SECTION:FINAL_SUMMARY:END -->
