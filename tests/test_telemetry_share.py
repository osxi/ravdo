"""`ravdo telemetry share`: the per-user store, idempotence, tags, modes and the auto hook."""

import contextlib
import io
import json
import os
import unittest
from pathlib import Path
from unittest import mock

import support  # noqa: F401
from ravdo import config, telemetry
from ravdo.telemetry import share, store


def make_project(name="demo", mode=None, root=None) -> config.Config:
    root = root or support.mkdtemp().resolve()
    extra = f'[telemetry]\nshare = "{mode}"\n' if mode else ""
    (root / "ravdo.toml").write_text(
        f'[project]\nname = "{name}"\nprefix = "AB"\nkind = "cli"\nstack = "python-cli"\n{extra}'
    )
    cfg = config.load(root)
    db = store.resolve(cfg)
    db.append(store.ATTEMPTS, {"id": "claude:abc", "kind": "attempt", "task": "AB-1"})
    db.append(store.OUTCOMES, {"id": "AB-1:accepted", "kind": "outcome", "value": True})
    db.append(store.TIMINGS, {"id": "check:1", "kind": "timing", "seconds": 1.5})
    return cfg


def run(cfg, argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = telemetry.main(argv, cfg)
    return rc, out.getvalue(), err.getvalue()


def user_rows(home: Path, name: str) -> list[dict]:
    path = home / f"{name}.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


class ShareTest(unittest.TestCase):
    def setUp(self):
        self.home = support.mkdtemp() / "user-store"
        patcher = mock.patch.dict(os.environ, {"RAVDO_TELEMETRY_HOME": str(self.home)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_share_copies_every_collection_with_tags(self):
        cfg = make_project(mode="auto")
        rc, out, err = run(cfg, ["share"])
        self.assertEqual(rc, 0, err)
        self.assertIn("shared 3 record(s)", out)
        (row,) = user_rows(self.home, "attempts")
        self.assertEqual(row["tags"], {"project": "demo", "kind": "cli", "stack": "python-cli"})
        self.assertEqual(row["source_id"], "claude:abc")
        self.assertEqual(row["kind"], "attempt")  # the record's own kind is untouched
        self.assertEqual(len(user_rows(self.home, "outcomes")), 1)
        self.assertEqual(len(user_rows(self.home, "timings")), 1)

    def test_share_twice_adds_once(self):
        cfg = make_project(mode="auto")
        run(cfg, ["share"])
        rc, out, _ = run(cfg, ["share"])
        self.assertEqual(rc, 0)
        self.assertIn("nothing new", out)
        for name in store.COLLECTIONS:
            self.assertEqual(len(user_rows(self.home, name)), 1)

    def test_a_changed_record_is_replaced_not_duplicated_in_the_view(self):
        cfg = make_project(mode="auto")
        run(cfg, ["share"])
        store.resolve(cfg).append(store.OUTCOMES, {"id": "AB-1:accepted", "kind": "outcome"})
        self.assertIn("shared 1 record(s)", run(cfg, ["share"])[1])
        user = share.UserStore(self.home)
        self.assertEqual(len(user.load(store.OUTCOMES)), 1)
        self.assertNotIn("value", next(iter(user.load(store.OUTCOMES).values())))

    def test_projects_with_the_same_record_id_stay_apart(self):
        run(make_project("alpha", "auto"), ["share"])
        run(make_project("beta", "auto"), ["share"])
        loaded = share.UserStore(self.home).load(store.OUTCOMES)
        self.assertEqual(sorted(loaded), ["alpha:AB-1:accepted", "beta:AB-1:accepted"])

    def test_never_refuses_and_writes_nothing(self):
        rc, out, err = run(make_project(mode="never"), ["share"])
        self.assertEqual(rc, 1)
        self.assertIn("never", err)
        self.assertFalse(self.home.exists())

    def test_unknown_mode_is_a_usage_error(self):
        rc, _, err = run(make_project(mode="sometimes"), ["share"])
        self.assertEqual(rc, 2)
        self.assertIn("ask, auto or never", err)

    def test_ask_prompts_and_copies_only_on_yes(self):
        cfg = make_project()  # default is ask
        with mock.patch("builtins.input", return_value="n") as prompt:
            rc, out, _ = run(cfg, ["share"])
        self.assertEqual(rc, 1)
        self.assertIn("3 record(s)", prompt.call_args[0][0])
        self.assertFalse(self.home.exists())
        with mock.patch("builtins.input", return_value="y"):
            rc, out, _ = run(cfg, ["share"])
        self.assertEqual(rc, 0)
        self.assertEqual(len(user_rows(self.home, "attempts")), 1)

    def test_ask_without_a_terminal_declines_and_yes_skips_the_prompt(self):
        cfg = make_project()
        with mock.patch("builtins.input", side_effect=EOFError):
            rc, _, err = run(cfg, ["share"])
        self.assertEqual(rc, 1)
        self.assertIn("--yes", err)
        self.assertFalse(self.home.exists())
        with mock.patch("builtins.input", side_effect=AssertionError("no prompt")):
            self.assertEqual(run(cfg, ["share", "--yes"])[0], 0)
        self.assertEqual(len(user_rows(self.home, "attempts")), 1)

    def test_yes_does_not_override_never(self):
        self.assertEqual(run(make_project(mode="never"), ["share", "--yes"])[0], 1)
        self.assertFalse(self.home.exists())

    def test_unknown_arguments_print_usage(self):
        rc, _, err = run(make_project(mode="auto"), ["share", "--upload"])
        self.assertEqual(rc, 2)
        self.assertIn("share", err)

    def test_home_defaults_under_the_user_data_directory_and_env_overrides(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("RAVDO_TELEMETRY_HOME")
            with mock.patch.object(Path, "home", return_value=Path("/synthetic-home")):
                self.assertEqual(share.home(), Path("/synthetic-home/.local/share/ravdo/telemetry"))
        self.assertEqual(share.home(), self.home)

    def test_nothing_to_share_does_not_create_the_store(self):
        root = support.mkdtemp().resolve()
        cfg = make_project(mode="auto", root=root)
        for path in (root / "telemetry").glob("*.jsonl"):
            path.unlink()
        rc, out, _ = run(cfg, ["share"])
        self.assertEqual(rc, 0)
        self.assertIn("nothing new", out)
        self.assertFalse(self.home.exists())


if __name__ == "__main__":
    unittest.main()
