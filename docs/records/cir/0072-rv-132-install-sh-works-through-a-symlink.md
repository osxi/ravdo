---
id: doc-cir-72
title: 'CIR-0072: RV-132 install.sh works through a symlink'
type: other
created_date: '2026-11-24'
---

# CIR-0072: RV-132 install.sh works through a symlink

Status: done 2026-11-24 · Tasks: RV-132 · Decisions: none · Commits: 74c8c6f

**Scope / outcome.** `install.sh` found its checkout from `$0`, so `ln -s <checkout>/install.sh ~/bin/x; x dir --yes` stopped with "cannot find framework/ravdo". It now follows its own chain of symlinks in plain POSIX sh (`readlink` without `-f`, which macOS lacks), resolving a relative target against the link's directory, for up to 40 hops. The tests now run under dash as well.

**Changes** (significant only). install.sh, tests/test_install_script.py (absolute link, relative chain, install and refusal under dash), README.md, framework/CHANGELOG.md (coordinator).

**Verification** Worker `check --jobs 4`: All checks passed (231s). Coordinator `worker finish` `check --full`: All checks passed (220s). Not verified: macOS /bin/sh with BSD readlink; a link reached by bare name through PATH; a link in a folder with spaces.

**Deviations.** Two dash tests were added instead of running the whole module under dash; on this machine /bin/sh is dash already. The worker left the changelog alone; the coordinator added the Unreleased line.

**Discoveries and limits.** None.

**Follow-ups** (task ids). RV-150 (verify on macOS).

## Implementation notes (worker)

Worker: claude haiku effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Reachable: yes, any symlinked invocation of install.sh.
