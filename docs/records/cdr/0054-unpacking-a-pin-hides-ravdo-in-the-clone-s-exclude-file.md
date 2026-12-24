---
id: decision-cdr-54
title: 'CDR-0054: Unpacking a pin hides .ravdo in the clone''s exclude file'
date: '2026-12-24'
status: accepted
---

# CDR-0054: Unpacking a pin hides .ravdo in the clone's exclude file

Status: accepted

**Context.** A pinned project's older commits track the framework or have no ignore file in `.ravdo/`. Git stopped a checkout or a bisect at the unpacked files, and `git add -A` picked them up.
**Decision.** Unpacking a pin adds `/.ravdo/*` to the clone's `.git/info/exclude`.
**Rationale.** It holds in every commit of the clone and changes no tracked file. Git may replace ignored files on a checkout.
**Alternatives.** `/.ravdo/`, with which `git add .ravdo/pin.json` fails; deleting the unpacked files before a checkout, which needs a hook.
**Consequences.** `git status` does not show a new file in `.ravdo/`, so `upgrade` and `doctor` look for them: `upgrade` commits its own and refuses the user's, with `--force` too. An upgrade to v0.5.1 or older in such a clone leaves new framework files out of its commit; the guide has the remedy.
**Evidence.** `OldReleasesTest` with the real v0.4.0 and v0.5.1, `UpgradeTest`; the coordinator tried it on a copy of a real project.
**Links.** RV-399, ADR-0011
**Acceptance.** The human accepted ADR-0011 on 2026-12-24 and left its mechanics to the task.
