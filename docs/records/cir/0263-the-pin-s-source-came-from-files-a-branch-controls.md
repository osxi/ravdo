---
id: doc-cir-263
title: 'CIR-0263: The pin''s source came from files a branch controls'
type: other
created_date: '2026-12-24'
---

# CIR-0263: The pin's source came from files a branch controls

RV-396 was filed only as "a pin with a commit needs a named source". The reason stayed out of the
public task, commits and docs until v0.5.1 was out (CDR-0046, update of 2026-12-24; advisory
GHSA-5pfw-q59c-h4hh). The work also closed a second hole that the task did not name.

- **What happened.** The source lookup ran `git config --local` inside `.ravdo/` and trusted git's own
  search for a repository. A branch that tracks the files of a bare repository there could supply
  `ravdo.source` itself, also for a pin without a commit.
- **Fix.** The launcher finds the real `.git` first and reads only that repository's config.
- **Lesson.** Never let git look for its repository from inside a folder that holds tracked,
  unreviewed files.

## Integration notes (coordinator)

- The merge was held locally and pushed with the release commit, after a macOS runner had become
  available, so that the fix was public for minutes and not hours before the tag.
- From the public release: a fresh install, an upgrade from v0.5.0, a pinned upgrade, the refusal and
  both ways out of it worked, and the guide's command printed the pinned checksum.
