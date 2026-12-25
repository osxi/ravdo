---
id: decision-cdr-56
title: 'CDR-0056: Init pins from the cache only with the release tag'
date: '2026-12-24'
status: accepted
---

# CDR-0056: Init pins from the cache only with the release tag

Status: accepted

**Context.** `init` pins a new project, so it needs proof that other clones can get the same files. CDR-0046 asks the source each time, which fails without a network although the release is in the cache.
**Decision.** `init` skips the source only when the cache has the checkout's files and the checkout's own `v<version>` tag has the same ones. Otherwise it asks the source, and refuses before it writes anything when that fails.
**Rationale.** The cache also holds commits that are no release and does not say which is which. A pin made from one would fail in every other clone.
**Alternatives.** Trust the checksum alone; mark releases in the cache, which older launchers do not do.
**Consequences.** Narrows CDR-0046 for `init` only. A tag that exists only locally counts too. From a downloaded archive, which has no tag, `init` always asks the source.
**Evidence.** `CacheTest` in `test_init_framework.py`; the coordinator ran `init` with an unreachable source, with an empty and with a filled cache.
**Links.** RV-400, ADR-0011, CDR-0046
**Acceptance.** The human accepted ADR-0011 on 2026-12-24 and left its mechanics to the task.
