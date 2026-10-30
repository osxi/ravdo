"""Project-specific telemetry constants, all derived from ravdo.toml."""

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from ..config import Config

SAFE_LABEL = re.compile(r"^[A-Za-z0-9][\w.:\-\[\]]{0,59}$")


def label(value) -> str:
    """A model/effort/name label if it is a short plain token, else 'unknown'."""
    return value if isinstance(value, str) and SAFE_LABEL.match(value) else "unknown"


def git(root: Path, *args: str) -> str:
    try:
        res = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return ""
    return res.stdout if res.returncode == 0 else ""


@dataclass
class Settings:
    root: Path
    prefix: str
    branch_re: re.Pattern
    merge_re: str  # contains {id}
    done_re: str
    base_branch: str
    categories: dict
    subsystems: dict
    hotspots: list
    trees: list = field(default_factory=list)

    def task_from_branch(self, branch) -> str | None:
        m = self.branch_re.match(branch) if isinstance(branch, str) else None
        return f"{self.prefix}-{int(m.group('n'))}" if m else None

    def current_task(self) -> str | None:
        return self.task_from_branch(git(self.root, "rev-parse", "--abbrev-ref", "HEAD").strip())

    def worktrees(self) -> list[Path]:
        """The main checkout and every worktree of it, resolved."""
        if not self.trees:
            paths = [self.root]
            for line in git(self.root, "worktree", "list", "--porcelain").splitlines():
                if line.startswith("worktree "):
                    paths.append(Path(line[9:]))
            self.trees = list(dict.fromkeys(p.resolve() for p in paths))
        return self.trees

    def owns(self, cwd) -> bool:
        """True when `cwd` is this project's main checkout or a worktree of it (or inside one)."""
        if not isinstance(cwd, str) or not cwd:
            return False
        here = Path(cwd).resolve()
        return any(here == t or t in here.parents for t in self.worktrees())

    def task_meta(self, task: str) -> dict:
        """Category (roadmap prefix of the title) and size label from the task file."""
        meta = {"category": "unknown", "size": "unknown"}
        for path in sorted((self.root / "backlog" / "tasks").glob(f"{task.lower()}[ -]*.md")):
            text = path.read_text(encoding="utf-8", errors="replace")
            m = re.search(r"^title:.*?\[([A-Z]+)-\d+\]", text, re.M)
            if m and m.group(1) in self.categories:
                meta["category"] = m.group(1)
            m = re.search(r"^\s*-\s*size-([A-Za-z]+)\s*$", text, re.M)
            if m:
                meta["size"] = m.group(1).upper()
            break
        return meta


def load(cfg: Config) -> Settings:
    prefix = cfg.prefix
    tel = cfg.get("telemetry", default={})
    default_re = rf"^feat/{re.escape(prefix.lower())}-(?P<n>\d+)(?:-|$)"
    return Settings(
        root=cfg.root,
        prefix=prefix,
        branch_re=re.compile(tel.get("branch_regex") or default_re, re.I),
        merge_re=tel.get("merge_subject", r"^Merge .*\b{id}\b"),
        done_re=tel.get("done_subject", r"^Done:? .*\b{id}\b"),
        base_branch=tel.get("base_branch", "main"),
        categories=cfg.get("board", "roadmap_categories", default={}),
        subsystems=tel.get("subsystems", {}),
        hotspots=list(cfg.get("hotspots", "files", default={})),
    )
