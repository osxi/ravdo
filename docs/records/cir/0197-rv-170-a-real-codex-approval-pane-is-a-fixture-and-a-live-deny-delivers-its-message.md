---
id: doc-cir-197
title: 'CIR-0197: RV-170: a real Codex approval pane is a fixture and a live deny delivers its message'
type: other
created_date: '2026-12-06'
---

# CIR-0197: RV-170: a real Codex approval pane is a fixture and a live deny delivers its message

Worker: claude sonnet medium.

Status: done 2026-12-06 · Tasks: RV-170 · Decisions: none · Commits: d9382af

**Scope / outcome.** A real Codex approval pane (0.172, gpt-6.1-sol) is captured, scrubbed and used as a test fixture, and a live `worker approve --deny` on real Herdr delivered its guidance message after the key; before, Codex fixtures were hand-written and the wait-before-message fix had run only against a fake Herdr.

**Changes** (significant only). `tests/fixtures/approval-panes/codex-real-git-add.txt`; one test in `test_approvals.py`. No parser or launcher change: the parser already read the real pane, including its `Environment: local` line.

**Verification** Live, in a detached ravdo worktree under the trusted folder: Esc skipped the Codex update prompt; Codex asked to run `git add README.md`; `worker approve --deny` printed `answered: deny (key esc)`, the pane showed "You canceled the request", and the guidance arrived and was answered. Worker `check --jobs 4`: `All checks passed. (682s)`. RED not capturable: the new test passed at once. Not verified: the Codex "always" key, a live Claude deny.

**Deviations.** Codex 0.172 refuses `-a untrusted`; the capture used `-a on-request -s read-only`. The policy allowed `git add README.md`, so `--deny` was forced.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: test evidence only; `worker approve` with the bundled Herdr launcher is unchanged.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Hosted CI passed. Fixture checked: no paths or personal data. CDR candidates: none.
