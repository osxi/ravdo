"""`[policy] shared_main`: several clones of a project may each have a coordinator (ADR-0012).

Off by default. `enabled` says whether the setting is on, `problem` why it cannot be used here.

The rest makes a commit that the clones share (ADR-0012 point 3), for any repository and branch:

- `fetch` reads the remote branch, `push` offers it one commit. A refused push is told from a
  failed one by the refs, never by git's text, and nothing is ever forced.
- `Aside` is a temporary worktree of the repository. `gather` puts the remote and the local branch
  together in it, and `publish` goes round: fetch, let the caller build and judge the commit, push
  it, move the local branch to it as a fast-forward, and start over when either branch moved.

A merge that needs a person stays in that worktree with a mark in its own git directory, and the
next `Aside` of the same name goes on from it. A worktree without the mark is a stopped run's.
"""

import contextlib
import os
import shlex
import shutil
import subprocess
import time
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

from . import board_backend, config, worker_state
from .worker_state import git

KEY = "[policy] shared_main"
VERBS = ("launch", "resume", "finish", "commit")  # what refuses when the setting cannot be used
MARK = "ravdo-conflict"
NETWORK_SECONDS = 600
ROUNDS = 10
REFUSED_PAUSES = (0.25, 0.5, 1, 2)
MERGE = ("merge", "--no-ff", "--no-log", "-m", "Merge the shared branch")


class Stop(Exception):
    """The command ends here; the message says why and what to do."""


def enabled(cfg: config.Config) -> bool:
    return cfg.get("policy", "shared_main") is True


def bases(cfg: config.Config) -> dict[Path, str]:
    """The branch that the clones share in each repository of the project, the code's first.
    `[policy] base_branch` is the code's; a separate workflow repository has its default branch."""
    found = {cfg.root: config.worker_base(cfg)}
    if cfg.linked:
        found[cfg.workflow] = config.default_branch(cfg.workflow)
    return found


def problem(cfg: config.Config) -> str | None:
    """Why the setting cannot be used in this project, as one line; None when it is off or fine."""
    value = cfg.get("policy", "shared_main", default=False)
    if value is False:
        return None
    if value is not True:
        return f"{KEY} must be true or false, got {value!r}"
    # The bundled one by name: a board of your own may keep its tasks in a database on a server.
    if cfg.get("board", "backend") == "sqlite":
        return (
            f"{KEY} does not work with the sqlite board: it is one binary file, which git cannot "
            f"merge. Use {board_backend.DEFAULT} or flat-files, or set it to false"
        )
    if cfg.get("policy", "push_after_integrate") is not True:
        return (
            f"{KEY} needs [policy] push_after_integrate = true: work that is not pushed never "
            "reaches the other coordinators"
        )
    try:
        shared = bases(cfg)
    except (RuntimeError, OSError, subprocess.SubprocessError) as err:
        return f"{KEY}: {err}"
    for repo, base in shared.items():
        if git(repo, "rev-parse", "--verify", "-q", f"{base}@{{upstream}}")[0]:
            return (
                f"{KEY}: branch {base} in {repo} has no upstream to share; push it with "
                f"`git push -u origin {base}`"
            )
    return None


def run(where: Path, *args: str) -> tuple[int, str]:
    """(exit code, output) of a git command that may use the network; a timeout is a failure."""
    try:
        done = subprocess.run(
            ["git", "-C", str(where), *args],
            capture_output=True,
            text=True,
            check=False,
            timeout=NETWORK_SECONDS,
        )
    except subprocess.SubprocessError as err:
        return 1, str(err)
    return done.returncode, (done.stdout + (done.stderr if done.returncode else "")).strip()


def ask(where: Path, *args: str) -> str:
    """The answer of a git command that has to work."""
    code, text = run(where, *args)
    if code:
        raise Stop(f"git {args[0]} failed in {where}: {text}")
    return text


def within(where: Path, commit: str, target: str) -> bool:
    return not run(where, "merge-base", "--is-ancestor", commit, target)[0]


def unpushed(repo: Path, base: str) -> bool:
    """Whether the local branch has commits that its remote one lacked when git last heard of it."""
    return ask(repo, "rev-list", "--count", f"{base}@{{upstream}}..{base}") != "0"


def upstream(repo: Path, base: str) -> tuple[str, str]:
    """The remote that `base` tracks and the full name of its branch there."""
    return (
        ask(repo, "config", "--get", f"branch.{base}.remote"),
        ask(repo, "config", "--get", f"branch.{base}.merge"),
    )


def fetch(repo: Path, base: str) -> str:
    """The commit the remote branch of `base` is on now. Stops when the remote does not answer."""
    remote, ref = upstream(repo, base)
    code, text = run(repo, "fetch", "-q", "--no-tags", "--no-recurse-submodules", remote, ref)
    if code:
        raise Stop(f"cannot fetch {base} from {remote}: {text}")
    return ask(repo, "rev-parse", "--verify", f"{base}@{{upstream}}^{{commit}}")


def catch_up(repo: Path, base: str) -> None:
    """Move the local branch `base` to the remote's commit, as a fast-forward, or raise Stop with
    one line. What is checked out matters only when there is something to bring in.

    The local branch is read before the remote one: a `worker finish` of this clone pushes first
    and moves the local branch after that, so the other order could take its commit for an unpushed
    one. A file with uncommitted changes, an untracked and an ignored one all stop the move, and
    `merge.autoStash` is not followed, since it could leave them in conflict."""
    mine = ask(repo, "rev-parse", "--verify", f"refs/heads/{base}^{{commit}}")
    try:
        theirs = fetch(repo, base)
    except Stop as err:
        raise Stop(f"{repo}: {one_line(str(err))}") from None
    if mine == theirs:
        return
    if not within(repo, mine, theirs):
        raise Stop(
            f"{base} in {repo} has commits that the remote's {base} lacks, so a fast-forward "
            "cannot bring it up to date; reconcile the two, then run the same command again"
        )
    if run(repo, "symbolic-ref", "-q", "HEAD")[1] != f"refs/heads/{base}":
        raise Stop(
            f"{repo} is not on {base}, which is behind the remote's; check {base} out, then run "
            "the same command again"
        )
    forward = ("merge", "-q", "--ff-only", "--no-overwrite-ignore", theirs)
    code, text = run(repo, "-c", "merge.autoStash=false", *forward)
    if code:
        raise Stop(f"cannot bring {base} in {repo} up to {theirs[:12]}: {one_line(text)}")
    print(f"ok: move {base} in {repo} to {theirs[:12]}", flush=True)


def one_line(text: str) -> str:
    return " ".join(text.split())


def push(where: Path, base: str, commit: str) -> bool:
    """Offer `commit` to the remote branch of `base`: True when the branch has it afterwards, False
    when the branch had moved to something else first. Any other refusal stops with git's reason.

    A remote that is still storing another clone's push refuses this one while its branch is where
    it was, so after a refusal the branch is read again for some seconds (`REFUSED_PAUSES`)."""
    remote, ref = upstream(where, base)
    code, text = run(where, "push", remote, f"{commit}:{ref}")
    if not code:
        return True
    for pause in (0, *REFUSED_PAUSES):
        time.sleep(pause)
        now = fetch(where, base)
        if within(where, commit, now):
            return True
        if not within(where, now, commit):
            return False
    raise Stop(f"{remote} did not take the push of {base}: {text}")


class Published(NamedTuple):
    """The commit both branches are on, and where the remote one was before; "" when the remote
    branch had the commit already."""

    commit: str
    before: str


class Aside:
    """A temporary worktree of `repo` in which a commit for the branch `base` is made.

    `repo` is the checkout that has `base` checked out; it moves only by a fast-forward. While
    `held`, a person's work is in the worktree, and it is not removed before that has landed. `seen`
    is the remote and the local commit it was last brought to: None before it is opened, and empty
    in a new one. `made` is the commit that was here before the newest `gather`, and `strategy` are
    options for the merge that is being made. `place` is what messages call `repo`.
    """

    place = "the main checkout"

    def __init__(self, repo: Path, base: str, folder: str):
        self.repo, self.name = repo, base
        home = worker_state.main_checkout(repo)
        self.top = home.parent / ".ravdo-worktrees" / home.name / folder
        self.onto = f"refs/heads/{base}"
        self.held = False
        self.seen: tuple[str, ...] | None = None
        self.made = ""
        self.strategy: tuple[str, ...] = ()

    def git(self, where: Path, *args: str) -> tuple[int, str]:
        return run(where, *args)

    def ask(self, where: Path, *args: str) -> str:
        code, text = self.git(where, *args)
        if code:
            raise Stop(f"git {args[0]} failed in {where}: {text}")
        return text

    def within(self, commit: str, target: str) -> bool:
        return not self.git(self.top, "merge-base", "--is-ancestor", commit, target)[0]

    def changed(self) -> str:
        """The tracked files with uncommitted changes, as one line."""
        names = self.ask(self.top, "diff", "--name-only", "HEAD", worker_state.IGNORE)
        return ", ".join(names.splitlines())

    def tip(self) -> str:
        """The commit the local branch is on now."""
        if self.git(self.repo, "symbolic-ref", "-q", "HEAD")[1] != self.onto:
            raise Stop(
                f"{self.place} is no longer on {self.name}; check it out and run the same "
                "command again"
            )
        return self.ask(self.repo, "rev-parse", "HEAD")

    def add_worktree(self, commit: str) -> None:
        """`--force`, because git may still know a worktree here whose folder is gone."""
        worker_state.make_worktree_home(self.top.parent)
        add = ("worktree", "add", "--force", "--detach", str(self.top), commit)
        code, text = self.git(self.repo, *add)
        if code:
            raise Stop(f"temporary worktree {self.top} failed: {text}")
        print(f"ok: temporary worktree {self.top}", flush=True)

    def mark(self) -> Path:
        name = self.ask(self.top, "rev-parse", "--path-format=absolute", "--git-path", MARK)
        return Path(name)

    def hold(self, *commits: str) -> None:
        """Leave the worktree to a person; `commits` are what the merge in it was made on."""
        self.mark().write_text("\n".join(commits) + "\n", encoding="utf-8")
        self.held = True

    def start_over(self) -> str:
        return f"To start over: git worktree remove --force {shlex.quote(str(self.top))}"

    def settled(self) -> str:
        """The mark of a merge that a person has finished here, or "" for a stopped run's."""
        if self.git(self.top, "rev-parse", "--show-toplevel")[1] != str(self.top.resolve()):
            return ""
        try:
            mark = self.mark().read_text(encoding="utf-8").strip()
        except OSError:
            return ""
        self.held = True
        if not self.git(self.top, "rev-parse", "-q", "--verify", "MERGE_HEAD")[0]:
            raise Stop(
                f"the merge in {self.top} is still open: resolve it, `git add` and `git commit` "
                f"there, then run the same command again. {self.start_over()}"
            )
        if left := self.changed():
            raise Stop(f"commit or undo your changes in {self.top}: {left}. {self.start_over()}")
        return mark

    def open(self, theirs: str) -> None:
        """Go on from a merge that a person finished here, or start at the remote's commit."""
        marks = self.settled().split() if self.top.is_dir() else []
        if marks:
            self.seen = marks[0], marks[-1]
            print(f"ok: using the merge you resolved in {self.top}", flush=True)
            return
        self.remove()
        self.add_worktree(theirs)
        self.seen = ()

    def gather(self, theirs: str, mine: str) -> None:
        """Bring the worktree to a commit that holds the remote branch, the local one, and what was
        made here before.

        The remote's commit comes first, so that its own line of history stays the main one, then
        the local branch, then what was made here: a conflict with that is then one between it and
        the shared branch, as in its first merge. What a person resolved goes on before the local
        branch does, because the other way round would ask the same conflict again.
        """
        if self.seen is None:
            self.open(theirs)
        now = theirs, mine
        for old, new, whose in zip(
            self.seen or (), now, ("the remote's", "the local"), strict=False
        ):
            self.refuse_rewritten(old, new, whose)
        self.seen = now
        here, rest = self.ask(self.top, "rev-parse", "HEAD"), [mine]
        self.made = here
        made_here = here != theirs and not self.held
        if not self.within(theirs, here) or (made_here and not self.within(mine, here)):
            print(f"{self.name} moved here or on the remote; merging again", flush=True)
            self.ask(self.top, "checkout", "-q", "--detach", theirs)
            rest = [here, mine] if self.held else [mine, here]
        for commit in rest:
            self.add(commit)
        if self.held:
            self.hold(theirs, mine)

    def refuse_rewritten(self, old: str, new: str, whose: str) -> None:
        if not self.within(old, new):
            again = f"{self.start_over()}, then run" if self.held else "Run"
            raise Stop(
                f"{whose} {self.name} was rewritten meanwhile ({old[:12]} is not in it any more). "
                f"{again} the same command again"
            )

    def add(self, commit: str) -> None:
        """Bring `commit` into the worktree, with a merge only where one is needed."""
        if self.within(commit, "HEAD"):
            return
        if self.within("HEAD", commit):
            self.ask(self.top, "checkout", "-q", "--detach", commit)
            return
        self.join(commit)

    def join(self, commit: str) -> None:
        """Merge the two sides. A file that both changed is left to a person, never guessed."""
        code, text = self.git(self.top, *MERGE, *self.strategy, commit)
        conflicts = self.git(self.top, "diff", "--name-only", "--diff-filter=U")[1]
        unmerged = self.settle_generated(conflicts)
        if conflicts and not unmerged:
            code, text = self.git(self.top, "commit", "-q", "--no-edit")
        if unmerged:
            self.hold(*(self.seen or ()))
            raise Stop(
                f"the remote's {self.name} and the local one changed the same files, and neither "
                f"has moved. Resolve them in {self.top}, `git add` and `git commit` there, then "
                f"run the same command again:\n{unmerged}"
            )
        if code:
            raise Stop(f"merging the remote's {self.name} with the local one failed: {text}")

    def settle_generated(self, unmerged: str) -> str:
        """The unmerged paths that are left for a person, after a subclass settled and staged those
        it can make again."""
        return unmerged

    def advance(self, commit: str) -> bool:
        """Move the local branch to `commit`; False when it has work that `commit` lacks."""
        if not within(self.repo, self.tip(), commit):
            return False
        code, text = self.git(self.repo, "merge", "-q", "--ff-only", commit)
        if code and within(self.repo, self.tip(), commit):
            raise Stop(f"move {self.name} to {commit[:12]} failed: {text}")
        return not code

    def publish(self, build: Callable[[str, str], str]) -> Published:
        """Put a commit on the remote branch and then on the local one. A stop leaves both where
        they were, or says that the remote one has moved.

        `build(remote commit, local commit)` returns the commit to push: it holds both, and passed
        whatever the caller demands of it. It is called again each time one of the two moved. The
        remote is read again before the push: git would take a push onto a branch that was set back
        meanwhile, and so bring back what somebody removed.
        """
        pushed = before = ""
        try:
            for _ in range(ROUNDS):
                theirs, mine = fetch(self.repo, self.name), self.tip()
                commit = build(theirs, mine)
                if (fetch(self.repo, self.name), self.tip()) != (theirs, mine):
                    continue
                if not within(self.repo, commit, theirs):
                    if not push(self.top, self.name, commit):
                        print(f"another clone pushed {self.name} first; merging again", flush=True)
                        continue
                    print(f"ok: push {commit[:12]} to the remote's {self.name}", flush=True)
                    pushed, before = commit, before or theirs
                if self.advance(commit):
                    print(f"ok: move {self.name} to {commit[:12]}", flush=True)
                    self.held = False
                    return Published(commit, before)
            raise Stop(
                f"{self.name} moved {ROUNDS} times while this ran; run the same command again when "
                "less is landing"
            )
        except Stop as err:
            if not pushed:
                raise
            raise Stop(
                f"the remote's {self.name} has {pushed[:12]} already and only the local one is "
                f"behind, so run the same command again: {err}"
            ) from None

    def close(self) -> None:
        if not self.held:
            self.remove()

    def remove(self) -> None:
        """Remove the worktree, and the folders above it when nothing else is in them."""
        if os.path.lexists(self.top):
            self.git(self.repo, "worktree", "remove", "--force", str(self.top))
            shutil.rmtree(self.top, ignore_errors=True)
        for folder in (self.top.parent, self.top.parent.parent):
            with contextlib.suppress(OSError):
                folder.rmdir()
