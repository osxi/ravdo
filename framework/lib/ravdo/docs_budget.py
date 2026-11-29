"""Word budgets for agent entry docs, handoffs, CIRs and normalized task bodies."""

from . import adapter, blocks, board, board_backend, init, records_store, recordshape
from .config import Config


def _own_claude_md(cfg: Config, rel: str) -> bool:
    """Whether a non-UTF-8 document is the project's own: a CLAUDE.md without a ravdo block in a
    project without claude, which upgrade leaves alone too (upgrade.block_files)."""
    if rel != "CLAUDE.md" or rel in init.agent_files(cfg.get("project", "agents")):
        return False
    try:
        return not blocks.mentions((cfg.root / rel).read_bytes(), blocks.MD)
    except OSError:
        return False


def main(cfg: Config) -> int:
    budgets = cfg.get("docs_budget")
    if not isinstance(budgets, dict):
        print("docs budget: expected a table")
        return 1
    invalid = [
        key
        for key, value in budgets.items()
        if not isinstance(value, int) or isinstance(value, bool) or value < 0
    ]
    for key in invalid:
        print(f"{key}: docs budget must be a nonnegative integer")
    if invalid:
        return 1
    hits = 0

    def measure(label, body, kind):
        nonlocal hits
        size = len(body.split())
        if size > budgets[kind]:
            print(f"{label}: {size} words exceeds {kind} budget {budgets[kind]}")
            hits += 1

    groups = {
        "entry": [cfg.root / name for name in ("AGENTS.md", "CLAUDE.md")],
        "handoff": sorted((cfg.root / "reports").rglob("*handoff*.md")),
    }

    def measure_file(path, kind):
        nonlocal hits
        if not path.exists() or path.is_symlink():
            return
        rel = path.relative_to(cfg.root).as_posix()
        try:
            measure(rel, path.read_text(encoding="utf-8"), kind)
        except (OSError, UnicodeError) as err:
            if isinstance(err, UnicodeError) and _own_claude_md(cfg, rel):
                return
            print(f"{rel}: cannot read document for {kind} budget")
            hits += 1

    for kind, paths in groups.items():
        for path in paths:
            measure_file(path, kind)
    try:
        store = records_store.resolve(cfg)
        for rec in store.call("list", "cir")["records"]:
            if "path" in rec:  # a file-backed store: measure the document itself
                measure_file(cfg.root / rec["path"], "cir")
            else:
                body = store.call("get", rec["id"])["record"]["body"]
                measure(recordshape.label(rec), body, "cir")
    except adapter.AdapterError as err:
        print(f"docs budget: {err}")
        hits += 1
    try:
        for task_id, task in sorted(board.load(cfg.root, include_drafts=True).items()):
            measure(task_id, task["body"], "task_description")
    except board_backend.BackendError as err:
        print(f"docs budget: {err}")
        hits += 1
    print(f"docs budget: {hits} issue(s)" if hits else "docs budget: clean")
    return int(hits > 0)
