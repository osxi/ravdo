---
id: doc-cir-164
title: 'CIR-0164: RV-244: worker approve escalates a sed script that can run a command or touch a file'
type: other
created_date: '2026-11-28'
---

# CIR-0164: RV-244: worker approve escalates a sed script that can run a command or touch a file

Worker: claude sonnet high.

Status: done 2026-11-28 · Tasks: RV-244 · Decisions: CDR-0011 (accepted 2026-11-28) · Commits: 1dbd4f4, 69431bd, c8f6896

**Scope / outcome.** `worker approve` escalates a `sed` command that could run a command or read or
write a file; `sed -n '1e git push' notes.txt` no longer skips the deny rules by being allowed.

**Changes** (significant only). `approvals.py`: `sed_risk()` allowlist for options and scripts.
Tests, `worker-approvals.md`, CHANGELOG, records index sync.

**Verification** RED: 46 failures. GREEN: 13 modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (380s)`. Seeded differential against GNU sed 4.9 sandbox:
no hole in 12,000 script runs and 15,000 argument runs. Not verified: BSD and busybox sed.

**Deviations.** `s///`, `{}` and other harmless forms escalate; the check applies under any allow
rule.

**Discoveries and limits.** GNU sed keeps a `/` inside `[...]` in a regex; the policy ends the
regex earlier, which only escalates more. A script starting with `/` was already denied as an
outside path. File-name globs that become options remain open (RV-245).

**Follow-ups** (task ids). RV-254 (PRC-101), RV-255 (PRC-102); RV-245 already filed.

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker approve <agent>` (and `worker watch`) uses the check by default.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (coordinator); pushed. CDR candidate promoted to CDR-0011 (proposed): the allowlist narrows configured sed rules and escalates common s///p lines, which the human should judge. RV-244 labeled review-debt until then. Follow-up ids renumbered from PRC-097/098 (taken by RV-250/251).
