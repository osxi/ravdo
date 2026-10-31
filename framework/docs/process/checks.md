# Wording and hotspot checks

These framework checks run before the project's parallel jobs in `ravdo check`.
They also have standalone commands: `.ravdo/ravdo spelling` and `.ravdo/ravdo hotspots`.

```toml
[project]
spelling = "en-US"  # default: "off"

[spelling]
scan_dirs = ["src", "docs"]  # default: ["."]

[hotspots.files]
"src/entry.py" = 250
```

The spelling check uses the explicit British-to-US word pairs in
`lib/ravdo/spelling.py`. It is a bounded wording lint, not a dictionary of all English
words. Matching ignores case and requires a nonletter boundary, so it also catches
words separated by underscores or hyphens. It checks file basenames and UTF-8 text
in git-tracked and untracked, unignored files under `scan_dirs`. Directory paths
are relative to the project root. Binary content and symbolic links are skipped.

`docs/records/` and `backlog/` are exempt, including their file names: historical
records and task quotations should remain intact. A line containing `spelling-ok`
is exempt, for example a fixture or a quoted external identifier. File names have
no inline exemption. Diagnostics show `file:line: word -> replacement`; line 0
identifies a file name. The check is added only when `project.spelling = "en-US"`.

Hotspot budgets count physical lines, including blank and comment lines. A final
line without a newline counts too. A file exactly at its budget passes; an
oversized file reports its path, line count and budget. Missing or unreadable files
fail, as do budgets that are not nonnegative integers. An empty `hotspots.files`
table adds no step to `check`. Both standalone commands return a nonzero exit code
when they find issues.
