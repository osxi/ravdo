---
id: doc-cir-78
title: 'CIR-0078: Install records a cleaned origin URL as the lock source'
type: other
created_date: '2026-11-24'
---

# CIR-0078: Install records a cleaned origin URL as the lock source

Status: done 2026-11-24 · Tasks: RV-130 · Decisions: CDR-0005, ADR-0002 · Commits: aac82ee

**Scope / outcome.** Install (both `install.sh` and `ravdo init`) now records the checkout's cleaned network `origin` URL as the lock source (CDR-0005), so a fresh install gets a working newer-release check in doctor. Credentials, query, fragment and local paths never reach the lock. A `file://` URL, a path or a missing origin still records `local`.

**Changes** (significant only). framework/lib/ravdo/lock.py (`clean_origin`, `origin_source`), install.py, privacy_scan.py (the lock's `"source"` line may carry an ssh user), tests/test_lock_origin.py, tests/test_privacy_scan.py.

**Verification** Unit tests for URL cleaning, written first. Worker fast check passed. `worker finish`: `check --full` All checks passed (215s). Coordinator end to end: `install.sh` from the branch into a scratch repo recorded the scp-style origin, `doctor` printed the newest-release line instead of skipped, and the install's privacy scan was clean.

**Deviations.** The privacy-scan exemption was outside the named files, but an scp-style origin would otherwise fail `check` in the installed project; it is limited to one line of one file. `ssh://` passwords are dropped. `http://` records `local`, because CDR-0005 lists https only.

**Discoveries and limits.** `upgrade` with no `--from` now fetches from the recorded URL instead of refusing, as CDR-0005 intends. Existing locks keep `local` until their next upgrade.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, on every fresh install from a clone with a network origin.
