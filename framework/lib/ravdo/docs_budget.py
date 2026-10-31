"""Word budgets for agent entry docs, handoffs, CIRs and normalized task bodies."""

from . import board, board_backend
from .config import Config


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
        "cir": sorted((cfg.root / "docs/records/cir").glob("*.md")),
    }
    for kind, paths in groups.items():
        for path in paths:
            if not path.exists() or path.is_symlink():
                continue
            rel = path.relative_to(cfg.root).as_posix()
            try:
                measure(rel, path.read_text(encoding="utf-8"), kind)
            except (OSError, UnicodeError):
                print(f"{rel}: cannot read document for {kind} budget")
                hits += 1
    try:
        for task_id, task in sorted(board.load(cfg.root, include_drafts=True).items()):
            measure(task_id, task["body"], "task_description")
    except board_backend.BackendError as err:
        print(f"docs budget: {err}")
        hits += 1
    print(f"docs budget: {hits} issue(s)" if hits else "docs budget: clean")
    return int(hits > 0)
