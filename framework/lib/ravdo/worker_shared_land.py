"""How `worker finish` lands with `[policy] shared_main`, where other clones push too (ADR-0012).

`land` puts the slice on the remote branch and then on the local one, before the worker is closed
out: the remote branch, the local one and the slice are merged beside the checkout, checked, pushed
and only then taken over by a fast-forward. `publish` with a `BoardBench` does the same for a board
commit, of the close-out or of `worker commit`, which holds no code and so needs only the quick
steps. The claim that `worker launch` pushes is built on that one (worker_claim.py).

What moved during a check is judged as in CDR-0049, for the remote and the local branch alike: board
and records files get the quick steps, anything else another full check, up to FULL_CHECKS in a run.
"""

from . import config, shared_main, worker_land
from .worker_land import some

FULL_CHECKS = 3


class SharedBench(worker_land.Bench):
    """A worktree that holds what the remote and the local branch have, and the slice if any."""

    def __init__(self, cfg: config.Config, task: str, branch: str, paths: list[str]):
        super().__init__(cfg, task, branch, paths)
        self.name = config.worker_base(cfg)
        self.onto = f"refs/heads/{self.name}"

    def hold(self, *_commits: str) -> None:
        super().hold(*(self.seen or ()))

    def unite(self, theirs: str, mine: str) -> None:
        self.gather(theirs, mine)
        if self.branch and not self.within(self.branch, "HEAD"):
            self.merge(self.branch, mine)
        self.renumber(theirs)

    def renumber(self, theirs: str) -> None:
        """Where RV-413 gives new numbers to unpushed ids that `theirs`, the remote's commit, also
        has (ADR-0012 point 6). Everything is merged here and nothing is checked yet, so a commit
        made here is judged like any other. Until then this does nothing."""

    def join(self, commit: str) -> None:
        """What was made here before holds the slice. Its task files give way to the branch's, as
        in the first merge, unless a person's resolution is among them."""
        if self.branch and self.within(self.branch, commit):
            self.merge(commit, self.name, keep_main=not self.held)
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
    """Builds the commit that shares what was changed on the board here."""

    purpose = "board"
    cargo = "the board commit"

    def __init__(self, cfg: config.Config, task: str, paths: list[str]):
        super().__init__(cfg, task, "", paths)

    def build(self, theirs: str, mine: str) -> str:
        if shared_main.within(self.repo, mine, theirs):
            return theirs
        self.unite(theirs, mine)
        self.refuse_code(theirs)
        self.equip()
        return self.quick_steps()

    def refuse_code(self, theirs: str) -> None:
        """Stop when more than the board would be pushed: that has not passed a check here."""
        if other := self.beyond_board(theirs):
            raise shared_main.Stop(
                f"{self.name} has commits that are not pushed and change more than the board and "
                f"records ({some(other)}), so they need a full check first. Let the next slice's "
                "finish land them, or check and push them yourself; then run the same command again"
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
