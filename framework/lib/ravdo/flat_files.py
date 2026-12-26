"""The bundled flat-files board backend (RV-45): one JSON file per task under `board/tasks/`.

The minimal reference backend: no dependencies, no tracker, a few dozen lines on the board SDK.
Copy it to start your own (docs/process/bring-your-own-board.md). Layout, relative to the root:

    board/milestones.json    [{"id": "m-1", "title": "..."}]
    board/tasks/<ID>.json    one task in the normalized shape (ravdo.taskshape.FIELDS)

Ids are `<PREFIX>-<n>`, one past the highest number on disk. A write goes to a temp file and is
renamed into place, so a reader never sees half a task; `create` holds the SDK lock from the
roadmap id check to the write.
"""

import json
import os
import re
from pathlib import Path

from . import taskshape
from .board_sdk import Board, Failure, annotated, noted, only_owner, to_renumber

DIR = Path("board")
STARTER_MILESTONES = [
    {"id": "m-1", "title": "Engineering health"},
    {"id": "m-2", "title": "Human checks"},
]


class FlatFiles(Board):
    name = "flat-files"
    paths = ((DIR / "tasks").as_posix(), (DIR / "milestones.json").as_posix())

    @property
    def tasks_dir(self) -> Path:
        return self.root / DIR / "tasks"

    @property
    def milestones_file(self) -> Path:
        return self.root / DIR / "milestones.json"

    def write(self, path: Path, data) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
        tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        tmp.replace(path)

    def load(self) -> tuple[list[dict], list[str]]:
        """(tasks, problems): every readable task file, and a line for each that is not."""
        files, problems = self.load_files()
        return [task for task, _ in files], problems

    def load_files(self) -> tuple[list[tuple[dict, str]], list[str]]:
        """`load`, with the file of each task relative to the root."""
        tasks, problems = [], []
        for path in sorted(self.tasks_dir.glob("*.json")):
            try:
                task = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as err:
                problems.append(f"{path.name}: cannot read ({err})")
                continue
            bad = taskshape.problems(task)
            if bad:
                problems.append(f"{path.name}: {'; '.join(bad)}")
            else:
                tasks.append((task, path.relative_to(self.root).as_posix()))
        return sorted(tasks, key=lambda found: taskshape.number(found[0]["id"])), problems

    def task_files(self, drafts: bool = False) -> list[tuple[dict, str]]:
        return self.load_files()[0]

    def list_tasks(self, drafts: bool = False) -> list[dict]:
        return self.load()[0]

    def get_task(self, task_id: str) -> dict:
        found = [t for t in self.load()[0] if t["id"].upper() == task_id.upper()]
        if not found:
            raise Failure(f"no task {task_id}")
        return found[0]

    def create_task(self, payload: dict) -> dict:
        task = new_task(payload)
        roadmap = taskshape.roadmap_id(task["title"])
        with self.lock():  # the id check and the write are one step
            tasks = self.load()[0]
            owners = [t["id"] for t in tasks if taskshape.roadmap_id(t["title"]) == roadmap]
            if owners:
                raise Failure(f"roadmap id {roadmap} is already used by {', '.join(owners)}")
            number = max((taskshape.number(t["id"]) for t in tasks), default=0) + 1
            task["id"] = f"{self.config['project']['prefix'].upper()}-{number}"
            self.write(self.tasks_dir / f"{task['id']}.json", task)
        return task

    def update_status(self, task_id: str, status: str) -> dict:
        if status not in taskshape.STATUSES:
            raise Failure(f"unknown status {status!r}")
        with self.lock():
            task = self.get_task(task_id)
            task["status"] = status
            self.write(self.tasks_dir / f"{task['id']}.json", task)
        return task

    def task_path(self, task_id: str) -> str:
        return (DIR / "tasks" / f"{task_id}.json").as_posix()

    def claim_task(self, task_id: str, assignee: str, note: str = "") -> dict:
        with self.lock():
            task = self.get_task(task_id)
            task.update(status="In Progress", body=noted(task["body"], assignee, note))
            self.write(self.tasks_dir / f"{task['id']}.json", task)
        return task

    def note_task(self, task_id: str, note: str) -> dict:
        with self.lock():
            task = self.get_task(task_id)
            task["body"] = annotated(task["body"], note)
            self.write(self.tasks_dir / f"{task['id']}.json", task)
        return task

    def renumber_task(
        self, old: str, new: str, path: str | None = None, roadmap: str | None = None
    ) -> tuple[dict, str]:
        """Depending tasks follow unless another task has the old id too: then only the caller can
        tell which one they mean."""
        with self.lock():
            files = self.task_files()
            task, at = to_renumber(files, old, new, path, roadmap)
            source, target = self.root / at, self.tasks_dir / f"{new}.json"
            if target != source and target.exists():
                raise Failure(f"{target.name} exists", "conflict")
            text, moved = renumbered(source.read_bytes().decode("utf-8"), task, new, roadmap)
            tmp = target.with_name(f".{target.name}.{os.getpid()}.tmp")
            tmp.write_bytes(text.encode("utf-8"))
            tmp.replace(target)
            if target != source:
                source.unlink()
            for other, its_path in files if only_owner(files, old) else []:
                if its_path != at and task["id"] in other["dependencies"]:
                    now = [new if d == task["id"] else d for d in other["dependencies"]]
                    self.write(self.root / its_path, {**other, "dependencies": now})
        return moved, target.relative_to(self.root).as_posix()

    def milestones(self) -> list[dict]:
        if not self.milestones_file.is_file():
            return []
        return json.loads(self.milestones_file.read_text(encoding="utf-8"))

    def validate(self) -> list[str]:
        tasks, problems = self.load()
        seen: dict[str, str] = {}
        for task in tasks:
            roadmap = taskshape.roadmap_id(task["title"])
            if roadmap in seen:
                problems.append(f"roadmap id {roadmap} is used by {seen[roadmap]} and {task['id']}")
            seen[roadmap] = task["id"]
        return problems

    def init(self, name: str, prefix: str) -> list[str]:
        """The starter milestones; an existing board is kept."""
        if self.milestones_file.exists():
            return []
        self.write(self.milestones_file, STARTER_MILESTONES)
        self.tasks_dir.mkdir(parents=True, exist_ok=True)
        return [(DIR / "milestones.json").as_posix()]


def renumbered(text: str, task: dict, new: str, roadmap: str | None) -> tuple[str, dict]:
    """The file's text and its task with the new ids. The text is edited, not written anew, so that
    a file somebody formatted by hand keeps its lines."""
    title = taskshape.with_roadmap_id(task["title"], roadmap) if roadmap else task["title"]
    for key, old, now in (("id", task["id"], new), ("title", task["title"], title)):
        if old != now:
            pattern = rf'("{key}"\s*:\s*)"(?:[^"\\]|\\.)*"'
            value = json.dumps(now)
            text = re.sub(pattern, lambda m, value=value: m[1] + value, text, count=1)
    moved = {**task, "id": new, "title": title}
    if json.loads(text) != moved:
        raise Failure(f"cannot find the id and title of {task['id']} in its file", "invalid-input")
    return text, moved


def new_task(payload: dict) -> dict:
    """The normalized task a `create` payload describes, its id still empty; Failure when bad."""
    title = payload.get("title", "")
    if not taskshape.roadmap_id(title):
        raise Failure("title must start with a roadmap id like [EN-012]")
    status = payload.get("status", "To Do")
    if status not in taskshape.STATUSES:
        raise Failure(f"unknown status {status!r}")
    priority = payload.get("priority")
    if priority not in (*taskshape.PRIORITIES, None):
        raise Failure(f"unknown priority {priority!r}")
    labels = payload.get("labels", [])
    return {
        "id": "",
        "title": title,
        "status": status,
        "lane": next((x[5:] for x in labels if x.startswith("lane-")), None),
        "labels": labels,
        "milestone": payload.get("milestone"),
        "dependencies": payload.get("dependencies", []),
        "priority": priority,
        "size": next((x[5:].upper() for x in labels if x.startswith("size-")), None),
        "criteria": [{"text": c, "done": False} for c in payload.get("criteria", [])],
        "body": payload.get("body", ""),
        "archived": False,
        "draft": False,
    }
