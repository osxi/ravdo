---
id: doc-cir-155
title: 'CIR-0155: RV-224: the changelog guard ignores headings in code fences and HTML comments'
type: other
created_date: '2026-11-28'
---

# CIR-0155: RV-224: the changelog guard ignores headings in code fences and HTML comments

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-224 · Decisions: None (fail-closed choice below) · Commits: 6ffd61d, c83dd31

**Scope / outcome.** A `## ` line inside a closed code fence or HTML comment that opens at the start
of a line is not a heading for the changelog guard, so an example `## Unreleased` there no longer
fails `check`.

**Changes** (significant only). `changelog_check.headings()` and `closes()`, used by both
`problems` (heading rules) and `releases` (tag comparison); tests; `checks.md`; CHANGELOG.

**Verification** RED: 15 failures, then 1 more for a list-item fence left open. GREEN: 12 related
modules under `test --full`; worker `check --jobs 4`: `All checks passed. (171s)`; coordinator
`check --full`: `All checks passed. (214s)`. Not verified: a Markdown parser comparison, real
downstream changelogs, non-Linux.

**Deviations.** Fail closed: only closed column-0 blocks hide headings; a column-0 block left open
at the end makes every `## ` line count; an indented or list-item block hides nothing. A fenced or
commented `## ` line no longer ends a version section, so those lines are now compared with the tag.

**Discoveries and limits.** Two stray fence markers can still hide a tagged release heading, whose
section is then not compared. RV-228 reads sections from `releases()`.

**Follow-ups** (task ids). PRC-090 (RV-240).

## Implementation notes (worker)

Reachable through normal `check`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. The worker's follow-up reused PRC-088;
renumbered to PRC-090 before filing.
