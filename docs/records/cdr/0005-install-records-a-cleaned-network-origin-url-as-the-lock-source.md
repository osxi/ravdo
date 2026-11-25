---
id: decision-cdr-5
title: 'CDR-0005: Install records a cleaned network origin URL as the lock source'
date: '2026-11-24'
status: accepted
---

# CDR-0005: Install records a cleaned network origin URL as the lock source

Status: accepted

**Context.** doctor's newer-release check needs a URL source in `.ravdo/lock.json`, but `init` and `install.sh` always record `source: local`, so a fresh install prints `skipped` until the first `upgrade --from <url>` (RV-130). ADR-0002 keeps the lock free of paths, and a remote URL can carry credentials or a home path.

**Decision.** When ravdo is installed from a git checkout, the lock's `source` is the checkout's `origin` URL, but only when that URL is a network URL: `https://`, `ssh://`, or scp-style `user@host:path`. For an https URL all userinfo is stripped (`user:token@` is dropped), and so are any query and fragment. An ssh user name (such as `git@`) is kept, since it is not a secret. A `file://` URL, a filesystem path, a missing origin, or anything that doesn't parse records `local`, as today. No config key and no migration; an existing lock keeps its source until the next upgrade.

**Consequences.** A fresh install from a clone of a hosted repo gets a working newer-release line in doctor. The lock now names a hosting URL, which is public information for a public repo but reveals the remote for a private one. Credentials and local paths never reach the lock. Alternatives considered: keep `local` (doctor stays `skipped` until the first upgrade); record the raw origin (could leak tokens or home paths); a ravdo.toml key the human fills in (one more setup step).

**Links.** ADR-0002, RV-130, RV-5, framework/lib/ravdo/lock.py, framework/lib/ravdo/install.py, install.sh.

**Acceptance.** Decided by the human 2026-11-24 (coordinator prompt): record a cleaned network URL. Implementation: RV-130.
