"""Line and branch coverage of the framework: `.ravdo/ravdo test --full --coverage <venv>`.

    [--coverage-out DIR]      where the results go (default reports/coverage)
    [--coverage-base FILE]    a coverage.json to compare with; a module that got worse fails the run
    [module ...]              only these test modules

`<venv>` is a virtual environment with coverage.py (CONTRIBUTING.md); nothing here needs it
otherwise. Child processes count, and so do the copies of the framework that tests install as
`.ravdo/`: they are combined with the files they were copied from.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CONFIG = """[run]
branch = True
parallel = True
data_file = {out}/data/c
include =
    */lib/ravdo/*
    */presets/*/*
    */plugins/ravdo-*
    */framework/ravdo
    */.ravdo/ravdo
disable_warnings = no-data-collected,module-not-measured,couldnt-parse,no-ctracer
[paths]
framework =
    {repo}/framework
    */.ravdo
    */framework
[report]
ignore_errors = True
"""


def take(args: list[str], flag: str) -> str:
    """The value after `flag`, both removed from `args`; "" without the flag."""
    if flag not in args:
        return ""
    at = args.index(flag)
    if at + 1 == len(args):
        sys.exit(f"{flag} needs a value")
    value = args[at + 1]
    del args[at : at + 2]
    return value


def hook(venv: Path) -> None:
    """Make every Python of the venv start coverage; recent coverage versions install this."""
    for site in venv.glob("lib/python3*/site-packages"):
        if not list(site.glob("*cov*.pth")):
            (site / "ravdo_cov.pth").write_text("import coverage; coverage.process_startup()\n")


def missing(entry: dict) -> tuple[int, int]:
    return entry["summary"]["missing_lines"], entry["summary"]["missing_branches"]


def share(summary: dict) -> tuple[float, float]:
    """Covered lines and branches as fractions; a file without any counts as covered."""
    lines, branches = summary["num_statements"], summary["num_branches"]
    return (
        summary["covered_lines"] / lines if lines else 1.0,
        summary["covered_branches"] / branches if branches else 1.0,
    )


def worse(base: dict, now: dict) -> list[str]:
    """One line per module, and for the total, whose share of lines or branches is lower."""
    out = []
    pairs = [(name, base["files"][name]["summary"]) for name in sorted(base["files"])]
    for name, old in [*pairs, ("TOTAL", base["totals"])]:
        found = now["totals"] if name == "TOTAL" else now["files"].get(name, {}).get("summary")
        if found is None:
            out.append(f"{name}: not measured")
        elif any(new < was for new, was in zip(share(found), share(old), strict=True)):
            out.append(
                f"{name}: missing {old['missing_lines']} -> {found['missing_lines']} of "
                f"{found['num_statements']} lines, {old['missing_branches']} -> "
                f"{found['missing_branches']} of {found['num_branches']} branches"
            )
    return out


def main(args: list[str]) -> int:
    venv = Path(take(args, "--coverage")).resolve()
    out = Path(take(args, "--coverage-out") or REPO / "reports" / "coverage").resolve()
    base = take(args, "--coverage-base")
    tool = venv / "bin" / "coverage"
    if not tool.is_file():
        print(f"{venv} has no bin/coverage; CONTRIBUTING.md says how to make it", file=sys.stderr)
        return 2
    before = json.loads(Path(base).read_text(encoding="utf-8")) if base else None
    hook(venv)
    shutil.rmtree(out / "data", ignore_errors=True)
    (out / "data").mkdir(parents=True)
    rc = out / "rc"
    rc.write_text(CONFIG.format(out=out, repo=REPO), encoding="utf-8")
    env = {**os.environ, "PATH": f"{venv / 'bin'}{os.pathsep}{os.environ['PATH']}"}
    python = str(venv / "bin" / "python3")
    ran = subprocess.run(
        [python, str(REPO / "tests" / "run.py"), *args],
        cwd=REPO,
        env={**env, "COVERAGE_PROCESS_START": str(rc)},
    ).returncode
    for step in (["combine", "-q"], ["json", "-q", "-o", str(out / "coverage.json")]):
        more = [str(out / "data")] if step[0] == "combine" else []
        subprocess.run([str(tool), *step, f"--rcfile={rc}", *more], cwd=REPO, env=env, check=True)
    text = subprocess.run(
        [str(tool), "report", f"--rcfile={rc}", "--precision=1"],
        cwd=REPO, env=env, check=True, capture_output=True, text=True,
    ).stdout  # fmt: skip
    (out / "report.txt").write_text(text, encoding="utf-8")
    shutil.rmtree(out / "data")
    now = json.loads((out / "coverage.json").read_text(encoding="utf-8"))
    total = now["totals"]
    print(
        f"coverage: {total['covered_lines']} of {total['num_statements']} lines, "
        f"{total['covered_branches']} of {total['num_branches']} branches ({out / 'report.txt'})"
    )
    lower = worse(before, now) if before else []
    for line in lower:
        print(f"lower    {line}")
    return ran or int(bool(lower))
