"""ADR/CDR/CIR records: scaffold, link into Backlog.md's Decisions/Documents views, and validate.

Sources of truth stay in docs/records/{adr,cdr,cir}; docs/records/README.md is a generated index. Each record carries a small Backlog.md-compatible
frontmatter header, and a relative symlink in backlog/decisions (ADR, CDR) or backlog/docs (CIR)
makes it browsable in `backlog browser` with no copying. See docs/process/records.md.
"""

import datetime
import re
import sys
from pathlib import Path

STATUSES = {"proposed", "accepted", "superseded", "deprecated", "rejected"}
KINDS = {
    "adr": {"dir": "docs/records/adr", "link_dir": "backlog/decisions", "prefix": "decision-adr-"},
    "cdr": {"dir": "docs/records/cdr", "link_dir": "backlog/decisions", "prefix": "decision-cdr-"},
    "cir": {"dir": "docs/records/cir", "link_dir": "backlog/docs", "prefix": "doc-cir-"},
}
FILE_RE = re.compile(r"^(\d{4})-[a-z0-9][a-z0-9-]*\.md$")


def parse(text: str) -> tuple[dict, str]:
    """Split simple `key: value` frontmatter from the body. Returns ({}, text) if absent."""
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}, text
    meta = {}
    for line in text[4:end].splitlines():
        key, _, value = line.partition(":")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] == "'":
            value = value[1:-1].replace("''", "'")
        meta[key.strip()] = value
    return meta, text[end + 5 :]


def quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def header(kind: str, number: int, title: str, status: str, date: str) -> str:
    rid = f"{KINDS[kind]['prefix']}{number}"
    if kind == "cir":
        fields = [
            ("id", rid),
            ("title", quote(title)),
            ("type", "other"),
            ("created_date", quote(date)),
        ]
    else:
        fields = [("id", rid), ("title", quote(title)), ("date", quote(date)), ("status", status)]
    return "---\n" + "".join(f"{k}: {v}\n" for k, v in fields) + "---\n"


def records(kind: str, root: Path):
    """Yield (number, path) for the linkable records of a kind, sorted."""
    folder = root / KINDS[kind]["dir"]
    for path in sorted(folder.glob("*.md")) if folder.is_dir() else []:
        m = FILE_RE.match(path.name)
        number = int(m.group(1)) if m else -1
        yield number, path


def link_dir(kind: str, number: int) -> str:
    return KINDS[kind]["link_dir"]


def link_name(kind: str, number: int, title: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9 ._-]+", "", title).strip()
    return f"{KINDS[kind]['prefix']}{number} - {slug}.md"


def validate(root: Path) -> list[str]:
    problems = []
    wanted = {}
    for kind, info in KINDS.items():
        seen = set()
        for number, path in records(kind, root):
            rel = path.relative_to(root).as_posix()
            if number < 0:
                problems.append(f"{rel}: file name must be NNNN-kebab-title.md")
                continue
            if number in seen:
                problems.append(f"{rel}: duplicate number {number:04d}")
            seen.add(number)
            meta, body = parse(path.read_text(encoding="utf-8"))
            if not meta:
                problems.append(
                    f"{rel}: missing frontmatter (.ravdo/ravdo records new ... or copy a template)"
                )
                continue
            if meta.get("id") != f"{info['prefix']}{number}":
                problems.append(
                    f"{rel}: id must be {info['prefix']}{number}, got {meta.get('id')!r}"
                )
            if not meta.get("title"):
                problems.append(f"{rel}: missing title")
                continue
            if kind != "cir":
                status = meta.get("status", "")
                if status not in STATUSES:
                    problems.append(f"{rel}: frontmatter status must be one of {sorted(STATUSES)}")
                m = re.search(r"^Status:\s*(\w+)", body, re.M)
                if m and m.group(1).lower() != status:
                    problems.append(
                        f"{rel}: body Status '{m.group(1)}' disagrees with frontmatter '{status}'"
                    )
                for sup in re.findall(r"superseded by (ADR|CDR)-(\d{4})", body):
                    if not any(
                        p.name.startswith(sup[1] + "-") for _, p in records(sup[0].lower(), root)
                    ):
                        problems.append(f"{rel}: superseded-by target {sup[0]}-{sup[1]} not found")
            wanted[(root / link_dir(kind, number) / link_name(kind, number, meta["title"]))] = path
    for link, target in wanted.items():
        if not link.is_symlink() or link.resolve() != target.resolve():
            problems.append(
                f"missing Backlog link {link.relative_to(root).as_posix()} (run: .ravdo/ravdo records sync)"
            )
    for folder_rel in {i["link_dir"] for i in KINDS.values()}:
        folder = root / folder_rel
        for link in sorted(folder.glob("*")) if folder.is_dir() else []:
            if link.is_symlink() and link not in wanted:
                problems.append(
                    f"stale Backlog link {link.relative_to(root).as_posix()} (run: .ravdo/ravdo records sync)"
                )
    index = root / INDEX
    if not index.exists() or index.read_text(encoding="utf-8") != index_text(root):
        problems.append(f"{INDEX} is stale (run: .ravdo/ravdo records sync)")
    return problems


INDEX = "docs/records/README.md"
INDEX_HEAD = """# Records index

Generated by `.ravdo/ravdo records sync`; do not edit by hand. What the record kinds mean and
when to write one: `docs/process/records.md`.
"""


def index_text(root: Path) -> str:
    out = [INDEX_HEAD]
    for kind, title in (
        ("adr", "Architecture decisions"),
        ("cdr", "Change decisions"),
        ("cir", "Change implementation records"),
    ):
        out.append(f"\n## {title}\n")
        for _number, path in records(kind, root):
            meta, _ = parse(path.read_text(encoding="utf-8"))
            status = f" ({meta['status']})" if meta.get("status") else ""
            out.append(f"- [{meta.get('title', path.name)}]({kind}/{path.name}){status}")
        out.append("")
    return "\n".join(out)


def sync(root: Path) -> int:
    """Create missing links, replace wrong ones, remove stale ones, rewrite the index. Returns changes."""
    changes = 0
    index = root / INDEX
    text = index_text(root)
    if not index.exists() or index.read_text(encoding="utf-8") != text:
        index.parent.mkdir(parents=True, exist_ok=True)
        index.write_text(text, encoding="utf-8")
        changes += 1
    wanted = {}
    for kind in KINDS:
        for number, path in records(kind, root):
            meta, _ = parse(path.read_text(encoding="utf-8"))
            if number >= 0 and meta.get("title"):
                wanted[root / link_dir(kind, number) / link_name(kind, number, meta["title"])] = (
                    path
                )
    for folder_rel in {i["link_dir"] for i in KINDS.values()}:
        folder = root / folder_rel
        if folder.is_dir():
            for link in folder.glob("*"):
                if link.is_symlink() and link not in wanted:
                    link.unlink()
                    changes += 1
    for link, target in wanted.items():
        if link.is_symlink() and link.resolve() == target.resolve():
            continue
        link.parent.mkdir(parents=True, exist_ok=True)
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to(
            Path(*[".."] * len(link.parent.relative_to(root).parts)) / target.relative_to(root)
        )
        changes += 1
    return changes


def new(kind: str, title: str, root: Path, today: str | None = None, prefix: str = "AB") -> Path:
    numbers = [n for n, _ in records(kind, root)]
    number = max(numbers + [0]) + 1
    date = today or datetime.date.today().isoformat()
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    path = root / KINDS[kind]["dir"] / f"{number:04d}-{slug}.md"
    label = f"{kind.upper()}-{number:04d}"
    if kind == "cir":
        body = (
            f"# {label}: {title}\n\nStatus: done {date} · Tasks: {prefix}-n · Decisions: ADR/CDR ids · Commits: abc1234\n\n"
            "**Scope / outcome.**\n\n**Changes** (significant only).\n\n**Verification** (commands and real results; not verified: ...)\n\n"
            "**Deviations.**\n\n**Discoveries and limits.**\n\n**Follow-ups** (task ids).\n\n"
            "## Implementation notes (worker)\n\n## Integration notes (coordinator)\n"
        )
        head = header(kind, number, f"{label}: {title}", "", date)
    else:
        alt = "**Alternatives.** \n" if kind == "adr" else ""
        body = (
            f"# {label}: {title}\n\nStatus: proposed\n\n**Context.** \n**Decision.** \n{alt}"
            f"**Consequences.** \n**Links.** {prefix}-n\n"
        )
        head = header(kind, number, f"{label}: {title}", "proposed", date)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head + "\n" + body, encoding="utf-8")
    sync(root)
    return path


def main(argv: list[str], root: Path, prefix: str = "AB") -> int:
    if argv[:1] == ["sync"]:
        print(f"records: {sync(root)} link change(s)")
        return 0
    if argv[:1] == ["check"]:
        problems = validate(root)
        for p in problems:
            print("records:", p)
        print("records: clean" if not problems else f"records: {len(problems)} problem(s)")
        return 1 if problems else 0
    if len(argv) >= 3 and argv[0] == "new" and argv[1] in KINDS:
        print(new(argv[1], " ".join(argv[2:]), root, prefix=prefix).relative_to(root))
        return 0
    print("usage: ravdo records sync | check | new <adr|cdr|cir> <title...>")
    return 2
