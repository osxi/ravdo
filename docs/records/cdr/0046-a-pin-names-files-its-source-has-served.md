---
id: decision-cdr-46
title: 'CDR-0046: A pin names files its source has served'
date: '2026-12-23'
status: accepted
---

# CDR-0046: A pin names files its source has served

Status: accepted

**Context.** ADR-0009 point 8 pins the framework of a project with a separate workflow repository by version and checksum. It leaves open what the checksum covers, and what happens when the installed files are not a release.
**Decision.** The pin holds the version and a sha256 over the sorted list of the release's files. It also holds a commit, only when the release's tag does not have the installed files. It never names the source. `workflow external`, `init --workflow` and `upgrade` write a pin only after the project's own source has served exactly those files; otherwise they refuse before the first write.
**Rationale.** The checksum is the same from every mirror, and a private address stays out of the code repository. A pin that nobody else can fetch works on one computer only.
**Alternatives.** The checksum of a release archive, which is not stable byte for byte; a commit id alone, which trusts the source; no commit, which keeps a project installed from the tip of main waiting for a release; a warning in place of the refusal.
**Consequences.** Every clone and CI set a source that is not the public one. An install with local edits must move to a release, or name a source that has it, before it switches. Switching needs the network or a local clone.
**Evidence.** `test_pinned_framework.py`, `test_pinned_project.py`; a scratch run by the coordinator, 2026-12-23: a source without the version was refused with nothing changed, and a changed release was refused before any of it ran.
**Links.** RV-374, ADR-0009
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision, before the merge), both parts.

**Update 2026-12-24 (RV-396, decided by the human).** A pin with a commit runs, and is written, only when the clone or CI names its source (`ravdo.source`, `RAVDO_SOURCE`). GitHub serves commits at a repository's public address that only a fork or pull request has, so such a pin could pass off unreviewed code as ravdo's. Naming the public address counts and accepts any commit it serves. Released in v0.5.1; advisory GHSA-5pfw-q59c-h4hh.
