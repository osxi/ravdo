---
id: decision-cdr-60
title: 'CDR-0060: The worker sandbox on macOS is supported with limits once launch is adapted'
date: '2026-12-27'
status: accepted
---

# CDR-0060: The worker sandbox on macOS is supported with limits once launch is adapted

Status: accepted

**Context.** ADR-0008 makes the OS sandbox the worker boundary and claims nothing outside Linux. On macOS launch refuses, so people there run workers with their own permissions. A probe on a real Mac tried each hold with and without its setting: `docs/research/2026-12-27-worker-sandbox-on-macos.md`.
**Decision.** Supported with limits, once launch is adapted. Until the follow-up ships, launch keeps refusing on macOS. The follow-up:

1. adds the worktree and the shared `.git` to `allowRead`, without which a worker cannot run at all;
2. denies `~/Library/Keychains` and the folders that exist in the shared temp folder at launch;
3. replaces the bubblewrap preflight with one for macOS;
4. first tests, with a throwaway keychain and a harmless program, whether a worker can read a Keychain item or start a program outside the sandbox (`launchctl`, `open`). If it can and no setting stops it, this record does not stand and macOS stays unsupported.

**Rationale.** All holds on files, git refs, home and the network worked, also against other letter case, links and replaced files. The two races Linux has (CDR-0035, CDR-0045) were not seen.
**Alternatives.** Not supported: leaves macOS workers with no boundary, though most of it works. Supported without limits: the shared temp folder and the untested Keychain rule it out.
**Consequences.** Limits to document: temp files of Claude Code sessions started later can be read and changed by a worker; `ps`, listening on a port and `mktemp` without a template fail, so some projects' tests do, this one's included.
**Links.** RV-390, ADR-0008, CDR-0035, CDR-0036, CDR-0045
**Acceptance.** Accepted as written by the human on 2026-12-27 (interactive decision, RV-390). The tests of point 4 ran the same day, after the answer: a worker reads a fake Keychain item, and denying `~/Library/Keychains` (point 2) stops it; `launchctl` and `open` start nothing. So the record stands. Follow-up: RV-424.
