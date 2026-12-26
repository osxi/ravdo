"""How `worker finish` lands with `[policy] shared_main`, where other clones push too (ADR-0012).

`land` puts the slice on the remote branch and then on the local one, before the worker is closed
out: the remote branch, the local one and the slice are merged beside the checkout, checked, pushed
and only then taken over by a fast-forward. `publish` with a `BoardBench` does the same for a board
commit, of the close-out or of `worker commit`, which holds no code and so needs only the quick
steps. The claim that `worker launch` pushes is built on that one (worker_claim.py).

What moved during a check is judged as in CDR-0049, for the remote and the local branch alike: board
and records files get the quick steps, anything else another full check, up to FULL_CHECKS in a run.

After each merge, unpushed ids that a pushed record or task also has are renumbered
(worker_shared_ids.py).

In a linked project the slice lands in the code repository and a board commit in the workflow one,
each on that repository's own branch and remote.
"""

from pathlib import Path

from . import check, config, shared_main, worker_land, worker_shared_ids
from .worker_land import some

FULL_CHECKS = 3


class SharedBench(worker_shared_ids.Ids):
    """A worktree that holds what the remote and the local branch have, and the slice if any."""

    def __init__(self, cfg: config.Config, task: str, branch: str, paths: list[str]):
        super().__init__(cfg, task, branch, paths)
        self.name = shared_main.bases(cfg)[self.repo]
        self.onto = f"refs/heads/{self.name}"

    def hold(self, *_commits: str) -> None:
        super().hold(*(self.seen or ()))

    def unite(self, theirs: str, mine: str) -> None:
        self.gather(theirs, mine)
        if self.branch and not self.within(self.branch, "HEAD"):
            self.merge(self.branch, mine)
        self.renumber(theirs)

    def join(self, commit: str) -> None:
        """What was made here before holds the slice. Its task files give way to the branch's, as
        in the first merge, unless a person's resolution is among them."""
        if self.branch and self.within(self.branch, commit):
            with self.apart(commit) as what:
                self.merge(what, self.name, keep_main=not self.held)
        else:
            super().join(commit)


class SliceBench(SharedBench):
    """Builds the commit that lands a slice."""

    checked = ""
    full_checks = 0

    def build(self, theirs: str, mine: str) -> str:
        self.unite(theirs, mine)
        if self.checked and self.only_board(self.checked):
            self.checked = self.quick_steps()
        elif self.full_checks < FULL_CHECKS:
            self.full_checks += 1
            self.checked = self.full_check(mine)
        else:
            landed = self.within(self.branch, theirs)
            left = "the newest commits here did not land" if landed else "nothing landed"
            raise shared_main.Stop(
                f"{self.name} moved by more than the board during each of {FULL_CHECKS} full "
                f"checks; {left}. Run finish again when less is landing"
            )
        return self.checked


class BoardBench(SharedBench):
    """Builds the commit that shares what was changed on the board here.

    `checked` is for a finish in a linked project: the workflow commit that its full check ran with.
    What that commit has may go along, whatever it is.
    """

    purpose = "board"
    cargo = "the board commit"

    def __init__(self, cfg: config.Config, task: str, paths: list[str], checked: str = ""):
        super().__init__(cfg, task, "", paths)
        self.checked = checked
        if cfg.linked:
            self.place = f"the workflow folder {self.repo}"

    @staticmethod
    def home(cfg: config.Config) -> Path:
        return cfg.workflow

    @property
    def cfg(self) -> config.Config:
        """The settings of this worktree alone. In a linked project that leaves out the code
        checkout: what a person has open there must not hold up the board."""
        return config.load(self.project)

    def steps(self) -> list[tuple[str, object]]:
        return check.board_steps(self.cfg) if self.main.linked else super().steps()

    def equip(self) -> None:
        """A linked project's framework is in the code repository, so its board needs none."""
        if self.main.linked:
            self.bring_local()
        else:
            super().equip()

    def build(self, theirs: str, mine: str) -> str:
        if shared_main.within(self.repo, mine, theirs):
            return theirs
        self.unite(theirs, mine)
        self.refuse_code(theirs)
        self.equip()
        return self.quick_steps()

    def refuse_code(self, theirs: str) -> None:
        """Stop when more than the board would be pushed: that has not passed a check here."""
        if self.main.linked and not self.checked:
            self.refuse_unpushed_code()
        other = self.beyond_board(theirs)
        if self.checked:
            later = self.ask(self.top, "diff", "--name-only", "-z", self.checked, self.tip())
            other = sorted({*other} & {*later.split("\0")})
        if other:
            raise shared_main.Stop(
                f"{self.name} has commits that are not pushed and change more than the board and "
                f"records ({some(other)}), so they need a full check first. Let the next slice's "
                "finish land them, or check and push them yourself; then run the same command again"
            )

    def refuse_unpushed_code(self) -> None:
        """The board is never ahead of the code (ADR-0009 point 6). A finish pushed it already."""
        code = self.main.root
        base = shared_main.bases(self.main)[code]
        if shared_main.unpushed(code, base):
            raise shared_main.Stop(
                f"{base} in {code} has commits that are not pushed, and the board must not get "
                "ahead of the code. Let the next slice's finish land them, or check and push them "
                "yourself; then run the same command again"
            )


def land(cfg: config.Config, task: str, branch: str, paths: list[str]) -> dict:
    """Land the slice on both branches, or raise Stop. Returns the remote commit it went onto as
    `before`, and what is there now as `pushed`."""
    with worker_land.alone(cfg.root):
        return publish(SliceBench(cfg, task, branch, paths))


def publish(bench: SliceBench | BoardBench) -> dict:
    """Put what the bench builds on both branches; see `land` for the answer."""
    try:
        done = bench.publish(bench.build)
    finally:
        bench.close()
    return {"before": done.before, "pushed": done.commit}
