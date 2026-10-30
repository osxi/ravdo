"""`ravdo init`: put the framework into a project. Self mode serves the ravdo repo itself."""

import sys
from pathlib import Path

from . import blocks, config, records

FRAMEWORK = Path(__file__).resolve().parents[2]  # framework/ (or .ravdo/ resolved)
REPO = FRAMEWORK.parent  # the ravdo repo, which holds scaffold/ (absent in installed projects)


def version() -> str:
    return (FRAMEWORK / "VERSION").read_text(encoding="utf-8").strip()


def template(name: str) -> str:
    return (FRAMEWORK / "templates" / "blocks" / name).read_text(encoding="utf-8")


def scaffold(name: str) -> str:
    return (REPO / "scaffold" / name).read_text(encoding="utf-8")


def apply_blocks(root: Path, cfg: config.Config) -> list[str]:
    """Write or refresh the managed blocks. Returns the files that changed."""
    values = {
        "version": version(),
        "prefix": cfg.prefix,
        "debt_label": cfg.get("gates", "debt_label"),
    }
    changed = []
    title = f"# AGENTS.md\n\nRules for any AI agent or human working in {cfg.get('project', 'name')}.\n\n"
    agents = root / "AGENTS.md"
    fresh = not agents.exists()
    if blocks.upsert(agents, blocks.MD, blocks.render(template("agents.md"), **values), title):
        changed.append("AGENTS.md")
    if fresh:
        with agents.open("a", encoding="utf-8") as fh:
            fh.write(scaffold("AGENTS.project.md"))
    if blocks.upsert(
        root / "CLAUDE.md", blocks.MD, blocks.render(template("claude.md"), **values), "# CLAUDE.md\n\n"
    ):
        changed.append("CLAUDE.md")
    if blocks.upsert(root / ".gitignore", blocks.HASH, template("gitignore.txt")):
        changed.append(".gitignore")
    return changed


def write_if_missing(path: Path, text: str) -> bool:
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True


def init_self(root: Path) -> int:
    """The ravdo repo as a ravdo project: .ravdo is a relative symlink to framework/."""
    if not (root / "framework" / "VERSION").is_file():
        print(f"ravdo: {root} is not the ravdo repo (no framework/VERSION)", file=sys.stderr)
        return 1
    if not (root / config.CONFIG_NAME).is_file():
        print(f"ravdo: write {config.CONFIG_NAME} with [ravdo] mode = \"self\" first", file=sys.stderr)
        return 1
    link = root / ".ravdo"
    if not link.is_symlink() and not link.exists():
        link.symlink_to("framework")
    cfg = config.load(root)
    if not cfg.is_self:
        print('ravdo: ravdo.toml needs [ravdo] mode = "self" for init --self', file=sys.stderr)
        return 1
    created = apply_blocks(root, cfg)
    name, prefix = cfg.get("project", "name"), cfg.prefix
    files = {
        "docs/process/charter.md": scaffold("charter.md"),
        "docs/process/lessons.md": scaffold("lessons.md"),
        "docs/product/vision.md": scaffold("vision.md"),
        "backlog/config.yml": blocks.render(
            scaffold("backlog-config.yml"), name=name, prefix_lower=prefix.lower()
        ),
    }
    for path in sorted((REPO / "scaffold" / "backlog" / "milestones").glob("*.md")):
        files[f"backlog/milestones/{path.name}"] = path.read_text(encoding="utf-8")
    created += [rel for rel, text in files.items() if write_if_missing(root / rel, text)]
    for kind in records.KINDS.values():
        (root / kind["dir"]).mkdir(parents=True, exist_ok=True)
        (root / kind["link_dir"]).mkdir(parents=True, exist_ok=True)
    records.sync(root)
    print(f"ravdo: self-hosted at {root}; wrote {', '.join(created) or 'nothing new'}")
    return 0


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    root = Path(args[0]).resolve() if args else Path.cwd()
    if "--self" in argv:
        return init_self(root)
    print(
        "ravdo: installing into other projects is not built yet (board task INS-001); "
        "only `init --self` works so far",
        file=sys.stderr,
    )
    return 2
