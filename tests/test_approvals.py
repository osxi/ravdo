"""Worker approval prompts: parse the pane, answer or escalate. The policy that judges a command
is tested in test_approvals_policy.py."""

import contextlib
import io
import json
import os
import stat
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from ravdo import approvals, config, launcher, launcher_herdr, worker, worker_common, worker_launch

PANES = support.REPO / "tests" / "fixtures" / "approval-panes"
WT = "/work/demo-wt"
OTHER_PANE = "Do you want to make this edit to x.py?\n❯ 1. Yes\n  2. No\n"

# A fake launcher adapter in sh: these tests start it a few hundred times and a Python start
# costs about 30 times as much (RV-352). The host sends each request as one line of JSON.
LAUNCHER = r"""#!/bin/sh
if [ "$1" = capabilities ]; then
    list=
    for verb in ${FAKE_VERBS:-capabilities launch read answer}; do
        list="$list${list:+, }\"$verb\""
    done
    printf '{"protocol": 1, "name": "synthetic", "verbs": [%s]}\n' "$list"
    exit 0
fi
read -r request
printf '["%s", %s]\n' "$1" "$request" >> "$RAVDO_ROOT/calls.jsonl"
if [ "$1" = read ]; then
    cat "$RAVDO_ROOT/pane.json"
else
    echo '{"sent": true}'
fi
"""


def pane(name):
    return (PANES / name).read_text(encoding="utf-8")


def real_pane(*command):
    """The captured Claude pane with other lines as its command."""
    body = "\n".join(f" {line}" for line in command)
    return pane("claude-real-python3.txt").replace(
        " python3 -c \"print('trial')\"\n╌", f"{body}\n╌"
    )


def auto_only_pane(label="Yes, and switch to auto mode · auto mode handles these prompts"):
    """Synthetic: an allowed command whose only yes option switches to auto mode."""
    return f"Bash command\n\n git status\n\nDo you want to proceed?\n❯ 1. {label}\n  2. No\n"


def stale_header_pane(between="", question="Do you want to make this edit to x.py?"):
    """Synthetic (risk read from code): old `Bash command` text above a live non-Bash prompt."""
    old = "Bash command\n\n   git status\n   Show the tree\n\n"
    return f"{old}{between}{question}\n❯ 1. Yes\n  2. No\n"


def stale_codex_pane(between="", question="Would you like to make the following edits?"):
    """Synthetic (risk read from code): an old Codex `$` line above a live non-command prompt."""
    old = "  Reason: Show the tree\n\n  $ git status\n\n"
    options = "› 1. Yes, proceed (y)\n  2. No, and tell Codex what to do differently (esc)\n"
    return f"{old}{between}  {question}\n\n{options}"


def two_codex_blocks(old="  Reason: Old reason\n\n", between=None, live=""):
    """Synthetic: an older Codex block above a live `git add x` one. `live` is the lines between
    the live question and its command; `between` follows the old command (default: old options)."""
    run = "  Would you like to run the following command?\n\n"
    options = "› 1. Yes, proceed (y)\n  2. No (esc)\n\n"
    between = options if between is None else between
    return f"{run}{old}  $ git status\n\n{between}{run}{live}  $ git add x\n\n{options}"


class ParseTest(unittest.TestCase):
    def test_claude_bash_prompt_inside_a_box(self):
        p = approvals.parse(pane("claude-git-status.txt"))
        self.assertEqual((p.shape, p.command), ("claude", "git status --short"))
        self.assertEqual(p.reason, "Show the working tree state")
        self.assertEqual([o.number for o in p.options], [1, 2, 3])
        self.assertEqual(p.choice("once").key, "1")
        self.assertEqual(p.choice("always").number, 2)
        self.assertEqual(p.choice("deny").key, "esc")

    def test_real_claude_pane_takes_the_command_between_the_dashed_rules(self):
        p = approvals.parse(pane("claude-real-python3.txt"))
        self.assertEqual((p.shape, p.command), ("claude", "python3 -c \"print('trial')\""))
        self.assertEqual(p.reason, "Print the word trial with Python")
        self.assertEqual((p.choice("once").number, p.choice("once").key), (1, "1"))
        self.assertEqual((p.choice("deny").number, p.choice("deny").key), (4, "4"))
        self.assertEqual(p.choice("always").number, 2)

    def test_several_lines_between_the_rules_are_all_judged_and_never_allowed(self):
        cfg = config.Config(Path("/x"), {})
        for second, want in (("git diff", "escalate"), ("git push origin x", "deny")):
            p = approvals.parse(real_pane("git status", second))
            self.assertEqual(p.command, f"git status\n{second}")
            self.assertEqual(approvals.assess(cfg, p, WT)["verdict"], want, second)

    def test_a_dollar_line_between_the_rules_is_not_a_codex_command(self):
        p = approvals.parse(real_pane("python3 x.py <<E", "$ git status", "E"))
        self.assertEqual(p.shape, "claude")
        self.assertEqual(p.command, "python3 x.py <<E\n$ git status\nE")

    def test_a_single_dashed_rule_yields_no_command(self):
        lines = pane("claude-real-python3.txt").splitlines()
        del lines[max(i for i, line in enumerate(lines) if line.startswith("╌"))]
        p = approvals.parse("\n".join(lines))
        self.assertEqual((p.shape, p.command), ("claude", ""))

    def test_codex_prompt_has_command_reason_and_hotkeys(self):
        p = approvals.parse(pane("codex-git-add.txt"))
        self.assertEqual((p.shape, p.command), ("codex", "git add framework/lib/x.py"))
        self.assertEqual(p.reason, "Stage the new module")
        self.assertEqual([p.choice(k).key for k in ("once", "always", "deny")], ["y", "p", "esc"])

    def test_the_real_codex_pane_has_command_reason_and_hotkeys(self):
        """Captured from Codex 0.172 (an `Environment:` line above the reason)."""
        p = approvals.parse(pane("codex-real-git-add.txt"))
        self.assertEqual((p.shape, p.command), ("codex", "git add README.md"))
        self.assertTrue(p.reason.startswith("Allow git add README.md"))
        self.assertEqual([p.choice(k).key for k in ("once", "always", "deny")], ["y", "p", "esc"])

    def test_env_prefixed_commands_keep_the_prefix_in_both_shapes(self):
        self.assertEqual(
            approvals.parse(pane("claude-env-ravdo.txt")).command, "RAVDO_JOBS=4 .ravdo/ravdo check"
        )
        self.assertEqual(
            approvals.parse(pane("codex-env-ravdo.txt")).command,
            "RAVDO_JOBS=1 .ravdo/ravdo test --full",
        )

    def test_trust_prompts_have_no_command(self):
        for name in ("claude-trust.txt", "codex-trust.txt"):
            p = approvals.parse(pane(name))
            self.assertEqual((p.shape, p.command), ("trust", ""), name)

    def test_codex_without_always_option_has_no_always_choice(self):
        p = approvals.parse(pane("codex-rm-outside.txt"))
        self.assertIsNone(p.choice("always"))

    def test_switching_to_auto_mode_is_never_once_or_always(self):
        for label in (
            "Yes, and switch to auto mode · auto mode handles these prompts",
            "Yes, and always use auto mode",
            "Yes, and switch to",  # a label wrapped by a narrow pane
        ):
            p = approvals.parse(auto_only_pane(label))
            self.assertIsNotNone(p, label)
            self.assertEqual((p.choice("once"), p.choice("always")), (None, None), label)
            self.assertEqual(p.choice("deny").number, 2, label)

    def test_a_plain_yes_listed_after_auto_mode_is_still_the_once_choice(self):
        text = auto_only_pane().replace("  2. No", "  2. Yes\n  3. No")
        p = approvals.parse(text)
        self.assertEqual(p.choice("once").number, 2)
        self.assertIsNone(p.choice("always"))

    def test_an_answered_prompt_further_up_the_pane_is_not_live(self):
        self.assertIsNone(approvals.parse(pane("stale-after-answer.txt")))

    def test_a_stale_bash_header_does_not_name_a_later_prompts_command(self):
        proceed = "Do you want to proceed?"
        old_options = f"{proceed}\n❯ 1. Yes\n  2. No\n\n"
        for name, text in {
            "another question": stale_header_pane(),
            "old options": stale_header_pane(old_options, proceed),
            "agent output": stale_header_pane("● Ran git status.\n\n", proceed),
            "new frame": stale_header_pane(f"{'─' * 40}\n Tool use\n\n", proceed),
            "new box": stale_header_pane(f"╭{'─' * 40}╮\n│ Tool use │\n", proceed),
        }.items():
            p = approvals.parse(text)
            self.assertEqual((p.shape, p.command, p.reason), ("other", "", ""), name)
            out = approvals.assess(config.Config(Path("/x"), {}), p, WT)
            self.assertEqual(out["verdict"], "escalate", name)

    def test_a_stale_codex_command_line_does_not_name_a_later_prompts_command(self):
        run = "Would you like to run the following command?"
        old_options = "› 1. Yes, proceed (y)\n  2. No (esc)\n\n"
        for name, text in {
            "another question": stale_codex_pane(),
            "old options": stale_codex_pane(old_options, run),
            "agent output": stale_codex_pane("● Ran git status.\n\n", run),
            "new frame": stale_codex_pane(f"╭{'─' * 40}╮\n│ Tool use │\n", run),
        }.items():
            p = approvals.parse(text)
            self.assertEqual((p.shape, p.command, p.reason), ("other", "", ""), name)
            out = approvals.assess(config.Config(Path("/x"), {}), p, WT)
            self.assertEqual(out["verdict"], "escalate", name)

    def test_a_live_codex_prompt_takes_its_own_reason_line(self):
        wrapped = "  Reason: New reason that a narrow\n  pane wraps\n\n"
        for name, live, want in (
            ("one line", "  Reason: New reason\n\n", "New reason"),
            ("wrapped", wrapped, "New reason that a narrow"),
            ("more lines", "  Reason: New reason\n\n  Permission rule: x\n\n", "New reason"),
        ):
            p = approvals.parse(two_codex_blocks(live=live))
            self.assertEqual((p.command, p.reason), ("git add x", want), name)

    def test_a_live_codex_prompt_without_a_reason_has_none(self):
        stray = "  Reason: Old reason\n\n"
        options = "› 1. Yes, proceed (y)\n  2. No (esc)\n\n"
        for name, text in {
            "old options": two_codex_blocks(),
            "agent output": two_codex_blocks(between="● Ran git status.\n\n"),
            "nothing between": two_codex_blocks(between=""),
            "old edit prompt": two_codex_blocks().replace("  $ git status\n\n", ""),
            "old command only": f"{stray}  $ git status\n\n  $ git add x\n\n{options}",
            "question only": f"{stray}  Would you like to run it?\n\n  $ git add x\n\n{options}",
            "frame only": f"{stray}╭{'─' * 40}╮\n  $ git add x\n\n{options}",
        }.items():
            p = approvals.parse(text)
            self.assertEqual((p.command, p.reason), ("git add x", ""), name)

    def test_a_stale_codex_reason_does_not_deny_the_live_command(self):
        p = approvals.parse(two_codex_blocks(old="  Reason: git push\n\n"))
        out = approvals.assess(config.Config(Path("/x"), {}), p, WT)
        self.assertEqual(out["verdict"], "allow")

    def test_a_codex_command_followed_by_more_text_is_not_parsed(self):
        text = pane("codex-git-add.txt").replace("x.py\n", "x.py\n  && git push\n")
        p = approvals.parse(text)
        self.assertEqual((p.shape, p.command), ("other", ""))

    def test_rules_and_bullets_inside_the_command_keep_the_live_header(self):
        p = approvals.parse(real_pane("git push origin x", "─" * 40, "● done"))
        self.assertEqual(p.shape, "claude")
        self.assertEqual(approvals.assess(config.Config(Path("/x"), {}), p, WT)["verdict"], "deny")

    def test_text_without_a_prompt_is_none(self):
        self.assertIsNone(approvals.parse("working on it\n"))
        self.assertIsNone(approvals.parse(""))


class Fixture(unittest.TestCase):
    def setUp(self):
        self.root = support.mkdtemp()
        (self.root / ".ravdo").mkdir()
        exe = self.root / "launcher"
        exe.write_text(LAUNCHER)
        exe.chmod(exe.stat().st_mode | stat.S_IXUSR)
        self.set_cfg({})
        env = patch.dict(os.environ, {"FAKE_VERBS": "capabilities launch read answer"})
        env.start()
        self.addCleanup(env.stop)

    def set_cfg(self, approvals_table, monitor="./monitor"):
        data = config.merge(
            config.DEFAULTS,
            {
                "project": {"name": "synthetic"},
                "worker": {
                    "launcher": "./launcher",
                    "monitor": monitor,
                    "approvals": approvals_table,
                },
            },
        )
        self.cfg = config.Config(self.root, data)

    def screen(self, text):
        """What the fake launcher's `read` returns, stored as the JSON it prints."""
        (self.root / "pane.json").write_text(json.dumps({"text": text}))

    def show(self, name):
        self.screen(pane(name))

    def calls(self):
        path = self.root / "calls.jsonl"
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text().splitlines()]

    def answers(self):
        return [req for verb, req in self.calls() if verb == "answer"]

    def approve(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = worker.main(self.cfg, ["approve", "rv1", "--worktree", WT, *args])
        return rc, out.getvalue(), err.getvalue()


class ApproveTest(Fixture):
    def test_allowed_command_is_printed_and_answered_once(self):
        self.show("claude-git-status.txt")
        rc, out, _ = self.approve()
        self.assertEqual(rc, 0)
        for text in ("git status --short", "Show the working tree state", "verdict: allow"):
            self.assertIn(text, out)
        self.assertEqual(self.answers(), [{"worker": "rv1", "key": "1"}])

    def test_env_prefixed_commands_escalate_in_both_shapes_and_once_answers_them(self):
        for name, key in (("claude-env-ravdo.txt", "1"), ("codex-env-ravdo.txt", "y")):
            self.show(name)
            before = len(self.answers())
            self.assertEqual(self.approve()[0], approvals.ESCALATED, name)
            self.assertEqual(len(self.answers()), before, name)
            self.assertEqual(self.approve("--once")[0], 0, name)
            self.assertEqual(self.answers()[-1]["key"], key, name)

    def test_denied_command_is_refused_with_guidance_for_the_worker(self):
        self.show("claude-git-push.txt")
        rc, out, _ = self.approve()
        self.assertEqual(rc, 0)
        self.assertIn("verdict: deny", out)
        (sent,) = self.answers()
        self.assertEqual((sent["worker"], sent["key"]), ("rv1", "esc"))
        self.assertIn("git push", sent["message"])
        self.assertIn(".ravdo/ravdo", sent["message"])
        self.assertIn("handoff", sent["message"])

    def test_codex_network_and_outside_worktree_commands_are_denied(self):
        for name in ("codex-curl.txt", "codex-rm-outside.txt"):
            self.show(name)
            self.assertEqual(self.approve()[0], 0, name)
            self.assertEqual(self.answers()[-1]["key"], "esc", name)

    def test_unknown_command_escalates_with_the_exact_question_and_sends_nothing(self):
        self.show("claude-unknown.txt")
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("ESCALATE", out)
        self.assertIn("python3 scripts/regen.py --all", out)
        self.assertIn("Regenerate the generated tables", out)
        self.assertEqual(self.answers(), [])

    def test_an_escalated_command_exits_3_names_the_reason_and_sends_nothing(self):
        for command, reason in (
            ("git status && git diff", "one simple command"),
            ("cat a $(git push)", "one simple command"),
            ("git commit --amend -m x", "`--amend`"),
            ("sed -n '1e git push' notes.txt", "`sed -n`"),
            ("grep -f/etc/passwd notes.txt", "`grep` option"),
            (".ravdo/ravdo changelog accept 1.2.0", "released changelog section"),
        ):
            with self.subTest(command=command):
                self.screen(real_pane(command))
                rc, out, _ = self.approve()
                self.assertEqual(rc, approvals.ESCALATED)
                self.assertIn("ESCALATE", out)
                self.assertIn(reason, out)
                self.assertEqual(self.answers(), [])

    def test_trust_prompt_always_escalates_and_refuses_every_flag(self):
        self.show("claude-trust.txt")
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("folder-trust", out)
        for flag in ("--once", "--always", "--deny"):
            rc, _, err = self.approve(flag)
            self.assertEqual(rc, 1, flag)
            self.assertIn("trust", err)
        self.assertEqual(self.answers(), [])

    def test_the_trust_escalation_suggests_no_approve_flag(self):
        for name in ("claude-trust.txt", "codex-trust.txt"):
            self.show(name)
            for args in ((), ("--dry-run",)):
                out = self.approve(*args)[1]
                (line,) = [x for x in out.splitlines() if x.startswith("ESCALATE:")]
                for text in ("worker approve", "--once", "--always", "--deny"):
                    self.assertNotIn(text, line, (name, args))
                self.assertIn("worker's pane", line, (name, args))

    def test_denying_a_prompt_without_a_command_calls_it_unrecognized(self):
        self.screen(OTHER_PANE)
        self.assertEqual(self.approve("--deny")[0], 0)
        (sent,) = self.answers()
        self.assertIn("declined an unrecognized prompt:", sent["message"])
        self.assertNotIn("`` ", sent["message"])
        self.assertNotIn("``:", sent["message"])
        self.assertIn("handoff", sent["message"])

    def test_an_unrecognized_prompt_is_not_called_folder_trust(self):
        self.screen(OTHER_PANE)
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("asks to run an unrecognized prompt", out)
        self.assertNotIn("folder-trust", out)
        line = approvals.blocked_line(self.cfg, "rv1", WT)
        self.assertIn("escalate unrecognized prompt", line)
        self.assertNotIn("folder-trust", line)
        self.show("claude-trust.txt")
        self.assertIn("escalate folder-trust prompt", approvals.blocked_line(self.cfg, "rv1", WT))

    def test_a_prompt_without_a_parsed_command_is_never_answered_yes(self):
        self.set_cfg({"always": True})
        always = "Do you want to make this edit?\n❯ 1. Yes\n  2. Yes, always\n  3. No\n"
        for text in (OTHER_PANE, always, stale_header_pane(), stale_codex_pane(), real_pane()):
            self.screen(text)
            for args in (("--once",), ("--once", "--dry-run"), ("--always",)):
                rc, out, err = self.approve(*args)
                self.assertEqual(rc, 1, (text, args))
                self.assertIn("no parsed command", err)
                self.assertNotIn("would answer", out)
            rc, out, _ = self.approve()
            self.assertEqual(rc, approvals.ESCALATED, text)
            self.assertIn("worker approve rv1 --deny", out)
            self.assertNotIn("--once", out)
        self.assertEqual(self.answers(), [])
        self.assertEqual(self.approve("--deny")[0], 0)
        self.assertEqual(len(self.answers()), 1)

    def test_auto_never_answers_from_a_stale_codex_command_line(self):
        self.set_cfg({"auto": True})
        self.screen(stale_codex_pane())
        line = approvals.blocked_line(self.cfg, "rv1", WT)
        self.assertIn("escalate unrecognized prompt", line)
        self.assertEqual(self.answers(), [])

    def test_dry_run_prints_the_verdict_and_sends_nothing(self):
        self.show("codex-git-add.txt")
        rc, out, _ = self.approve("--dry-run")
        self.assertEqual(rc, 0)
        self.assertIn("verdict: allow", out)
        self.assertEqual(self.answers(), [])

    def test_once_resolves_an_escalation_but_never_overrides_a_deny(self):
        self.show("claude-unknown.txt")
        self.assertEqual(self.approve("--once")[0], 0)
        self.assertEqual(self.answers(), [{"worker": "rv1", "key": "1"}])
        self.show("claude-git-push.txt")
        rc, _, err = self.approve("--once")
        self.assertEqual(rc, 1)
        self.assertIn("worker.approvals", err)
        self.assertEqual(len(self.answers()), 1)

    def test_deny_flag_declines_an_escalated_command_with_a_message(self):
        self.show("claude-unknown.txt")
        self.assertEqual(self.approve("--deny")[0], 0)
        (sent,) = self.answers()
        self.assertEqual(sent["key"], "esc")
        self.assertIn("declined `python3 scripts/regen.py --all`:", sent["message"])
        self.assertIn("handoff", sent["message"])

    def test_always_needs_the_config_to_say_so(self):
        self.show("claude-unknown.txt")
        rc, _, err = self.approve("--always")
        self.assertEqual(rc, 1)
        self.assertIn("worker.approvals", err)
        self.assertEqual(self.answers(), [])
        self.set_cfg({"always": True})
        self.assertEqual(self.approve("--always")[0], 0)
        self.assertEqual(self.answers(), [{"worker": "rv1", "key": "2"}])

    def test_no_flag_or_verdict_ever_answers_always(self):
        self.set_cfg({"always": True})
        for name in ("claude-git-status.txt", "codex-git-add.txt", "claude-git-push.txt"):
            self.show(name)
            self.approve()
        self.assertNotIn("2", [a["key"] for a in self.answers()])
        self.assertNotIn("p", [a["key"] for a in self.answers()])

    def test_always_is_refused_for_a_denied_command_even_when_configured(self):
        self.set_cfg({"always": True})
        self.show("claude-git-push.txt")
        self.assertEqual(self.approve("--always")[0], 1)
        self.assertEqual(self.answers(), [])

    def test_always_without_an_always_option_is_an_error(self):
        self.screen(
            pane("codex-curl.txt")
            .replace("  2. Yes, and don't ask again for commands that start with `curl` (p)\n", "")
            .replace("3. No", "2. No")
        )
        self.set_cfg({"always": True, "deny": []})
        rc, _, err = self.approve("--always")
        self.assertEqual(rc, 1)
        self.assertIn("no 'always' option", err)

    def test_a_prompt_that_can_only_switch_to_auto_mode_escalates(self):
        self.set_cfg({"always": True, "auto": True})
        self.screen(auto_only_pane())
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("auto mode is never chosen", out)
        self.assertNotIn("--once|", out)
        for flag in ("--once", "--always"):
            self.assertEqual(self.approve(flag)[0], 1, flag)
        self.assertIn("escalate git status", approvals.blocked_line(self.cfg, "rv1", WT))
        self.assertEqual(self.answers(), [])
        self.assertEqual(self.approve("--deny")[0], 0)
        self.assertEqual([a["key"] for a in self.answers()], ["2"])

    def test_pane_without_a_prompt_is_reported_not_answered(self):
        self.screen("working\n")
        rc, out, err = self.approve()
        self.assertEqual(rc, 1)
        self.assertIn("no approval prompt", err)
        self.assertEqual(self.answers(), [])

    def test_stale_prompt_is_not_answered(self):
        self.show("stale-after-answer.txt")
        self.assertEqual(self.approve()[0], 1)
        self.assertEqual(self.answers(), [])

    def test_launcher_without_the_optional_verbs_says_so(self):
        os.environ["FAKE_VERBS"] = "capabilities launch"
        self.show("claude-git-status.txt")
        rc, _, err = self.approve()
        self.assertEqual(rc, 1)
        self.assertIn("read", err)

    def test_usage_errors(self):
        for args in (
            ["approve"],
            ["approve", "rv1", "--once", "--deny"],
            ["approve", "rv1", "--x"],
        ):
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(worker.main(self.cfg, args), 2, args)
            self.assertIn("usage: ravdo worker approve", err.getvalue())

    def test_bad_config_fails_before_reading_the_pane(self):
        self.set_cfg({"allow": "git status"})
        self.show("claude-git-status.txt")
        rc, _, err = self.approve()
        self.assertEqual(rc, 1)
        self.assertIn("worker.approvals.allow", err)
        self.assertEqual(self.calls(), [])


class HerdrLauncherTest(unittest.TestCase):
    def done(self, out="", code=0):
        return type("Done", (), {"returncode": code, "stdout": out, "stderr": "boom"})()

    def test_capabilities_list_the_optional_verbs(self):
        rc, out = launcher_herdr.handle(None, "capabilities", [], {})
        self.assertEqual(rc, 0)
        self.assertEqual(out["verbs"], list(launcher.VERBS) + list(launcher.OPTIONAL_VERBS))

    def test_read_returns_the_visible_pane(self):
        with patch.object(launcher_herdr, "herdr", return_value=self.done("PANE")) as herdr:
            rc, out = launcher_herdr.handle(None, "read", [], {"worker": "rv1"})
        self.assertEqual((rc, out), (0, {"text": "PANE"}))
        herdr.assert_called_once_with("agent", "read", "rv1", "--source", "visible")

    def answer_blocked_agent(self, unblocks):
        """A fake herdr whose agent refuses prompts until a wait has seen it leave `blocked`."""
        calls, state = [], {"blocked": True}

        def herdr(*args):
            calls.append(args)
            if args[1] == "wait":
                state["blocked"] = not unblocks
                return self.done("{}", 0 if unblocks else 1)
            if args[1] == "prompt" and state["blocked"]:
                return self.done("agent_blocked", 1)
            return self.done("{}")

        payload = {"worker": "rv1", "key": "esc", "message": "Do X instead"}
        with patch.object(launcher_herdr, "herdr", side_effect=herdr):
            return launcher_herdr.handle(None, "answer", [], payload), calls

    def test_answer_waits_for_the_agent_to_unblock_before_the_message(self):
        result, calls = self.answer_blocked_agent(unblocks=True)
        self.assertEqual(result, (0, {"sent": True}))
        self.assertEqual([c[1] for c in calls], ["send-keys", "wait", "prompt"])
        self.assertEqual(calls[0], ("agent", "send-keys", "rv1", "esc"))
        wait = " ".join(calls[1])
        self.assertEqual(
            wait,
            "agent wait rv1 --until working --until idle --until done --timeout 5000",
        )
        self.assertEqual(calls[2], ("agent", "prompt", "rv1", "Do X instead"))

    def test_answer_keeps_the_message_back_while_the_agent_stays_blocked(self):
        (rc, out), calls = self.answer_blocked_agent(unblocks=False)
        self.assertEqual(rc, 1)
        self.assertIn("key sent, but the message was not", out["error"])
        self.assertEqual([c[1] for c in calls], ["send-keys", "wait"])

    def test_answer_without_a_message_sends_only_the_key(self):
        with patch.object(launcher_herdr, "herdr", return_value=self.done("{}")) as herdr:
            launcher_herdr.handle(None, "answer", [], {"worker": "rv1", "key": "1"})
        calls = [c.args for c in herdr.call_args_list]
        self.assertEqual(calls, [("agent", "send-keys", "rv1", "1")])

    def test_failures_and_bad_input_are_adapter_errors(self):
        with patch.object(launcher_herdr, "herdr", return_value=self.done("", 1)):
            rc, out = launcher_herdr.handle(None, "read", [], {"worker": "rv1"})
        self.assertEqual(rc, 1)
        self.assertIn("boom", out["error"])
        rc, out = launcher_herdr.handle(None, "answer", [], {"worker": "rv1"})
        self.assertEqual((rc, out["code"]), (1, "invalid-input"))
        rc, out = launcher_herdr.handle(None, "read", [], {"worker": ""})
        self.assertEqual((rc, out["code"]), (1, "invalid-input"))


class WatchEventTest(Fixture):
    def watch(self, statuses):
        monitor = self.root / "monitor"
        monitor.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "from pathlib import Path\n"
            "root = Path(os.environ['RAVDO_ROOT'])\n"
            "if sys.argv[1] == 'capabilities':\n"
            "    verbs = ['capabilities', 'status']\n"
            "    print(json.dumps({'protocol': 1, 'name': 's', 'verbs': verbs}))\n"
            "    sys.exit(0)\n"
            "q = (root / 'statuses').read_text().split()\n"
            "(root / 'statuses').write_text(' '.join(q[1:]))\n"
            "print(json.dumps({'status': q[0]}))\n"
        )
        monitor.chmod(monitor.stat().st_mode | stat.S_IXUSR)
        (self.root / "statuses").write_text(" ".join(statuses))
        handoff = self.root / "handoff.md"
        out = io.StringIO()
        with (
            patch.object(worker_common, "git_out", return_value="0"),
            patch.object(worker_launch.time, "sleep"),
            contextlib.redirect_stdout(out),
        ):
            worker_launch.watch(self.cfg, "rv1", self.root, handoff, base="main", interval=0)
        return out.getvalue().splitlines()

    def test_blocked_event_carries_the_command_and_the_verdict(self):
        self.show("claude-git-push.txt")
        lines = self.watch(["blocked", "blocked", "gone"])
        (line,) = [line for line in lines if line.startswith("BLOCKED")]
        self.assertTrue(
            line.startswith("BLOCKED: needs approval: deny git push origin feat/rv-1-demo")
        )
        self.assertIn("(rule: git push)", line)
        self.assertTrue(line.endswith("worker approve rv1"))
        self.assertEqual(self.answers(), [])

    def test_escalated_event_says_the_human_decides(self):
        self.show("claude-unknown.txt")
        lines = self.watch(["blocked", "gone"])
        self.assertIn("BLOCKED: needs approval: escalate python3 scripts/regen.py --all", lines[0])
        self.assertIn("worker approve rv1", lines[0])

    def test_a_multi_line_command_stays_on_one_blocked_line(self):
        self.screen(real_pane("git status", "git diff"))
        lines = self.watch(["blocked", "gone"])
        self.assertIn("escalate git status\\ngit diff", lines[0])
        self.assertIn("worker approve rv1", lines[0])

    def test_unreadable_pane_keeps_the_plain_blocked_line(self):
        os.environ["FAKE_VERBS"] = "capabilities launch"
        self.show("claude-git-status.txt")
        self.assertEqual(self.watch(["blocked", "gone"])[0], "BLOCKED: needs approval")

    def test_auto_answers_allow_and_deny_verdicts_only_when_configured(self):
        self.show("claude-git-status.txt")
        self.watch(["blocked", "gone"])
        self.assertEqual(self.answers(), [])
        self.set_cfg({"auto": True})
        lines = self.watch(["blocked", "gone"])
        self.assertIn("answered once", lines[0])
        self.assertEqual([a["key"] for a in self.answers()], ["1"])
        self.show("claude-unknown.txt")
        lines = self.watch(["blocked", "gone"])
        self.assertNotIn("answered", lines[0])
        self.assertEqual(len(self.answers()), 1)

    def test_bad_approvals_config_does_not_break_the_watch(self):
        self.set_cfg({"allow": "oops"})
        self.show("claude-git-status.txt")
        self.assertEqual(self.watch(["blocked", "gone"])[0], "BLOCKED: needs approval")


class ProfileTest(unittest.TestCase):
    def test_optional_verbs_validate_their_input(self):
        self.assertEqual(launcher.read_problems({"worker": "w"}), "")
        self.assertTrue(launcher.read_problems({"worker": ""}))
        self.assertEqual(launcher.answer_problems({"worker": "w", "key": "1"}), "")
        self.assertEqual(launcher.answer_problems({"worker": "w", "key": "1", "message": "m"}), "")
        for bad in ({"worker": "w"}, {"worker": "w", "key": "1", "message": 3}, []):
            self.assertTrue(launcher.answer_problems(bad), bad)


if __name__ == "__main__":
    unittest.main()
