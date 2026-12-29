"""Lightweight secret/PII scanner for repository files. Heuristic; not a guarantee.

Scans git-tracked and untracked-unignored files, also of a separate workflow repository (ADR-0009).
Allow a line with `# privacy-ok`.
"""

import os
import re
import subprocess
from collections.abc import Callable
from pathlib import Path

from . import pinned
from .config import Config

PATTERNS = {
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "AWS key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "GitHub token": re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
    "API key (sk-)": re.compile(r"(?<![A-Za-z0-9_-])sk-[A-Za-z0-9_-]{24,}"),
    "generic secret assignment": re.compile(
        r"(?i)(api[_-]?key|secret|passw(or)?d|token)\s*[:=]\s*[\"'][^\"']{12,}[\"']"
    ),
    "email address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "US phone": re.compile(r"\b\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b"),
    "SSN": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "home path": re.compile(r"/home/[a-z][a-z0-9_-]*(?:/|$)|/Users/[A-Za-z][^/\s]*/|C:\\Users\\"),
}
# Synthetic placeholders are fine.
HOME_ALLOW = re.compile(r"^/home/(user|example)(?:/|$)")
EMAIL_ALLOW = re.compile(r"@(example\.(com|org|net)|users\.noreply\.github\.com|anthropic\.com)$")
# What follows the host of an SSH git remote: ":owner/repo", or a quote closing a bare prefix.
REMOTE_PATH = re.compile(r""":(?:["'`]|[\w.-]+/[\w.-]+)""")
SSH_URL_PATH = re.compile(r"/[\w.-]+/[\w.-]+")
URL_USERINFO = re.compile(r"://[^\s/?#]*$")  # what precedes a password or token in a URL
EMAIL_HINT = (
    ' (if the address may stay, set allow_emails = ["<address or @domain>"] '
    "under [privacy] in ravdo.toml)"
)
SKIP_PREFIXES: tuple[str, ...] = ()  # project additions: [privacy] skip_prefixes
SKIP_SUFFIXES = (".png", ".jpg", ".ogg", ".wav", ".ttf", ".otf", ".import", ".uid", ".svg")


def files(root: Path, skip_prefixes: tuple[str, ...] = ()) -> list[str]:
    # -z: git quotes a name with non-ASCII letters, and no file has the quoted name.
    out = subprocess.run(
        ["git", "ls-files", "-z", "-co", "--exclude-standard"],
        cwd=root,
        capture_output=True,
        check=True,
    ).stdout
    return [f for f in os.fsdecode(out).split("\0") if f and scanned(f, skip_prefixes)]


def scanned(rel: str, skip_prefixes: tuple[str, ...]) -> bool:
    return (
        not rel.startswith(SKIP_PREFIXES + skip_prefixes)
        and not rel.endswith(SKIP_SUFFIXES)
        and not rel.endswith("/privacy_scan.py")
    )


class CannotList(Exception):
    """The files of the workflow folder are unknown, which is not the same as clean."""


def workflow_files(folder: Path, skip_prefixes: tuple[str, ...]) -> list[str]:
    """The files to scan in the workflow repository; CannotList when git cannot name them all."""
    # A git hook's GIT_DIR or GIT_INDEX_FILE would list the code repository here.
    env = {k: v for k, v in os.environ.items() if k not in pinned.entry.GIT_PLACES}

    def git(*args: str) -> str:
        try:
            done = subprocess.run(
                ["git", *args], cwd=folder, env=env, capture_output=True, check=False
            )
        except OSError as err:  # the folder is missing, for one
            raise CannotList(err.strerror or str(err)) from None
        if done.returncode:
            raise CannotList(os.fsdecode(done.stderr).strip() or f"git exit {done.returncode}")
        return os.fsdecode(done.stdout)

    # An outer repository may ignore the folder and would then list nothing.
    top = git("rev-parse", "--show-toplevel").removesuffix("\n")
    if Path(top).resolve() != folder.resolve():
        raise CannotList(f"it is not a repository of its own but part of {top}")
    # -z: git quotes a name with non-ASCII letters, and no file has the quoted name.
    out = git("ls-files", "-z", "-co", "--exclude-standard")
    return [f for f in out.split("\0") if f and scanned(f, skip_prefixes)]


def lock_source(rel: str, line: str) -> bool:
    """The lock's cleaned source line may carry an ssh user (`git@host:path`, CDR-0005)."""
    return rel == ".ravdo/lock.json" and line.startswith('  "source": ')


def allowed_email(line: str, m: re.Match, allow_emails: tuple[str, ...]) -> bool:
    """A placeholder or allowed address, or the `git@host` of an SSH git remote."""
    return bool(
        (
            m.group(0).startswith("git@")
            and (
                REMOTE_PATH.match(line, m.end())
                or (line[: m.start()].endswith("ssh://") and SSH_URL_PATH.match(line, m.end()))
            )
        )
        or EMAIL_ALLOW.search(m.group(0))
        or m.group(0).lower().endswith(allow_emails)
    )


def email_hint(line: str, pat: re.Pattern, allow_emails: tuple[str, ...]) -> str:
    """The setting to name, unless a reported match is a URL's credential (a secret)."""
    secret = any(
        URL_USERINFO.search(line, 0, m.start()) and not allowed_email(line, m, allow_emails)
        for m in pat.finditer(line)
    )
    return "" if secret else EMAIL_HINT


SK_AND_24 = re.compile(r"sk-[A-Za-z0-9_-]{24}")
QUOTED_12 = re.compile(r"[:=]\s*[\"'][^\"']{12}")
AROUND_AT = re.compile(r"[A-Za-z0-9._%+-]@[A-Za-z0-9.-]")
PHONE_END = re.compile(r"[-. ]\d{3}[-. ]\d{4}")
SSN_END = re.compile(r"-\d{2}-\d{4}")


def may_hold_private_key(text: str) -> bool:
    """Every match ends with this literal."""
    return "PRIVATE KEY-----" in text


def may_hold_aws_key(text: str) -> bool:
    """Every match starts with this literal."""
    return "AKIA" in text


def may_hold_github_token(text: str) -> bool:
    """Every match starts with `gh`, one of the rule's five letters and `_`."""
    return any(prefix in text for prefix in ("ghp_", "gho_", "ghu_", "ghs_", "ghr_"))


def may_hold_sk_key(text: str) -> bool:
    """Every match starts with `sk-` and at least 24 characters of the rule's class.

    What precedes the key is left to the rule.
    """
    return bool(SK_AND_24.search(text))


def may_hold_secret_assignment(text: str) -> bool:
    """Every match holds `:` or `=`, a quote and 12 characters that are not quotes.

    Only then is the slower rule itself tried on the whole text. That is necessary too: it has no
    anchor and looks at nothing around the match, so what it matches in a line it matches in the
    text. The rule ignores case beyond ASCII (U+017F is an `s`, U+212A a `k`), which a lowercase
    search for its words would miss.
    """
    return bool(QUOTED_12.search(text) and PATTERNS["generic secret assignment"].search(text))


def may_hold_email(text: str) -> bool:
    """Every match holds an `@` between a character of the local part and one of the domain."""
    return "@" in text and bool(AROUND_AT.search(text))


def may_hold_phone(text: str) -> bool:
    """Every match ends with a separator, three digits, a separator and four digits.

    `\\d` is the rule's own class: it also matches digits outside ASCII.
    """
    return bool(PHONE_END.search(text))


def may_hold_ssn(text: str) -> bool:
    """Every match ends with `-`, two digits, `-` and four digits, by the rule's own `\\d`."""
    return bool(SSN_END.search(text))


def may_hold_home_path(text: str) -> bool:
    """Every match starts with one of these literals, one for each alternative of the rule.

    The rule itself is no condition: its `$` is the end of a line only when it reads one line.
    """
    return any(start in text for start in ("/home/", "/Users/", "C:\\Users\\"))


CONDITIONS: dict[str, Callable[[str], bool]] = {
    "private key": may_hold_private_key,
    "AWS key": may_hold_aws_key,
    "GitHub token": may_hold_github_token,
    "API key (sk-)": may_hold_sk_key,
    "generic secret assignment": may_hold_secret_assignment,
    "email address": may_hold_email,
    "US phone": may_hold_phone,
    "SSN": may_hold_ssn,
    "home path": may_hold_home_path,
}


def rules_to_read(text: str) -> dict[str, re.Pattern]:
    """The rules that may match a line of `text`, in the order of PATTERNS.

    A condition must be necessary for its rule: false only when no line can match. It may hold
    without a match, since the rule still reads each line. A rule without one is always read.
    """
    return {
        name: pat
        for name, pat in PATTERNS.items()
        if name not in CONDITIONS or CONDITIONS[name](text)
    }


def scan(root: Path, rels: list[str], allow_emails: tuple[str, ...], where: str = "") -> int:
    """Print each finding, with `where` before the file's name; returns how many there are."""
    hits = 0
    for rel in rels:
        path = root / rel
        if not path.is_file() or path.is_symlink():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        rules = rules_to_read(text)
        if not rules:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if "privacy-ok" in line:
                continue
            for name, pat in rules.items():
                if name == "email address":
                    # Every match counts: an allowed one must not hide a later address.
                    if lock_source(rel, line) or all(
                        allowed_email(line, m, allow_emails) for m in pat.finditer(line)
                    ):
                        continue
                elif name == "home path":
                    # Likewise: a placeholder must not hide a later home path.
                    if all(HOME_ALLOW.match(m.group(0)) for m in pat.finditer(line)):
                        continue
                elif not pat.search(line):
                    continue
                # Never the matched text: CI logs can be public.
                hint = email_hint(line, pat, allow_emails) if name == "email address" else ""
                shown = f"{where}{rel}".encode("utf-8", "backslashreplace").decode()
                print(f"{shown}:{n}: possible {name}{hint}")
                hits += 1
    return hits


def main(
    root: Path,
    skip_prefixes: tuple[str, ...] = (),
    allow_emails: tuple[str, ...] = (),
    workflow: Path | None = None,
) -> int:
    """Scan the project at `root` and, when it has a separate one, its `workflow` repository."""
    hits, problem = scan(root, files(root, skip_prefixes), allow_emails), ""
    if workflow:
        try:
            rels = workflow_files(workflow, skip_prefixes)
            hits += scan(workflow, rels, allow_emails, f"{workflow}/")
        except CannotList as err:
            problem = f"cannot scan the workflow folder {workflow}: {err}"
    if hits:
        print(
            f"{hits} possible sensitive item(s). Remove them, or mark a line that may keep one "
            "with a `privacy-ok` comment."
        )
    if problem:
        print(problem)
    if hits or problem:
        return 1
    print("privacy scan: clean")
    return 0


def from_config(cfg: Config) -> int:
    """The scan with the project's [privacy] settings, as `scan` and `check` both run it."""
    return main(
        cfg.root,
        tuple(cfg.get("privacy", "skip_prefixes", default=[])),
        tuple(e.lower() for e in cfg.get("privacy", "allow_emails", default=[])),
        cfg.workflow if cfg.linked else None,
    )
