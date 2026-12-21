"""Worker approval prompts: parse the pane, apply the config policy, answer or escalate."""

import contextlib
import io
import json
import os
import stat
import unittest
from pathlib import Path
from unittest.mock import patch

import support  # noqa: F401
from ravdo import approvals, config, launcher, launcher_herdr, worker

PANES = support.REPO / "tests" / "fixtures" / "approval-panes"
WT = "/work/demo-wt"
OTHER_PANE = "Do you want to make this edit to x.py?\n❯ 1. Yes\n  2. No\n"

LAUNCHER = r"""#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
root = Path(os.environ["RAVDO_ROOT"])
verbs = os.environ.get("FAKE_VERBS", "capabilities launch read answer").split()
if sys.argv[1] == "capabilities":
    print(json.dumps({"protocol": 1, "name": "synthetic", "verbs": verbs}))
    sys.exit(0)
req = json.load(sys.stdin)
with (root / "calls.jsonl").open("a") as fh:
    fh.write(json.dumps([sys.argv[1], req]) + "\n")
if sys.argv[1] == "read":
    print(json.dumps({"text": (root / "pane.txt").read_text()}))
else:
    print(json.dumps({"sent": True}))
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


def verdict(command, cfg=None, worktree=WT):
    return approvals.classify(cfg or config.Config(Path("/x"), {}), command, worktree)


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


class PolicyTest(unittest.TestCase):
    def test_allowed_commands(self):
        for command in (
            "git status --short",
            "git add framework/lib/ravdo/approvals.py",
            "git commit -m 'feat: x'",
            "git diff",
            ".ravdo/ravdo check --jobs 4",
            "./.ravdo/ravdo format",
            "RAVDO_JOBS=4 .ravdo/ravdo check",  # RV-69: env-prefixed
            "env RAVDO_JOBS=1 .ravdo/ravdo test --full",
            "cat tests/test_x.py",
            "ls -la framework/lib",
            "git status && git diff",
            "cat /work/demo-wt/README.md",
            "git status 2>/dev/null",
        ):
            self.assertEqual(verdict(command)["verdict"], "allow", command)

    def test_denied_commands(self):
        for command in (
            "git push origin main",
            "git remote add origin x",
            "git fetch",
            "git pull",
            "git clone x",
            "gh pr create",
            "curl -sSL https://example.invalid/x",
            "wget x",
            "pip install requests",
            "npm install",
            "cargo install ripgrep",
            "rm -rf build",
            "git clean -fd",
            "git reset --hard HEAD~1",
            "cat /etc/passwd",
            "ls ../other",
            "cat ~/.ssh/id_x",
            "git status && git push",
            "RAVDO_JOBS=4 git push",
            "echo hi > /tmp/x",
            "git status --porcelain=v1 --git-dir=/elsewhere/.git",
        ):
            self.assertEqual(verdict(command)["verdict"], "deny", command)

    def test_everything_else_escalates(self):
        for command in (
            "python3 scripts/regen.py --all",
            "git status; python3 x.py",
            "git commit -m $(cat msg)",
            "git commit -m `cat msg`",
            "LD_PRELOAD=lib/x.so git status",
            "git -C other status",
            "bash -c 'git status'",
            "git status 'unclosed",
            "",
        ):
            self.assertEqual(verdict(command)["verdict"], "escalate", command)

    def test_a_grep_pattern_is_not_read_as_a_path(self):
        for command in (
            'grep -E "/home/|@" notes.txt',
            'grep -nE "/home/|@" notes.txt docs/a.md',
            "grep -- /etc/x notes.txt",
            "grep -n -A 3 -m1 /etc/x notes.txt",
            "grep -rn --include=*.py /etc/x framework",
            "grep -e /etc/x -e /usr/y notes.txt",
            "grep -ne /etc/x notes.txt",
            "grep --regexp=/etc/x notes.txt",
            "grep --regexp /etc/x notes.txt",
            "grep -n '..' notes.txt",
            "git diff | grep /etc/x",
            'grep -E "/home/[^/]+" notes.txt',  # RV-177: a quoted glob never expands
            "grep '/etc/*' notes.txt",
            'grep "/etc/pass?d" notes.txt',
            r"grep /etc/\[p]asswd notes.txt",
            'grep -e "/usr/{a}" notes.txt',
            "grep -e'/etc/[x]' notes.txt",
            "grep --regexp='/etc/x?' notes.txt",
            'grep "/etc/\\[x]" notes.txt',
            "git status && grep '/etc/[x]' notes.txt",
            "grep '/etc/[x]' notes.txt 2>/dev/null",
            "grep '/etc/[x]' notes.txt 2>&1 | head",
            'grep -e ";" -e "/home/[x]" notes.txt',  # RV-205: a quoted operator is a word
            "grep -E '/etc/[x]|/usr/y' notes.txt",
            r"grep -e \< -e \> -e '&&' -e '/etc/[x]' notes.txt",
            "grep ';' notes.txt | grep '/etc/[x]'",
            "grep -e '/etc/[x]' notes.txt \"a;b\" 2>/dev/null",
            "grep -e '/etc/[x]' notes.txt x\r",
            "grep '/etc/[x]' src/*.py",  # no quoted operator: an unquoted glob changes nothing
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")
        self.assertEqual(verdict("grep /etc/x notes.txt", worktree="")["verdict"], "allow")

    def test_a_grep_file_argument_outside_the_worktree_is_still_denied(self):
        for command in (
            'grep -E "/home/|@" /etc/passwd',
            "grep x notes.txt ../other",
            "grep /etc/x /etc/x",
            "grep -e x /etc/passwd",
            "grep /etc/passwd -e x",  # an -e after it makes the first word a file
            "grep /etc/passwd -ex",
            "grep -f /etc/patterns notes.txt",
            "grep --file=/etc/patterns notes.txt",
            "grep /etc/passwd -f patterns.txt",
            "grep --file patterns.txt /etc/passwd",
            "grep -d skip x /etc/passwd",  # an option the policy does not know
            "grep -A x /etc/passwd",
            "grep -r /etc/*",  # the shell can expand a pattern into files
            "grep /etc/pass?d",
            "grep /etc/[p]asswd",
            'grep "/etc/"* notes.txt',  # one unquoted glob character is enough
            "grep /etc/'pass'?d",
            "grep '/etc/'[p]asswd",
            r"grep '/etc/\'* notes.txt",
            r'grep "a\"" /etc/*',
            "grep '/home/[x]' /etc/passwd",
            "grep -e '[x]' /etc/*",
            "grep '/etc/[x]' notes.txt && grep /etc/*",
            # on a line with a live expansion, quoting is not trusted
            'grep "/etc/[$X]" notes.txt',
            "grep '/etc/[x]' {a,b}",
            "grep '/etc/[x]' $'y' notes.txt",
            "grep x < /etc/passwd",
            "POSIXLY_CORRECT=1 grep -f /etc/x notes.txt",
        ):
            self.assertEqual(verdict(command)["verdict"], "deny", command)

    def test_a_quoted_glob_never_softens_a_deny_on_a_line_the_policy_may_misread(self):
        for command in (
            "grep '<' notes.txt '/etc/pass*'",  # a quoted operator is read as a redirect
            r"grep \> notes.txt '/etc/pass*'",
            "grep ';' grep '/etc/pass*'",
            "grep 5 >out '/etc/pass*'",  # bash reads 5 as an argument, the policy as a descriptor
            "grep '5'>out '/etc/pass*'",
            "grep -e\r '/etc/pass*'",  # bash does not end a word at a carriage return
            "'X=1' grep '/etc/pass*'",  # bash does not read a quoted assignment
            "grep -e ';' '/etc/pass*'",  # after -e, every other word is a file
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_a_quoted_glob_is_trusted_beside_a_redirect(self):
        for command in (
            'grep "/etc/[x]" notes.txt > out.txt',  # RV-232
            "grep '/etc/[x]' notes.txt >>out.txt",
            "grep '/etc/[x]' < notes.txt",
            "grep '/etc/[x]' notes.txt 2>err.txt",
            "grep '/etc/[x]' notes.txt >out.txt 2>&1",
            "grep '/etc/[x]' notes.txt >&-",
            "grep 5>out.txt '/etc/[x]' notes.txt",
            "grep -e >out.txt '/etc/[x]' notes.txt",
            "grep -e ';' -e '/etc/[x]' notes.txt > out.txt",
            "grep '/etc/[x]' notes.txt > out.txt | head",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_redirect_does_not_hide_a_file_or_a_target_outside_the_worktree(self):
        for command in (
            "grep x '/etc/[x]' > out.txt",
            "grep -e x '/etc/[x]' > out.txt",
            "grep '/etc/[x]' notes.txt > /etc/y",
            "grep x notes.txt > '/etc/[x]'",
            "grep '/etc/[x]' < '/etc/pass*'",
            "grep >&-x '/etc/[x]'",  # `x` is the pattern, so the glob is a file
            "grep '/etc/[x]' ';' * > out.txt",  # the guard beside an unquoted glob stays
            "grep '/etc/[x]' notes.txt $Y > out.txt",  # as does the one beside an expansion
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_a_redirect_leaves_the_option_glob_rule_to_judge_a_quoted_pattern(self):
        out = verdict("grep '/etc/[x]' notes.txt * > out.txt")
        self.assertEqual(out["verdict"], "escalate")
        self.assertIn("can become an option", out["reason"])

    def test_a_quoted_glob_beside_a_redirect_bash_may_name_is_never_allowed(self):
        # bash drops `{v}` before a redirect, so the first -e takes the second as its pattern.
        for command, want in (
            ("grep -e {v}>out -e '/etc/[x]' notes.txt", "escalate"),
            ("grep -e {v}</dev/null -e '/etc/[x]' notes.txt", "escalate"),
            # `{` counts as an unquoted glob, so the quoted `;` keeps the pattern checked
            ("grep -e {v}>>out -e ';' -e '/etc/[x]' notes.txt", "deny"),
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], want)

    def test_a_named_redirect_escalates(self):
        # bash drops `{v}` or `{a[0]}` before `<` or `>`, so the words it runs are not those read.
        for command in (
            "grep -e {v}>o -e /etc/passwd",
            "grep -e {v}>>o -e /etc/passwd",
            "grep -e {v}<o -e /etc/passwd",
            "grep -e {v}>&2 -e /etc/passwd",
            "grep -e {_v1}>o -e /etc/passwd",
            "grep -e {a[0]}>o -e /etc/passwd",
            "grep -e {a[b[0]]}>o -e /etc/passwd",
            'grep -e {a["1 + 1"]}>o -e /etc/passwd',  # a subscript may quote a space or operator
            'grep -e {a["1|2"]}>o -e /etc/passwd',
            "grep -e 2>&-{v}>o -e /etc/passwd",  # a word starts after a closed descriptor
            "grep -e <& -{a[0]}>o -e /etc/passwd",
            "cat notes.txt | grep -e {v}>o -e /etc/passwd",
            "grep x notes.txt {v}>o",  # harmless, but the policy does not judge the form
            "ls {v}</dev/null",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "escalate")
        out = verdict("grep -e {v}>o -e /etc/passwd", worktree="")
        self.assertEqual(out["verdict"], "escalate")
        self.assertIn("{v}", out["reason"])

    def test_a_named_redirect_never_softens_a_deny(self):
        for command in (
            "cat /etc/passwd {v}>o",
            "cat notes.txt {v}>/etc/x",
            "git push {v}>o",
            "ls {v}>o; curl x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_braces_that_cannot_name_a_redirect_stay_allowed(self):
        for command in (
            "grep x x{v}>o",
            "grep x {v}x>o",
            "grep x '{v}'>o",
            r"grep x \{v}>o",
            r"grep x {v\}>o",
            "grep '{v}>o' notes.txt",
            "ls x\r{v}>o",  # a carriage return does not end a word
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_quoted_operator_is_not_trusted_beside_an_unquoted_glob(self):
        # A file named `-e` or `-f` makes the glob an option; the quoted word is then a file.
        for command in (
            "grep -r -e* -e '/etc/[x]' ';'",
            "grep '/etc/[x]' ';' *",
            "grep '/etc/[x]' * '|'",
            "grep '/etc/[x]' \r *",
            "grep ';' notes.txt | grep '/etc/[x]' ?e",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_a_grep_pattern_beside_a_glob_that_can_become_an_option_escalates(self):
        # A file named `-e` makes the glob an option; the pattern can then be read as a file.
        for command in (
            "grep /etc/passwd *",  # RV-231
            "grep /etc/passwd * notes.txt",
            "grep /etc/passwd *.txt",  # `-e.txt` is `-e` with the value `.txt`
            "grep ../x ?e",
            "grep /etc/passwd [-]e",
            'grep /etc/passwd ""*',
            "grep -e* -e /etc/passwd notes.txt",  # `-e*` can be `-e`, which takes the next word
            '"grep" "-e"* -e /etc/passwd notes.txt',
            "grep -ne* -e /etc/passwd notes.txt",
            "grep --regexp=/etc/passwd notes.txt *",
            "grep -e /etc/passwd notes.txt *",  # looser than bash: the glob's place is not judged
            "grep -- /etc/passwd *",  # nor is `--`
            "grep /etc/passwd * 2>/dev/null",
            "grep /etc/passwd * ';'",
            "env grep /etc/passwd *",
            "RAVDO_X=1 grep /etc/passwd *",
            "git status && grep -rn /usr/bin * | head",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "escalate")
        self.assertEqual(verdict("grep /etc/x *", worktree="")["verdict"], "escalate")
        reason = verdict("grep /etc/passwd ?e")["reason"]
        self.assertIn("`?e` can become an option", reason)
        self.assertIn("`/etc/passwd`", reason)

    def test_a_glob_that_can_become_an_option_never_softens_a_deny(self):
        for command in (
            "grep /etc/x * /etc/passwd",
            "grep /etc/x * > /etc/y",
            "grep /etc/x *; git push",
            "cat /etc/passwd && grep /etc/x *",
            "grep * -e ../secret",  # an -e after a non-option word leaves no pattern unchecked
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"deny": ["grep"]}}})
        self.assertEqual(verdict("grep /etc/x *", cfg)["verdict"], "deny")

    def test_a_glob_beside_a_grep_pattern_stays_allowed_when_nothing_outside_can_be_read(self):
        for command in (
            "grep -n TODO *",  # a pattern that is no outside path
            "grep foo *.py",
            "grep -rn TODO * | head",
            "grep /work/demo-wt/x *",
            "grep /dev/null *",
            "grep /etc/x src/*.py",  # a literal start cannot become an option
            "grep /etc/x notes*",
            "grep /etc/x .??*",
            "grep -rn --include=*.py /etc/x framework",
            "grep --color=? /etc/x notes.txt",
            "grep /etc/x '*'",  # a quoted or escaped glob never expands
            r"grep /etc/x \*",
            "grep /etc/x '*'e*",
            "grep /etc/x '*' > out.txt",
            "grep /etc/x notes.txt | ls *",  # another command's glob
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_glob_that_can_become_an_option_of_an_allowed_command_escalates(self):
        # The shell expands the glob into file names; one starting with `-` is read as an option.
        for command in (
            "sed -n p *",  # RV-245: a file named `-e1e id` adds a script that runs `id`
            "sed -n 1p *.txt",
            "sed -n p notes.txt ?e*",
            "wc -*",
            "sed -n p -- *",  # looser than the command: the glob's place is not judged
            "sed -n p [-]*",
            'sed -n p ""*',
            "wc *",  # a file named `--files0-from=.list` reads the files `.list` names
            "wc -l *.txt",
            "git add *",  # a file named `-f` adds ignored files
            "git commit -m x *",  # a file named `--amend` rewrites a commit
            "git diff *",
            "git log -o*",
            ".ravdo/ravdo records check *",
            "env sed -n p *",
            "RAVDO_X=1 wc *",
            "sed -n p * 2>/dev/null",
            "git status && sed -n p * | head",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("can become an option", out["reason"])
        self.assertEqual(verdict("wc *", worktree="")["verdict"], "escalate")
        reason = verdict("wc -l ?e")["reason"]
        self.assertIn("`?e` can become an option of `wc`", reason)

    def test_a_glob_that_can_become_an_option_holding_a_path_escalates(self):
        # A folder named `--file=..` makes `*/x` the option `--file=../x`, outside the worktree.
        for command in (
            "grep x */x",  # RV-245
            "grep -rn TODO */",
            "grep TODO */*.py",
            "grep x ?e/x",
            "grep x [-]*/x",
            "grep x -f*/x",
            'grep x *"/"x',
            r"grep x *\/x",
            "grep x --file=*/x",
            "grep x --exclude-from=?./x notes.txt",
            "git diff */x",  # a folder named `--output=..` writes `../x`
            "git diff --output=*/x",
            "wc -l */x",
            "sed -n p */x",
            "env grep x */x",
            "git status && grep x */x",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("can become an option", out["reason"])

    def test_a_glob_stays_allowed_when_no_option_it_becomes_matters(self):
        for command in (
            "ls *",  # no option of `ls`, `cat`, `head`, `tail` or `pwd` opens or writes a file
            "ls -d */",
            "cat */x",
            "cat -- *",
            "head -n 5 *",
            "tail -n 5 */*.log",
            "pwd *",
            "grep -n TODO *",  # a file name holds no `/`, and `grep` writes and runs nothing
            "grep foo *.py",
            "grep -rn --include=*.py x src",
            "grep x ./*/x",  # a literal start cannot become an option
            "grep x src/*/x",
            "grep x -- src/*",
            "sed -n p ./*",
            "wc -l ./*.md",
            "wc -l src/*.py",
            "git add ./*",
            "git add src/*.py",
            "git add '*.py'",  # a quoted or escaped glob never expands
            r"git add \*",
            "git diff '*/x'",
            "git diff '*'/x",
            "git log --format=%h*",  # a literal `--name=` keeps the word that option
            "sed -n 1p notes.txt | cat *",  # another command's glob
            "wc -l notes.txt && ls *",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_glob_that_can_become_any_commands_option_never_softens_a_deny(self):
        for command in (
            "sed -n p * /etc/passwd",
            "grep x */x /etc/passwd",
            "git diff */x ../y",
            "git add *; git push",
            "cat /etc/passwd && wc *",
            "wc * > /tmp/x",
            "git push */x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"deny": ["wc"]}}})
        self.assertEqual(verdict("wc *", cfg)["verdict"], "deny")

    def test_a_configured_rule_does_not_trust_a_glob_that_can_become_an_option(self):
        allow = ["python3 scripts/*"]
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": allow}}})
        self.assertEqual(verdict("python3 scripts/x.py src/*", cfg)["verdict"], "allow")
        for command in ("python3 scripts/x.py *", "python3 scripts/x.py */y"):
            with self.subTest(command=command):
                self.assertEqual(verdict(command, cfg)["verdict"], "escalate")

    def test_a_grep_command_is_split_the_way_bash_splits_it(self):
        for command in (
            "grep '<' notes.txt /etc/passwd",  # a quoted operator is an ordinary word
            r"grep \> notes.txt /etc/passwd",
            "grep ';' grep /etc/passwd",
            "grep 5 >out /etc/passwd",  # a number apart from `>` is a word, not a descriptor
            "grep -e\r /etc/passwd",  # only space and tab separate words
            "grep '5'>out /etc/passwd",  # a quoted number is not a descriptor
            r"grep \5>out /etc/passwd",
            "grep 5&>out /etc/passwd",  # `&>` takes no descriptor
            "grep 2147483648>out /etc/passwd",  # too large for a descriptor
            "grep x 5>/etc/passwd",
            "grep >&-x /etc/passwd",  # `-` after `>&` ends the redirect: `x` is the pattern
            "grep <& -x /etc/passwd",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_a_quoted_operator_or_a_real_descriptor_is_not_over_denied(self):
        for command in (
            "grep '<' notes.txt",
            r"grep \> notes.txt",
            "grep ';' notes.txt",
            "grep '|' notes.txt",
            "grep -e '&&' notes.txt",
            "grep '(' notes.txt",
            "grep '' notes.txt",
            "grep ';' curl",  # curl is a file here, not a second command
            "grep 2>/dev/null /etc/x notes.txt",  # the descriptor is not the pattern
            "grep\t/etc/x\tnotes.txt 2>&1|head",
            "grep /etc/x notes.txt 2>&-",
            "grep '>&-x' notes.txt",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_redirect_another_shell_reads_differently_escalates(self):
        # (line, the form the reason names); the comments give the other shell's reading (RV-249).
        for command, form in (
            ("ls &>o curl", "&>"),  # dash: `ls &`, then `>o curl` runs curl
            ("ls &>>o curl", "&>>"),
            ("ls {v}&>o", "&>"),
            ("grep '/etc/[x]' notes.txt &>out.txt", "&>"),
            ("grep 12>o /etc/passwd", "12"),  # dash, zsh: `12` is the pattern, so a file is read
            ("grep -e 2147483648>o -e /etc/passwd notes.txt", "2147483648"),  # busybox sh drops it
            ("grep 2147483647>out /etc/x notes.txt", "2147483647"),
            ("grep 05<o /etc/passwd", "05"),
            ("cat notes.txt | grep 10>>o /etc/passwd", "10"),
            ("ls 2>&-12>o", ">&-"),
            ("grep -e >! x -e /etc/passwd notes.txt", ">!"),  # zsh: `x` is the target
            ("grep -e >>! x -e /etc/passwd notes.txt", ">>!"),
            ("grep -e >&! x -e /etc/passwd notes.txt", ">&!"),
            ("cat notes.txt >!/etc/x", ">!"),  # zsh writes /etc/x
            ("grep -e >&-x -e /etc/passwd notes.txt", ">&-"),  # zsh, busybox sh: a file `-x`
            ("grep -e >& -x -e /etc/passwd notes.txt", ">& -"),
            ("grep -e 2>&-x -e /etc/passwd notes.txt", ">&-"),
            ("grep -e <&-x -e /etc/passwd notes.txt", "<&-"),
            ('grep -e >&-"x" -e /etc/passwd notes.txt', ">&-"),
            ("grep -e {v} >o -e /etc/passwd notes.txt", "{v}"),  # zsh: still the redirect's name
            ("grep -e {_a1}\t>>o -e /etc/passwd", "{_a1}"),
            ("grep -e {1} <o -e /etc/passwd", "{1}"),
            ("grep -e {v}  >&2 -e /etc/passwd", "{v}"),
            ("grep x notes.txt {v} >o", "{v}"),
            ("grep -e <->x /etc/passwd", "<->"),  # zsh: a glob such as `1x`, not two redirects
            ("grep -e <1-3>x /etc/passwd", "<1-3>"),
            ("cat notes.txt >=ls", ">="),  # zsh writes over the command `ls`
            ("cat < =ls", "< ="),
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn(f"`{form}`", out["reason"])
                self.assertIn("another shell", out["reason"])

    def test_a_redirect_another_shell_reads_differently_never_softens_a_deny(self):
        for command in (
            "cat /etc/passwd &>o",
            "git push 12>o",
            "ls >!o; curl x",
            "grep 5&>out /etc/passwd",
            "grep 2147483648>out /etc/passwd",
            "grep >&-x /etc/passwd",
            "cat <->x /etc/passwd",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_a_redirect_every_probed_shell_reads_like_bash_stays_allowed(self):
        for command in (
            "ls >o",
            "ls 5>o",
            "ls 0<notes.txt",
            "ls >o 2>&1",
            "ls 2>&-",
            "ls >&- x",
            "ls >&-; ls <&-|head",
            "ls 2>&-\tx",
            "ls >&o",
            "ls x12>o",
            "ls 12 >o",
            "ls '12'>o",
            "ls > !o",
            r"ls >\!o",
            "ls ! >o",
            "ls {v} 2>o",  # a descriptor before `>` leaves `{v}` a word in every probed shell
            "ls {v} x >o",
            "ls x{v} >o",
            "ls '{v}' >o",
            "ls {a-b} >o",
            "ls {} >o",
            "ls >-x",
            "ls >o=1",
            "ls >'=ls'",
            "grep '&>' notes.txt",
            r"grep \&\>o notes.txt",
            "grep '12>o' notes.txt",
            "grep '>!' notes.txt",
            "grep '>&-x' notes.txt",
            "grep '<->' notes.txt",
            "grep '>=ls' notes.txt",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_word_zsh_may_replace_with_a_command_path_escalates(self):
        # (line, the word the reason names); each was expanded by zsh 5.9 (RV-269).
        for command, word in (
            ("git diff --src-prefix =ls", "=ls"),
            ("git diff --src-prefix\t=ls HEAD", "=ls"),
            ("cat =ls", "=ls"),
            ("ls ==ls", "==ls"),  # zsh looks up the command `=ls`
            ("=ls", None),  # no allow rule matches a command word `=ls`
            ("ls notes.txt && cat =ls", "=ls"),
            ("ls | grep =ls", "=ls"),  # a pattern is a word too
            ("grep -e =ls notes.txt", "=ls"),
            ("ls =/bin/ls", "=/bin/ls"),
            ('ls ="ls"', '="ls"'),  # quoting what follows changes nothing
            ("ls ='ls'", "='ls'"),
            (r"ls =\ls", r"=\ls"),
            ("ls =l's'", "=l's'"),
            ("ls =''ls", "=''ls"),
            ('ls ""=ls', '""=ls'),  # empty quotes leave `=` first
            ("ls ''=ls", "''=ls"),
            ('ls ""\'\'""=ls', '""\'\'""=ls'),
            ('cat notes.txt >""=ls', '""=ls'),  # a redirect target: zsh writes over `ls`
            ("cat notes.txt > ''=ls", "''=ls"),
            ("RAVDO_JOBS==ls .ravdo/ravdo check", "RAVDO_JOBS==ls"),  # an assignment
            ("A=x:=ls ls", "A=x:=ls"),
            ('A=""=ls ls', 'A=""=ls'),
            ('A=x:""=ls ls', 'A=x:""=ls'),
            ('A=x":"=ls ls', 'A=x":"=ls'),  # a quoted `:` still separates
            (r"A=x\:=ls ls", r"A=x\:=ls"),
            ('A="x:"=ls ls', 'A="x:"=ls'),
            ("env A==ls ls", "A==ls"),  # zsh with magicequalsubst, as for the next four
            ("git diff --src-prefix==ls", "--src-prefix==ls"),
            ("git diff --src-prefix=x:=ls", "--src-prefix=x:=ls"),
            ('git diff --src-prefix=""=ls', '--src-prefix=""=ls'),
            ("grep a==b notes.txt", "a==b"),  # looser than zsh, which keeps this one
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                if word:
                    self.assertIn(f"`{word}`", out["reason"])
                    self.assertIn("zsh", out["reason"])

    def test_a_zsh_command_path_behind_a_parameter_zsh_drops_escalates(self):
        # zsh 5.9 reads each word as `=ls`: `$^`, `$=` and `$~` with nothing to name leave
        # nothing, also inside double quotes, so the `=` after them comes first (RV-269).
        for command in (
            "ls >$^''=''ls\"\"",  # a redirect target: zsh writes over `ls`
            "cat $^''=ls",
            "cat $=''=ls",
            'cat $~""=ls',
            'cat "$^"=ls',
            'cat "$="=ls',
            "cat $=^''=ls",
            "cat $~*=ls",
            "cat $=@=ls",
            "cat $^__=ls",  # an unset name
            "A=$^''=ls ls",
            "A=x:$=''=ls ls",
            "git diff --src-prefix $~''=ls",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("zsh", out["reason"])

    def test_a_zsh_command_path_under_another_rule_still_escalates(self):
        for command in (
            "ls $x=ls",
            "ls ${x}=ls",
            "ls {=ls,b}",
            "ls ={ls,cat}",
            "cat =(ls)",
            "cat >=ls",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "escalate")

    def test_a_configured_rule_does_not_allow_a_zsh_command_path(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["*"]}}})
        for command in ("=ls", "python3 =ls"):
            with self.subTest(command=command):
                out = verdict(command, cfg)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("zsh", out["reason"])

    def test_a_zsh_command_path_never_softens_a_deny(self):
        for command in (
            "cat =ls /etc/passwd",
            "git push =ls",
            "ls =ls; curl x",
            "A==ls git push",
            "cat =ls ../x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_an_equals_sign_zsh_keeps_stays_allowed(self):
        for command in (
            "ls '=ls'",
            'ls "=ls"',
            r"ls \=ls",
            "ls =",
            "grep -c = notes.txt",
            "grep = notes.txt; ls",
            "ls x=ls",
            "ls x:=ls",
            "git diff --src-prefix=ls",
            "git log --format=%H",
            'ls "x"=ls',
            "ls ' '=ls",
            "ls \" \"''=ls",
            "ls x''=ls",
            "grep '==' notes.txt",
            'grep "a==b" notes.txt',
            r"grep a=\=b notes.txt",
            "git commit -m 'set x ==y'",
            "RAVDO_JOBS=4 .ravdo/ravdo check",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_zsh_extended_glob_that_can_become_an_option_escalates(self):
        # (line, the word the reason names); zsh 5.9 with `extendedglob` expanded each to a
        # file or folder name that starts with `-` (RV-270).
        for command, word in (
            ("sed -n p ^x", "^x"),
            ("sed -n p ^", "^"),
            ("git add -^x", "-^x"),
            ('sed -n p ""^x', "^x"),  # empty quotes leave `^` first
            ("git add ^x", "^x"),
            ("git log ^main", "^main"),  # a git revision zsh reads as a glob
            ("wc -l notes.txt ^x", "^x"),
            ("sed -n p a#-*", "a#-*"),  # `#` lets `a` occur no times
            ("sed -n p .#-x", ".#-x"),
            ("sed -n p %#?e*", "%#?e*"),
            ("sed -n p 'a'#-*", "a#-*"),  # a quoted character repeats too
            (r"sed -n p \a#-*", "a#-*"),
            ('sed -n p ""a#-*', "a#-*"),
            ("git add a#b#-x", "a#b#-x"),
            ("git add -#x", "-#x"),
            ("git log -S#x", "-S#x"),
            ("git log --include=#*", "--include=#*"),  # no `=` at all: `--include`
            ('git log --include=""#*', "--include=#*"),
            ("git add --include~x=*", "--include~x=*"),  # `~x=*` is excluded: `--include`
            ("git log --a#=x", "--a#=x"),
            ("git diff a#-x/y", "a#-x/y"),
            ("git diff ^s/x", "^s/x"),
            ("grep x ^s/x", "^s/x"),  # a folder `--file=..` makes it a path
            ("grep x a#-*/x", "a#-*/x"),
            (".ravdo/ravdo records list ^x", "^x"),
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn(f"`{word}`", out["reason"])
                self.assertIn("can become an option", out["reason"])
                self.assertIn("zsh", out["reason"])

    def test_a_glob_behind_a_parameter_zsh_drops_escalates(self):
        # zsh 5.9, also without `extendedglob`: `$^`, `$=` and `$~` with nothing to name
        # leave nothing, so the glob after them comes first.
        for command in (
            "sed -n p $=''*",
            'git add "$~"*',
            "wc -l $^''?e*",
            "git add $=''[-]x",
            "git add $=''^x",
            'git add "$^"^x',
            "git add $=''a#-*",
            "grep x $=''*/x",
            "grep x $^''^s/x",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("can become an option", out["reason"])
                self.assertIn("zsh", out["reason"])

    def test_a_zsh_exclusion_that_leaves_an_outside_path_escalates(self):
        # zsh 5.9 with `extendedglob` passes only what precedes `~`: `../x`, while the whole
        # word reads as a path inside the worktree.
        for command, left in (
            ("cat ../x~/../demo-wt/y*", "../x"),
            ("cat ../x~/../demo-wt/y#", "../x"),
            ("cat ../x~/../demo-wt/^y", "../x"),
            ("ls ../x~/../demo-wt/?", "../x"),
            ("ls ../x~/../demo-wt/[y]", "../x"),
            ("ls ../x~'/../demo-wt/y'*", "../x"),
            ('ls ..""/x~/../demo-wt/y*', "../x"),
            ("ls sub/../../x~/../demo-wt/y*", "sub/../../x"),
            ("ls ../^q~/../demo-wt/y", "../^q"),
            ("ls ../x~y~/../demo-wt/z*", "../x"),
            ("cat notes.txt >../x~/../demo-wt/y*", "../x"),
            ("cat < ../x~/../demo-wt/y*", "../x"),
            ("grep x ../x~/../demo-wt/y#", "../x"),
            ("git diff --output=../x~/../demo-wt/y*", "--output=../x"),
            ("head -f../x~/../demo-wt/y*", "-f../x"),
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn(f"`{left}`", out["reason"])
                self.assertIn("zsh", out["reason"])

    def test_a_grep_pattern_zsh_may_expand_to_outside_files_escalates(self):
        for command in (
            "grep /etc/^x notes.txt",
            "grep /etc/x# notes.txt",
            "grep -e /etc/^x notes.txt",
            "grep ../^x notes.txt",
            "git status && grep -n /etc/^x notes.txt",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("zsh", out["reason"])

    def test_a_zsh_extended_glob_beside_an_unchecked_grep_pattern_escalates(self):
        for command in ("grep /etc/passwd ^x", "grep -e /etc/passwd a#-*"):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("can become an option", out["reason"])

    def test_a_zsh_extended_glob_does_not_make_a_trusted_word(self):
        # (line, what the reason says)
        for command, why in (
            ("sed -n 1,/^x/p notes.txt", "`sed` script"),
            ("sed -n -e 1,/a#/p notes.txt", "`sed` script"),
            (".ravdo/ravdo chang^x accept", "changelog"),
            (".ravdo/ravdo changelog# accept", "changelog"),
            ("env A=#* .ravdo/ravdo check", "`env`"),  # zsh also matches a file `Apt`
            ('env A=""#* ls', "`env`"),
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn(why, out["reason"])

    def test_a_zsh_extended_glob_needing_parentheses_or_angles_escalates(self):
        for command in (
            "sed -n p (#i)-X",
            "sed -n p x(#c0,1)",
            "ls ..(#)",
            "sed -n p (^x)",
            "ls x<->",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "escalate")

    def test_a_configured_rule_does_not_trust_a_zsh_extended_glob(self):
        allow = ["python3 scripts/*", "rm"]
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": allow}}})
        self.assertEqual(verdict("python3 scripts/x.py src/^y", cfg)["verdict"], "allow")
        for command in (
            "python3 scripts/x.py ^y",
            "python3 scripts/x.py a#-y",
            "rm ^x",
            "rm ../x~/../demo-wt/y*",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command, cfg)["verdict"], "escalate")

    def test_a_zsh_extended_glob_never_softens_a_deny(self):
        for command in (
            "sed -n p ^x /etc/passwd",
            "git add ^x; git push",
            "env A=#* git push",
            "cat ../x~/../demo-wt/y* /etc/passwd",
            "grep /etc/^x notes.txt /etc/passwd",
            "grep ^x/y /etc/passwd",
            "sed -n p $=''* ../x",
            ".ravdo/ravdo chang^x accept > /tmp/x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_text_zsh_cannot_turn_into_an_option_or_outside_path_stays_allowed(self):
        for command in (
            "git diff HEAD~1",  # `~` alone is no glob
            "git diff HEAD^",  # a literal start: only names such as `HEAD2` can match
            "git diff HEAD^^",
            "git diff HEAD~1^",
            "git log HEAD~2..HEAD^",
            "git show HEAD^:notes.txt",
            "git log v1.0..HEAD~1",
            "git add x#",  # only names made of `x`
            "git add x##",
            "git add fix#12/notes.txt",
            "git status # check",  # a first `#` repeats nothing
            "sed -n p ./^x",
            "wc -l src/^x",
            "wc -l src/x~y*",
            "git add src/a#-x",
            "ls ^x",  # no option of `ls` or `cat` opens or writes a file
            "cat a#-*",
            "grep ^foo notes.txt",  # a file name holds no `/`
            "grep -n x# notes.txt",
            "cat src/../a~b",  # no glob: zsh keeps the whole word
            "git add '^x'",
            r"git add \^x",
            "sed -n p 'a#-x'",
            r"git add a\#-x",
            "ls '../x~/../demo-wt/y*'",
            "git log --include=*.py",
            "git log --grep=^fix",
            "git log --format=%h^",
            "git commit -m 'fix #12 ^ ~'",
            "grep '/etc/^x' notes.txt",
            "sed -n '1,/^$/p' notes.txt",
            "UV_CACHE_DIR=#x .ravdo/ravdo check",  # zsh does not glob a bare assignment
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_glob_redirect_target_zsh_writes_to_every_match_escalates(self):
        # (line, the target the reason names); zsh, unlike bash, writes to every file that matches
        for command, target in (
            ("cat notes.txt >*", "*"),
            ("cat notes.txt >^x", "^x"),  # zsh with `extendedglob`: every file but `x`
            ("cat notes.txt > *", "*"),
            ("cat notes.txt >a?", "a?"),
            ("cat notes.txt >a#", "a#"),
            ("cat notes.txt >>[ab]*", "[ab]*"),
            ("ls 2>a*", "a*"),
            ("ls >&a*", "a*"),
            ("ls &>>a*", "a*"),
            ("grep x notes.txt >sub/*.txt", "sub/*.txt"),
            (">* cat notes.txt", "*"),
            ("cat notes.txt >o >*", "*"),
            ("git status && git log >^x", "^x"),
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                if "&>" not in command:  # the other-shell reason for `&>>` comes first
                    self.assertIn(f"`{target}`", out["reason"])
                    self.assertIn("zsh", out["reason"])

    def test_a_configured_rule_does_not_allow_a_glob_redirect_target(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["echo"]}}})
        self.assertEqual(verdict("echo x >o", cfg)["verdict"], "allow")
        self.assertEqual(verdict("echo x >*", cfg)["verdict"], "escalate")

    def test_a_glob_redirect_target_never_softens_a_deny(self):
        for command in ("git push >*", "cat notes.txt >*; curl x", "cat /etc/passwd >^x"):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_a_redirect_target_zsh_does_not_write_as_a_glob_stays_allowed(self):
        for command in (
            "cat notes.txt >o",
            "cat notes.txt >'*'",
            r"cat notes.txt >\^x",
            'cat notes.txt >>"a?"',
            "cat notes.txt >x~y",  # `~` alone is no glob
            "ls 2>/dev/null",
            "cat <a*",  # only reads, as `cat a*` does
            "grep x <*.txt >o",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_quoted_dup_target_bash_expands_again_escalates(self):
        # bash 5.2 takes `>&word` as `&>word` and expands the already unquoted word once more, so
        # what the line quoted or escaped runs or expands then (RV-292)
        for command in (
            r"cat a >&\$\(echo\ ran\)",
            "cat a >&'$''(echo ran)'",
            "cat a >&'$HOME/x'",
            "cat a >&'a?'",
            r'cat a >&"\$HOME/x"',
            "cat a >&'<(echo ran)'",
            "cat a >&'>(echo ran)'",
            "cat a >&'{a,b}'",
            r"cat a >&.\\./x",
            "cat a >&a'b'",
            "cat a 1>&'$''(echo ran)'",
            ">&'a?' cat a",
            "ls >o >&'x'",
            "git status && cat a >&'x'",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("a second time", out["reason"])

    def test_a_configured_rule_does_not_allow_a_quoted_dup_target(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["echo"]}}})
        self.assertEqual(verdict("echo x >&o", cfg)["verdict"], "allow")
        self.assertEqual(verdict("echo x >&'o'", cfg)["verdict"], "escalate")

    def test_a_quoted_dup_target_never_softens_a_deny(self):
        for command in (
            "git push >&'x'",
            "cat a >&'x'; curl x",
            "cat /etc/passwd >&'x'",
            "cat a >&'/etc/x'",
            "cat a >& '~/x'",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_a_target_bash_expands_once_stays_allowed(self):
        for command in (
            "ls >&o",
            "ls >& o",
            "ls >&2",
            "ls 2>&1|head",
            "ls >&-",
            "ls 2>&-",
            "ls >'a?' 2>&1",
            "cat <&0",
            "grep '>&' notes.txt",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_parameter_form_only_zsh_expands_escalates(self):
        # (line, the form the reason names). bash keeps `$=`, `$^`, `$~` and `$+` as text;
        # zsh 5.9 expands or drops them, also inside double quotes (RV-276).
        for command, form in (
            ("cat $=HOME/x", "$="),
            ('cat "$~HOME/x"', "$~"),
            ("cat $^HOME/x", "$^"),
            ("ls $+HOME", "$+"),
            ("sed -n p $=''-e'1e id' notes.txt", "$="),  # zsh: `-e1e id` runs `id`
            ("sed -n p $=''-i notes.txt", "$="),
            ("cat $=''/etc/hostname", "$="),
            ("cat $=''../x", "$="),
            ("git commit $=''--amend", "$="),
            ("git add $^''-f notes.txt", "$^"),
            ('git log "$~"--textconv', "$~"),
            ("ls a$=", "$="),  # dropped at the end of a word too
            ('ls "a$^"', "$^"),
            ("ls $^^x", "$^"),
            ("ls sub/$~x", "$~"),
            ('ls "$+HOME"', "$+"),
            ("grep $=HOME notes.txt", "$="),  # a pattern
            ('grep -e "x$~" notes.txt', "$~"),
            ('sed -n "$=" notes.txt', "$="),  # a script: zsh passes an empty one
            ("sed -n 1,$= notes.txt", "$="),
            ("RAVDO_JOBS=$=x .ravdo/ravdo check", "$="),  # an assignment
            ('env A="$^x" ls', "$^"),
            ("ls >$=x", "$="),  # a redirect target
            ('cat notes.txt > "$~HOME"', "$~"),
            ("cat < $^x", "$^"),
            ("ls notes.txt && cat $=x", "$="),
            ("grep 'a$^' notes.txt $=x", "$="),  # after a literal one
            ('grep "/etc/*" notes.txt $=x', "$="),  # not denied: the quoted glob stays a pattern
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn(f"`{form}`", out["reason"])
                self.assertIn("zsh", out["reason"])
        # `--output` already escalated this one, with its own reason.
        self.assertEqual(verdict("git diff --output $=HOME/x")["verdict"], "escalate")

    def test_a_parameter_name_zsh_reads_outside_ascii_escalates(self):
        # (line, the form the reason names). In a UTF-8 locale zsh 5.9 takes each character,
        # which Python's `\w` misses, as an unset parameter's name and drops it (RV-276).
        for command, form in (
            ("cat $ী/etc/passwd", "$ী"),
            ('cat "$ी/etc/passwd"', "$ी"),
            ("git commit $Ⓖ''--amend", "$Ⓖ"),
            ("sed -n p $ͅ''-i notes.txt", "$ͅ"),
            ('grep "a$—" notes.txt', "$—"),  # looser than zsh, which keeps this one
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn(f"`{form}`", out["reason"])
                self.assertIn("zsh", out["reason"])

    def test_a_configured_rule_does_not_allow_a_parameter_only_zsh_expands(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["*"]}}})
        for command in ("$=x", "l$^''s", "python3 $~x", "python3 x.py $+x"):
            with self.subTest(command=command):
                out = verdict(command, cfg)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("zsh", out["reason"])

    def test_a_parameter_only_zsh_expands_never_softens_a_deny(self):
        for command in (
            "cat $=HOME /etc/passwd",
            "git push $=x",
            "ls $^x; curl x",
            "cat $~x ../x",
            "sed -n p $+x > /tmp/x",
            "cat $ী /etc/passwd",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_a_dollar_zsh_keeps_stays_allowed(self):
        for command in (
            "grep '$=HOME' notes.txt",
            "cat '$~HOME/x'",
            r"cat \$=HOME",
            r'cat "\$^x"',
            "git commit -m 'costs $+1'",
            "sed -n '$=' notes.txt",
            'sed -n "1,/^$/p" notes.txt',
            'grep -n "foo$" notes.txt',
            'grep "a$|b" notes.txt',
            "ls $ $/x $.x $:x $% $, $]",
            'ls "$"=x "$"~x "$"^x',  # the quote ends before the character
            "grep '$ী' notes.txt",
            'grep "é$" notes.txt',
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_path_attached_to_a_short_option_escalates(self):
        for command in (
            "grep -f/etc/passwd notes.txt",  # RV-258
            "git commit -F../x",
            "grep -rf/etc/x notes.txt",  # in a cluster
            "grep -rnf../x notes.txt",
            "grep -f~/x notes.txt",
            "grep -f./../x notes.txt",
            "grep -f.. notes.txt",
            "grep -f../x=y notes.txt",
            "grep -f/etc/a=b notes.txt",
            "grep -f'/etc/x' notes.txt",
            'grep "-f/etc/x" notes.txt',
            r"grep -f\/etc/x notes.txt",
            "grep -f/etc/x* notes.txt",
            "grep -e/etc/* notes.txt",  # an unquoted glob: not read as a pattern alone
            "grep -f p.txt -e/etc/x notes.txt",  # beside `-f` no word is read as a pattern
            "grep notes.txt -e/etc/x",
            "git commit -aF/etc/x",
            "git commit -t../x",
            "git diff -O/etc/x",
            "git log -O../x",
            "git show -O/etc/x",
            "git status -x/etc/x",
            "git add -x../x",
            "ls -I/etc",
            "cat -x/etc/x",
            "head -c/etc/x notes.txt",
            "tail -n1../x notes.txt",
            "wc -l/etc/x",
            "pwd -P../x",
            ".ravdo/ravdo records new -x../x",
            "./.ravdo/ravdo records new -x/etc/x",
            "env grep -f/etc/x notes.txt",
            "RAVDO_X=1 git commit -F../x",
            "git status && grep -f/etc/x notes.txt",
            "git diff | grep -f/etc/x",
            "grep -f/etc/x notes.txt 2>/dev/null",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("attach a path to a short option", out["reason"])
        reason = verdict("git commit -F../x")["reason"]
        self.assertIn("`-F../x`", reason)
        self.assertIn("../x is outside the worktree", reason)
        for command in ("grep -f/etc/x notes.txt", "git commit -F../x"):
            with self.subTest(command=command):
                self.assertEqual(verdict(command, worktree="")["verdict"], "escalate")
        # The `sed` option rule answers first, with its own reason.
        self.assertEqual(verdict("sed -n -s/etc/x p notes.txt")["verdict"], "escalate")

    def test_a_configured_rule_does_not_allow_a_path_attached_to_a_short_option(self):
        allow = ["python3 scripts/*", "sed"]
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": allow}}})
        self.assertEqual(verdict("python3 scripts/x.py -isrc", cfg)["verdict"], "allow")
        for command in ("python3 scripts/x.py -o../x", "python3 scripts/x.py -vo/etc/x"):
            with self.subTest(command=command):
                self.assertEqual(verdict(command, cfg)["verdict"], "escalate")

    def test_a_path_attached_after_punctuation_in_a_short_option_escalates(self):
        allow = ["python3 scripts/*", "git"]
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": allow}}})
        for command in (
            "python3 scripts/x.py -Wl,/etc/x",  # RV-278
            "python3 scripts/x.py -Wl,-rpath,/etc/x",
            "python3 scripts/x.py -Wl,-rpath,./lib,-T,/etc/x",  # after an inside path
            "python3 scripts/x.py -Wl,../x",
            "python3 scripts/x.py -Wl,~/x",
            "python3 scripts/x.py -Wl,..",
            "python3 scripts/x.py -Wl:/etc/x",
            "python3 scripts/x.py -Wl,a:/etc/x",
            "python3 scripts/x.py -I@/etc/x",
            "python3 scripts/x.py -I+../x",
            "python3 scripts/x.py -Wl_/etc/x",
            "python3 scripts/x.py '-Wl,-T /etc/x'",
            "python3 scripts/x.py -Wl,-o/etc/x",  # attached to an option after the punctuation
            "python3 scripts/x.py -Wl,-L../x",
            "python3 scripts/x.py '-Wl,-T -L/etc/x'",
            "git commit -um,/x",
            "git diff -B50%/70%",  # harmless: the price of judging after any punctuation
        ):
            with self.subTest(command=command):
                out = verdict(command, cfg)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("attach a path to a short option", out["reason"])
        for command in (
            "python3 scripts/x.py -Wl,./x",
            "python3 scripts/x.py -Wl,sub/x",
            "python3 scripts/x.py -Wl,sub//x",
            "python3 scripts/x.py -Wl,sub/../x",
            "python3 scripts/x.py -Wl,dir./x",
            "python3 scripts/x.py -Wl,/dev/null",
            "python3 scripts/x.py -Wl,/work/demo-wt/x",
            "python3 scripts/x.py -Wl,-O1",
            "python3 scripts/x.py -Wl,-rpath,./lib",
            "python3 scripts/x.py -Wl,back~/x",
            "python3 scripts/x.py -Wl,sub/my-lib/x",  # no punctuation before the `-`
            "git commit -madd,/x",  # CDR-0022
            "git commit -am,/x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command, cfg)["verdict"], "allow")

    def test_a_path_after_punctuation_in_a_long_option_or_bare_word_escalates(self):
        allow = ["python3 scripts/*"]
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": allow}}})
        for command in (
            "python3 scripts/x.py --p=a,/etc/x",  # RV-318
            "python3 scripts/x.py @/etc/x",  # RV-318
            "python3 scripts/x.py --p=a:../x",
            "python3 scripts/x.py --p=a,~/x",
            "python3 scripts/x.py --p=x,..",
            "python3 scripts/x.py --rpath,/etc/x",
            "python3 scripts/x.py '--p=a|/etc/x'",
            "python3 scripts/x.py '--p=a,./lib,/etc/x'",  # after an inside path
            "python3 scripts/x.py --p=@-L/etc/x",  # attached to an option after the punctuation
            "python3 scripts/x.py +-o../x",
            "python3 scripts/x.py @../x",
            "python3 scripts/x.py out=/etc/x",
            "python3 scripts/x.py file:///etc/x",
            "python3 scripts/x.py a_,/etc/x",
            "python3 scripts/x.py d/e/a@~1/../..",  # `~1/` can be a home, unlike a bare `~1`
            "python3 scripts/x.py d/e/a@~1../../../x",
        ):
            with self.subTest(command=command):
                out = verdict(command, cfg)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("can hold a path after punctuation", out["reason"])
        reason = verdict("python3 scripts/x.py @/etc/x", cfg)["reason"]
        self.assertIn("`@/etc/x`", reason)
        self.assertIn("/etc/x is outside the worktree", reason)
        for command in ("python3 scripts/x.py --p=a,/etc/x", "python3 scripts/x.py @/etc/x"):
            with self.subTest(command=command):
                self.assertEqual(verdict(command, cfg, "")["verdict"], "escalate")

    def test_punctuation_in_an_inside_path_or_a_literal_word_stays_allowed(self):
        allow = ["python3 scripts/*", "git", "ls", "cat", "grep", "sed"]
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": allow}}})
        for command in (
            "python3 scripts/x.py --p=a,./x",
            "python3 scripts/x.py --p=a,sub/x",
            "python3 scripts/x.py --p=a,/dev/null",
            "python3 scripts/x.py --p=a,/work/demo-wt/x",
            "python3 scripts/x.py @sub/x",
            "python3 scripts/x.py sub/my-lib/x",
            "python3 scripts/x.py 'a, /etc'",  # a space is not punctuation
            # A `/` after these ends a folder name; it does not start a path.
            "python3 scripts/x.py 'app/(group)/page.tsx'",
            "python3 scripts/x.py 'app/[slug]/page.tsx'",
            "python3 scripts/x.py 'app/{id}/x'",
            "python3 scripts/x.py src/__tests__/x.js",
            "python3 scripts/x.py 'docs/*/x'",
            "python3 scripts/x.py 'docs/*-notes/x'",
            "python3 scripts/x.py 'docs/v?/x'",
            "git diff main..HEAD",
            "git diff HEAD~1..HEAD",
            "git diff @~1",
            "git diff @~1..HEAD",
            "git diff HEAD^~2",
            "git diff 'HEAD@{1}'",
            "git log --format=%h/%s",
            "git log --date=format:%Y/%m/%d",
            "git add 'app/(group)/page.tsx'",
            # These commands take their words as literal names.
            "ls a,/etc/x",
            "cat notes@/etc/x",
            "sed -n '1,/end/p' notes.txt",
            "sed -n -e '1,/end/p' notes.txt",
            "sed -n --expression=1,/end/p notes.txt",
            # Read as a pattern or a message, not a path.
            "grep 'a,/etc/x' notes.txt",
            "grep --regexp=a,/x notes.txt",
            "git commit -m 'a,/x'",
            "git commit --message=a,/x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command, cfg)["verdict"], "allow")

    def test_a_path_after_punctuation_never_softens_a_deny(self):
        for command in (
            "git push @/etc/x",
            "cat /etc/passwd && git diff @/etc/x",
            "git diff @/etc/x; git push",
            "git diff --x=a,/etc/x > /tmp/x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_what_zsh_passes_before_a_tilde_is_read_after_punctuation(self):
        # The whole word `a,..~/../x` reads as inside; zsh can pass `a,..`.
        allow = ["python3 scripts/*"]
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": allow}}})
        out = verdict("python3 scripts/x.py a,..~/../x*", cfg)
        self.assertEqual(out["verdict"], "escalate")
        self.assertIn("zsh may pass what is before `~`", out["reason"])

    def test_a_slash_after_option_letters_is_read_as_a_possible_path(self):
        # Looser than the commands: which letters take a value is not judged.
        for command in (
            "grep -fsub/patterns notes.txt",
            "git log -S/api",
            "git log -L/x/,+2:a.py",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "escalate")

    def test_a_message_attached_to_a_commit_m_is_not_read_as_a_path(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["git"]}}})
        for command in (
            "git commit -madd/remove",  # RV-279
            "git commit -am/etc/x",
            "git commit -qsaiozm/x",
            "git commit -qm../x",
            "git commit -m~/x",
            "git commit -m'add/remove the /etc/x case'",
            'git commit "-madd/remove"',
            "env git commit -madd/remove",
            "RAVDO_JOBS=1 git commit -madd/remove",
            "git status && git commit -madd/remove",
        ):
            for worktree in (WT, ""):
                for rules in (None, cfg):
                    with self.subTest(command=command, worktree=worktree, rules=rules):
                        out = verdict(command, rules, worktree=worktree)
                        self.assertEqual(out["verdict"], "allow")

    def test_only_a_commit_message_is_exempt_from_the_attached_path_rule(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["git"]}}})
        for command in (
            "git commit -F/etc/x",
            "git commit -aF/etc/x",
            "git commit -Fm/../../x/..",
            "git commit -um/x",  # `m` belongs to the value of the letter before it
            "git commit -Cm/x",
            "git commit -cm/x",
            "git commit -tm/x",
            "git commit -Sm/x",
            "git commit -Xm/x",  # an unknown letter may take the `m`
            "git commit -1m/x",
            "git commit -nmadd/remove",  # CDR-0021
            "git commit -vm/x",
            "git commit -madd/remove -F/etc/x",
            "git commit -m -F/etc/x",
            "git status -m/x",
            "git add -m/x",
            "git log -m/x",
            "git stash -m/x",
            "git -m/x commit",
            "ls -m/x",
        ):
            with self.subTest(command=command):
                self.assertNotEqual(verdict(command, cfg)["verdict"], "allow")
        for command in ("git commit -F/etc/x", "git commit -um/x", "git commit -tm/x"):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("attach a path to a short option", out["reason"])
        for command in (
            "git commit -madd/remove ../y",
            "git commit -madd/../../x",  # the whole word climbs out
            "git commit -madd/remove; git push",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")
        # A glob or an expansion can still turn the word into something else.
        for command in ("git commit -madd/*", "git commit -m{a,-F/etc/x}", "git commit -m$X/y"):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "escalate")

    def test_a_separate_commit_message_that_starts_with_a_slash_is_text(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["git"]}}})
        for command in (
            'git commit -m "/api returns 404"',  # RV-305
            "git commit -m /api",
            "git commit -am /x",
            "git commit -qm '/etc/x y'",
            "git commit -m ~/x",
            "git commit -m '../x'",
            "git commit -m a -m /b",  # a second paragraph
            "git commit -m /a -am /b",
            "git commit -a -m /api",
            "git commit -m /api -a",
            "git commit -m /api src/x.py",
            "env git commit -m /api",
            "RAVDO_JOBS=1 git commit -m /api",
            "git status && git commit -m /api",
            'git commit --message "/api returns 404"',  # RV-315
            "git commit --message /api",
            "git commit --message=/api",
            "git commit --message='/api returns 404'",
            "git commit -a --message ~/x",
            "git commit --message=../x",
            "git commit --message a -m /b",
            "git commit --message=a -m /b",
            "git commit -m /a --message=/b --message /c",
            "git commit --allow-empty-message -m /x",  # RV-316
            "git commit --no-status -m /x",
            "git commit --status -m /x",
            "git commit --verify -m /x",
            "git commit --post-rewrite -m /x",
            "git commit --no-post-rewrite -m /x",
            "git commit --reset-author -m /x",
            "git commit --include -m /x src/x.py",
            "git commit --only -m /x src/x.py",
            "git commit --no-signoff -m /x",
            "git commit --no-verbose -m /x",
            "git commit --no-gpg-sign -m /x",
        ):
            for worktree in (WT, ""):
                for rules in (None, cfg):
                    with self.subTest(command=command, worktree=worktree, rules=rules):
                        out = verdict(command, rules, worktree=worktree)
                        self.assertEqual(out["verdict"], "allow")

    def test_only_the_word_after_a_commit_m_is_exempt_from_the_outside_path_rule(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["git"]}}})
        for command in (
            "git commit -F /etc/x",
            "git commit -aF /etc/x",
            "git commit -C /x",
            "git commit -c /x",
            "git commit -t /x",
            "git commit -u /x",
            "git commit -Fm /x",  # the `m` is part of the value of `F`
            "git commit -um /x",
            "git commit -nm /x",  # `-n` skips the hooks
            "git commit -Xm /x",  # an unknown letter may take a value
            "git commit -F -m /etc/x",  # `-m` is the file name
            "git commit --author -m /etc/x",  # an option that may take a value
            "git commit --file -m /etc/x",
            "git commit -m x -- /etc/x",
            "git commit -m /api /etc/x",
            "git commit -m /api ../y",
            "git commit -m /api -F /etc/x",
            "git commit -m /etc/*",
            "git commit -m /etc/[a]",
            "git commit -m $X/y",
            "git commit -m -F/etc/x",
            "git commit -m --x=/etc/y",
            "git commit --file /etc/x",
            "git commit --file=/etc/x",
            "git commit --message /api /etc/x",
            "git commit --message=/api /etc/x",
            "git commit --message=/api -F /etc/x",
            "git commit --message -m /etc/x",  # a message that starts with `-` is not exempt
            "git commit --message -- /etc/x",
            "git commit --message /etc/*",
            "git commit --message=/etc/*",
            "git commit --message={a,--file=/etc/x}",
            "git commit --author --message /etc/x",  # `--message` is the author here
            "git commit --author --message=/etc/x",
            "git commit -F --message=/etc/x",
            "git commit --mes /x",  # only the full name is read
            "git commit --mes=/x",
            "git commit --messages=/x",
            "git commit --amend -m /x",  # an option that matters stops the scan
            "git commit --no-verify -m /x",
            "git commit --trailer -m /x",
            "git status --message=/x",
            "git status --message /x",
            "git status -m /x",
            "git add -m /x",
            "git log -m /x",
            "git stash -m /x",
            "git -m /x commit",
            "ls -m /x",
        ):
            with self.subTest(command=command):
                self.assertNotEqual(verdict(command, cfg)["verdict"], "allow")
        for command in (
            "git commit -F /etc/x",
            "git commit -m x -- /etc/x",
            "git commit -m /api /etc/x",
            "git commit -m /api; git push",
            "git commit -m /api && cat /etc/passwd",
            "git commit --file /etc/x",
            "git commit --file=/etc/x",
            "git commit --author -m /etc/x",  # RV-316
            "git commit --message=/api /etc/x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_a_path_attached_to_a_short_option_never_softens_a_deny(self):
        for command in (
            "grep -f/etc/x /etc/passwd",
            "git commit -F../x ../y",
            "git commit -F../x; git push",
            "cat /etc/passwd && git commit -F../x",
            "git push -F../x",
            "grep -f=/etc/x notes.txt",
            "grep -fsub/../../x notes.txt",
            "grep -f/etc/x notes.txt > /tmp/x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_an_attached_value_that_stays_inside_or_names_no_file_stays_allowed(self):
        for command in (
            "grep -fpatterns.txt notes.txt",
            "grep -f./patterns.txt notes.txt",
            "grep -rf/work/demo-wt/patterns.txt notes.txt",
            "grep -f/dev/null notes.txt",
            "grep -e/etc/x notes.txt",  # an attached `grep` pattern or `sed` script is no path
            "grep -rne/etc/x notes.txt",
            "grep -e'/etc/[x]' notes.txt",
            "grep -e../x notes.txt",
            "sed -n -e/x/p notes.txt",
            "sed -n -ne/x/p -e'/y/,/z/p' notes.txt",
            "grep -A3 -m1 x notes.txt",
            "head -n5 notes.txt",
            "git commit -mfix",
            'git commit -m"see /x and a..b"',
            "git diff -U5 main..HEAD",
            "git diff -M50% -B50%",
            "git log -L1,5:framework/lib/x.py",
            "git log -n5 --format=%h/%s",
            "git log -S 'docs/process'",
            "grep -f sub/patterns notes.txt",  # a relative value as a separate word
            "git commit -m 'add/remove'",
            "ls -la framework/lib",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_sed_script_that_can_run_a_command_or_touch_a_file_escalates(self):
        for command in (
            "sed -n '1e git push' notes.txt",  # RV-244
            "sed -n 'w /tmp/x' notes.txt",
            "sed -n 'r ../secret' notes.txt",
            "sed -n e notes.txt",
            "sed -n 'R extra.txt' notes.txt",
            "sed -n 'W out.txt' notes.txt",
            "sed -n '1,/x/ ! w out.txt' notes.txt",
            "sed -n ' /x/Iw out.txt' notes.txt",
            "sed -n 'p;w out.txt' notes.txt",
            "sed -n 's/a/b/w out.txt' notes.txt",
            "sed -n 's/a/id/e' notes.txt",
            "sed -n 's/a/b/p' notes.txt",  # `s` is not read, so even a harmless one
            "sed -n '1{p}' notes.txt",
            "sed -n 'a text' notes.txt",
            r"sed -n '\%x%p' notes.txt",  # nor is a custom delimiter
            "sed -n ' /[/]w out.txt/p' notes.txt",  # harmless: sed keeps `[/]` in the regex
            "sed -n '1,/x/' notes.txt",
            "sed -n 1,2,p notes.txt",
            "sed -n -e p -e '1e id' notes.txt",
            "sed -n -ep -e'1e id' notes.txt",
            "sed -n -Ee 'w out.txt' notes.txt",
            "sed -n --expression='w out.txt' notes.txt",
            "sed -n --expression 'w out.txt' notes.txt",
            "sed -n -- 'w out.txt' notes.txt",
            "sed -n 1* notes.txt",  # a file name can become the script
            "sed -n -e 1p* notes.txt",
            "env sed -n '1e id' notes.txt",
            "RAVDO_X=1 sed -n '1e id' notes.txt",
            "cat notes.txt | sed -n '1e id'",
            "git status && sed -n 'w out.txt' notes.txt",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("`sed` script", out["reason"])

    def test_a_sed_option_the_policy_does_not_trust_escalates(self):
        for command in (
            "sed -n -f script.sed notes.txt",
            "sed -n --file=script.sed notes.txt",
            "sed -n -i p notes.txt",
            "sed -n -i.bak p notes.txt",
            "sed -n --in-place p notes.txt",
            "sed -n -ni p notes.txt",
            "sed -n -l 5 p notes.txt",  # other seds give `-l` no value
            "sed -n --expr='w out.txt' p",  # an abbreviated long option
            # A later option changes which word is the script, unless POSIXLY_CORRECT or a
            # comment stops sed from seeing it.
            "sed -n '1e id' -e p notes.txt",
            "sed -n '1e id' # -e p",
            "sed -n p notes.txt -i",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("`sed` option", out["reason"])
        for command in ("sed -n", "sed -n -s"):
            with self.subTest(command=command):
                self.assertIn("no script", verdict(command)["reason"])

    def test_a_sed_script_that_only_prints_stays_allowed(self):
        for command in (
            "sed -n 5p notes.txt",
            "sed -n '10,20p' notes.txt",
            "sed -n '$p' notes.txt",
            "sed -n '$=' notes.txt",
            "sed -n '1~2p' notes.txt",
            "sed -n '0,/x/p' notes.txt",
            "sed -n '5,+3p' notes.txt",
            "sed -n '5,~4p' notes.txt",
            "sed -n ' 1 , 5 ! p ; 9q ' notes.txt",
            "sed -n '1,5p;10,12P;l;d;n;N;Q' notes.txt",
            "sed -n 'p;=;' notes.txt",
            "sed -n '1,/^def /p' notes.txt",
            "sed -n '1,/w x/p' notes.txt",  # command letters inside a regex
            r"sed -n '1,/a\/e/p' notes.txt",
            "sed -n '1,/[0-9];w/ Ip' notes.txt",
            "sed -n '1,/[/p;/]w x/p' notes.txt",  # sed reads one longer regex, then `p`
            "sed -n -E '1,/a|b/p' notes.txt",
            "sed -n -nsuzr --posix --quiet 1p notes.txt",
            "sed -n -e 1p -e '$p' notes.txt",
            "sed -n -ne1p --expression=2p notes.txt",
            "sed -n -- 1p notes.txt",
            "sed -n 1p -- -e",  # after `--` every word is a file
            "sed -n 1p notes.txt other.txt 2>/dev/null",
            "sed -n 1p < notes.txt",
            "cat notes.txt | sed -n 1,5p",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_sed_script_never_softens_a_deny(self):
        for command in (
            "sed -n 'w out.txt' /etc/passwd",
            "sed -n '1e id' notes.txt > /tmp/x",
            "sed -n '1e id' notes.txt; git push",
            "cat /etc/passwd && sed -n -i p notes.txt",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"deny": ["sed"]}}})
        self.assertEqual(verdict("sed -n '1e id' notes.txt", cfg)["verdict"], "deny")

    def test_a_broader_configured_sed_rule_still_judges_the_script(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["sed"]}}})
        self.assertEqual(verdict("sed -n 1p notes.txt", cfg)["verdict"], "allow")
        for command in ("sed '1e id' notes.txt", "sed -i 1d notes.txt"):
            with self.subTest(command=command):
                self.assertEqual(verdict(command, cfg)["verdict"], "escalate")

    def test_a_worker_accepting_a_released_changelog_section_escalates(self):
        for command in (
            ".ravdo/ravdo changelog accept 1.2.0",
            "./.ravdo/ravdo changelog accept v1.2.0",
            ".ravdo/ravdo changelog accept 1.2.0 --file docs/NOTES.md",
            "./.ravdo/ravdo changelog accept 1.2.0 --file docs/NOTES.md",
            f"{WT}/.ravdo/ravdo changelog accept 1.2.0",
            "RAVDO_JOBS=4 .ravdo/ravdo changelog accept 1.2.0",
            "env RAVDO_JOBS=1 .ravdo/ravdo changelog accept 1.2.0",
            "git status && .ravdo/ravdo changelog accept 1.2.0",
            ".ravdo/ravdo 'changelog' \"accept\" 1.2.0",
            ".ravdo/ravdo change\\log acc''ept 1.2.0",
            ".ravdo/ravdo >out.txt changelog 2>&1 accept 1.2.0",
            ".ravdo/ravdo chan*log accept 1.2.0",
            ".ravdo/ravdo changelo? accept 1.2.0",
            ".ravdo/ravdo changelog accep? 1.2.0",
            ".ravdo/ravdo changelog --help",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate", out)
                self.assertIn("released changelog section", out["reason"])

    def test_a_configured_rule_does_not_allow_accepting_a_changelog_section(self):
        for allow, command in (
            ([".ravdo/ravdo"], ".ravdo/ravdo changelog accept 1.2.0"),
            ([".ravdo/ravdo changelog accept"], ".ravdo/ravdo changelog accept 1.2.0"),
            (["framework/ravdo"], "framework/ravdo changelog accept 1.2.0"),
            (["ravdo"], "ravdo changelog accept 1.2.0 --file docs/NOTES.md"),
        ):
            cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": allow}}})
            with self.subTest(command=command):
                out = verdict(command, cfg)
                self.assertEqual(out["verdict"], "escalate", out)
                self.assertIn("released changelog section", out["reason"])

    def test_accepting_a_changelog_section_never_softens_a_deny(self):
        for command in (
            ".ravdo/ravdo changelog accept 1.2.0 && git push",
            ".ravdo/ravdo changelog accept 1.2.0 --file /etc/x",
            ".ravdo/ravdo changelog accept 1.2.0 > /tmp/x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")
        deny = {"worker": {"approvals": {"deny": [".ravdo/ravdo changelog"]}}}
        cfg = config.Config(Path("/x"), deny)
        self.assertEqual(verdict(".ravdo/ravdo changelog accept 1.2.0", cfg)["verdict"], "deny")

    def test_other_ravdo_commands_stay_allowed(self):
        for command in (
            ".ravdo/ravdo check --jobs 4",
            ".ravdo/ravdo records new cir 'changelog accept'",
            ".ravdo/ravdo backlog task RV-1 --plain",
            ".ravdo/ravdo format framework/*.py",
            "grep -n 'changelog accept' README.md",
            "git log --grep changelog",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_an_expansion_that_can_hide_a_path_escalates(self):
        for command in (
            "cat {a,/etc/passwd}",
            "cat $HOME/x",
            'cat "$HOME/x"',
            "cat $HOME/../x",
            "cat $1",
            "cat a > $OUT",
            r"cat $'\057etc/passwd'",
            'cat $"/etc/passwd"',
            "cat $[1]",
            "cat {a,'/etc/passwd'}",
            "cat {a},/etc/passwd}",  # bash reads this as a list too
            "cat {,/etc/passwd}",
            "cat {a ,/etc/passwd}",  # only space and tab end a shell word
            "cat {a\f,/etc/passwd}",
            "cat {a,~/x}",
            "cat {.,.}./x",
            "ls {a..c}",
            "cat a=~/x",
            "cat a=b:~/x",
            "RAVDO_X=a:~/x .ravdo/ravdo check",
            "RAVDO_JOBS=$N .ravdo/ravdo check",
            "grep $PAT notes.txt",
            "grep {x,/etc/passwd} notes.txt",
            "git diff $REV",
            "git status && cat $HOME/x",
            "cat 'a' \"it's $HOME\"",
        ):
            out = verdict(command)
            self.assertEqual(out["verdict"], "escalate", command)
            self.assertIn("expansion", out["reason"], command)

    def test_an_expansion_never_softens_a_deny(self):
        for command in (
            "git push $REMOTE",
            "curl {a,b}",
            "cat /etc/{passwd,group}",
            "cat ../{a,b}",
            "cat ~/x $Y",
            "git status $X && git push",
        ):
            self.assertEqual(verdict(command)["verdict"], "deny", command)

    def test_text_the_shell_does_not_expand_stays_allowed(self):
        for command in (
            "sed -n '1,$p' notes.txt",
            "grep -n 'foo$' notes.txt",
            'grep -n "foo$" notes.txt',
            "grep -n foo$ notes.txt",
            "grep -E 'a{1,3}|$x' notes.txt",
            "git commit -m 'fix: keep {a,b} and $HOME'",
            r'git commit -m "price \$HOME"',
            r"cat \$HOME",
            r"cat \{a,b}",
            "cat '{a,b}' {'a,b'} {a} {}",
            "cat 'a=~/x'",
            "git show HEAD@{1}",
            "git log @{u}..HEAD",
            "git diff HEAD~2",
        ):
            self.assertEqual(verdict(command)["verdict"], "allow", command)

    def test_a_glob_that_can_match_dot_dot_escalates(self):
        for command in (
            "cat .?/x",
            "cat .[.]/x",
            "cat .*/x",
            "cat ..*/x",
            "cat .[!a]/x",
            "cat .[^a]/x",
            "cat .[[:punct:]]/x",
            "cat .[^.]/x",
            "ls .?*",
            "ls .*?",
            "ls .[!a]*",
            "ls ..*",
            "ls .[!].]*",
            "cat ..?*/.?/x",
            "cat ..?*/..*/x",
            'ls ".".?*',
            r"ls .\.?*",
            "ls ..''?*",
            "ls ..?''*/.?",
            "cat .??*/.?/x",
            "cat .[!.]*/.*",
            'ls .["!".]*',
            r"ls .[\!.]*",
            'ls .[!"]".]*',
            r"cat \.?/x",
            'cat ".".?',
            "cat .''?/x",
            'cat .["."]/x',
            "cat sub/.?/x",
            "cat */.?/.?/x",
            "ls .?",
            "grep x .?/y",
            "grep .* notes.txt",
            "grep -f.txt x a/.?",
            "cat a > .?/x",
            "cat <.?/x",
            "cat a >&-.?/x",
            "git status && cat .?/x",
            "grep ';' notes.txt .?/x",
            "ls --directory=a/.?",
        ):
            out = verdict(command)
            self.assertEqual(out["verdict"], "escalate", command)
            self.assertIn("can match `..`", out["reason"], command)
        self.assertEqual(verdict("cat .?/x", worktree="")["verdict"], "escalate")

    def test_a_glob_that_can_match_dot_dot_never_softens_a_deny(self):
        for command in (
            "rm -rf .?/x",
            "git push .?",
            "cat .?/x /etc/passwd",
            "ls .??* /etc",
            "rm -rf .[!.]*",
            "rm -rf ..?*",
            "ls ..?* /etc",
            "cat .?/../../x",
            "cat .?/x && git push",
        ):
            self.assertEqual(verdict(command)["verdict"], "deny", command)

    def test_a_glob_that_cannot_match_dot_dot_stays_allowed(self):
        for command in (
            "ls .git*",
            "cat .h?",
            "cat */x",
            "ls .[!.]*",
            "ls .??*",
            "ls -d sub/.??* .[!.]*",
            "cat .[!.]*/x",
            "cat .??/x",
            "ls ..?*",
            "ls .[!.]* ..?*",
            "ls -d sub/..?*",
            "cat ..??",
            "cat ..?/x",
            "cat ..?*/x",
            "ls src/*.py",
            "cat ?.txt",
            "cat [.]?/x",
            "cat '.?'/x",
            'cat ".[.]"/x',
            r"cat .\?/x",
            r"cat .\[.]/x",
            'cat ".?"/*',
            "grep '.*' notes.txt",
            'grep -E "a|.?" notes.txt',
            "grep '.*' notes.txt | grep ';'",
            "grep '.*' notes.txt > out.txt",
            "sed -n '1,/.*/p' notes.txt",
        ):
            self.assertEqual(verdict(command)["verdict"], "allow", command)

    def test_a_git_option_that_writes_rewrites_or_runs_a_program_escalates(self):
        for command, option in (
            ("git add -f x", "-f"),  # RV-260: adds ignored files
            ("git commit --amend -m x", "--amend"),
            ("git commit -n -m x", "-n"),  # skips the pre-commit and commit-msg hooks
            ("git commit --no-verify -m x", "--no-verify"),
            ("git commit -m x --no-verify", "--no-verify"),
            ("git commit --no-verif -m x", "--no-verif"),
            ("git commit --no-veri -m x", "--no-veri"),
            ("git commit --no-v -m x", "--no-v"),  # looser than git, which rejects it
            ("git commit -an -m x", "-an"),
            ("git commit -qnm x", "-qnm"),
            ("git commit -asniozq -m x", "-asniozq"),
            ("git commit -m x '-n'", "-n"),
            ("git diff --output=x", "--output=x"),
            ("git add --force x", "--force"),
            ("git add --forc x", "--forc"),  # git takes an unambiguous abbreviation
            ("git add --f x", "--f"),
            ("git add -fv x", "-fv"),
            ("git add -vf x", "-vf"),
            ("git add -Af", "-Af"),
            ("git add -e", "-e"),
            ("git add --edit", "--edit"),
            ("git add -p", "-p"),
            ("git add --patch", "--patch"),
            ("git add -i", "-i"),
            ("git add --interactive", "--interactive"),
            ("git add x -f", "-f"),
            ("git add -- -f", "-f"),  # looser than git: `--` is not modeled
            ("git add '--force' x", "--force"),
            (r"git add \-f x", "-f"),
            ("git add -v''f x", "-vf"),
            ("git add -x x", "-x"),  # a letter the policy does not know
            ("git commit --amen -m x", "--amen"),
            ("git commit --am --no-edit", "--am"),
            ("git commit '--amend'", "--amend"),
            ("git commit -m x --amend", "--amend"),
            ("git commit -m -- --amend", "--amend"),  # `--` is the message here
            ("git commit -e -m x", "-e"),
            ("git commit -ae", "-ae"),
            ("git commit --edit -m x", "--edit"),
            ("git commit --ed -m x", "--ed"),
            ("git commit -c HEAD", "-c"),
            ("git commit --reedit-message=HEAD", "--reedit-message=HEAD"),
            ("git commit --ree HEAD", "--ree"),
            ("git commit -t notes.txt", "-t"),
            ("git commit --templ=notes.txt", "--templ=notes.txt"),
            ("git commit -p -m x", "-p"),
            ("git commit --patch", "--patch"),
            ("git commit --inter", "--inter"),
            ("git commit -S -m x", "-S"),
            ("git commit -aS -m x", "-aS"),
            ("git commit -qSkey -m x", "-qSkey"),
            ("git commit --gpg-sign=key -m x", "--gpg-sign=key"),
            ("git commit --gpg -m x", "--gpg"),
            ("git commit --trailer 'a: b' -m x", "--trailer"),
            ("git commit --tr=a=b -m x", "--tr=a=b"),
            ("git commit --fixup=amend:HEAD", "--fixup=amend:HEAD"),
            ("git commit --fixup reword:HEAD", "--fixup"),
            ("git commit --fix=reword:HEAD", "--fix=reword:HEAD"),
            ("git commit -h", ""),
            ("git status -v", "-v"),  # shows the staged diff, through a configured textconv
            ("git status -vv", "-vv"),
            ("git status -sv", "-sv"),
            ("git status --verbose", "--verbose"),
            ("git status --ve", "--ve"),
            ("git status -x", "-x"),  # a letter the policy does not know
            ("git commit --dry-run -v", "-v"),
            ("git commit --long --verbose -m x", "--verbose"),
            ("git commit --dry-run --verb", "--verb"),
            ("git commit -v -m x", "-v"),  # looser than git, which runs nothing here
            ("git commit -qv", "-qv"),
            ("git diff --output x", "--output"),
            ("git diff --outpu=x", "--outpu=x"),
            ("git diff HEAD --ou x", "--ou"),
            ("git log --output=x", "--output=x"),
            ("git show --output x HEAD", "--output"),
            ("git diff --ext-diff", "--ext-diff"),
            ("git log -p --ext-d", "--ext-d"),
            ("git show --textconv HEAD:x", "--textconv"),
            ("git diff --textc", "--textc"),
            ("git log --show-signature", "--show-signature"),
            ("git show --show-sig", "--show-sig"),
            ("git log --format=%G?", "--format=%G?"),
            ("git show --pretty=format:%h%GS", "--pretty=format:%h%GS"),
            ("git log --format='%h %-GK'", "--format=%h %-GK"),
            ("git log --remerge-diff", "--remerge-diff"),
            ("git show --remerge", "--remerge"),
            ("git log --diff-merges=remerge", "--diff-merges=remerge"),
            ("git log --diff-merges r -1", "--diff-merges"),
            ("git log --alternate-refs", "--alternate-refs"),
            ("git diff --alternate-refs", "--alternate-refs"),  # runs it too (git 2.47)
            ("git diff --submodule=diff", "--submodule=diff"),
            ("git log -p --submodule=diff", "--submodule=diff"),
            ("env git add -f x", "-f"),
            ("RAVDO_X=1 git commit --amend", "--amend"),
            ("git add -f x 2>/dev/null", "-f"),
            ("git status && git commit --amend --no-edit", "--amend"),
            ("git diff --output=x | head", "--output=x"),
        ):
            with self.subTest(command=command):
                out = verdict(command)
                if not option:
                    self.assertEqual(out["verdict"], "allow")
                    continue
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn(f"`{option}`", out["reason"])
                self.assertIn("`git ", out["reason"])
        reason = verdict("git commit --amen -m x")["reason"]
        self.assertIn("`--amen` can make `git commit` rewrite the last commit", reason)
        reason = verdict("git commit -n -m x")["reason"]
        self.assertIn("`-n` can make `git commit` skip its pre-commit and commit-msg hooks", reason)

    def test_other_git_options_stay_allowed(self):
        for command in (
            "git add x",
            "git add -A",
            "git add -u -v",
            "git add -nN x",
            "git add --all --verbose",
            "git add --intent-to-add x",
            "git add --no-force x",
            "git add --chmod=+x x",
            "git commit -am x",
            "git commit -qm x",
            "git commit -mfeature",  # the rest of the word is the message
            "git commit -mfix",
            "git commit -m '- add the thing'",
            "git commit -Fnotes.txt",
            "git commit -F notes.txt",
            "git commit -C HEAD",
            "git commit -CHEAD",
            "git commit -uno -m x",
            "git commit -asiozq -m x",
            "git commit --verify -m x",
            "git commit -mv",
            "git commit --all --message=x",
            "git commit --no-edit",
            "git commit --no-verbose -m x",
            "git commit --no-no-verify -m x",
            "git commit --no-post-rewrite -m x",
            "git commit -un -m x",  # `n` is the value of `-u`
            "git commit -Cn",
            "git commit -m 'run -n first'",
            "git add -n x",  # a dry run here
            "git log -n 3",
            "git commit --no-gpg-sign -m x",
            "git commit --allow-empty -m x",
            "git commit --fixup=HEAD",
            "git commit --fixup HEAD~1",
            "git commit --squash=HEAD -m x",
            "git commit --reuse-message=HEAD",
            "git commit --include x -m x",
            "git commit -m 'do not --amend'",
            "git status -sb --ignored",
            "git status -uno -z",
            "git status -M -b",
            "git status -M90% --porcelain",
            "git log -p -3",  # asks for the diff itself, as `git diff` does
            "git diff --stat --name-only",
            "git diff -p -U5 -w",
            "git diff --text",  # an option itself, although it also starts `--textconv`
            "git diff --exit-code --no-ext-diff --no-textconv",
            "git diff --output-indicator-new=x",
            "git diff --submodule=log",
            "git diff --submodule",
            "git diff -Skey",  # `-S` searches here
            "git log --oneline --graph --all",
            "git log -p -S key -G x -c",
            "git log --diff-merges=first-parent",
            "git log --diff-filter=A --remotes --reverse",
            "git log --format=%h%x09%s",
            "git log --grep=--amend",
            "git show --stat --show-notes HEAD",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_git_option_never_softens_a_deny(self):
        for command in (
            "git commit --amend; git push",
            "git add -f x && git push",
            "git diff --output=../x",
            "git diff --output=/etc/x",
            "git commit --amend -F ../x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"deny": ["git commit"]}}})
        self.assertEqual(verdict("git commit --amend", cfg)["verdict"], "deny")

    def test_a_configured_rule_does_not_trust_a_git_option_that_writes(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["git", "ls"]}}})
        self.assertEqual(verdict("git commit -m x", cfg)["verdict"], "allow")
        self.assertEqual(verdict("git commit --amend", cfg)["verdict"], "escalate")
        self.assertEqual(verdict("git rebase main", cfg)["verdict"], "allow")  # not judged
        self.assertEqual(verdict("ls -f", cfg)["verdict"], "allow")

    def test_a_git_commit_that_opens_the_editor_escalates(self):
        # RV-285. In a scratch repository each of these with a stub editor started it, or is
        # looser than git, which rejects the line or reads a form the policy does not take.
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["git"]}}})
        for command in (
            "git commit",
            "git commit -a",
            "git commit -q -s",
            "git commit -i x",
            "git commit x",
            "git commit --allow-empty",
            "git commit --allow-empty-message",
            "git commit --author='b <b>'",
            "git commit -uno",
            "git commit --squash=HEAD",
            "git commit --squash HEAD",
            "git commit -m x --no-message",
            "git commit -m x --no-mes",
            "git commit -F notes.txt --no-file",
            "git commit -C HEAD --no-reuse-message",
            "git commit --fixup=HEAD --no-fixup",
            "git commit --short --no-short",
            "git commit --dry-run --no-dry-run",
            "git commit --porcelain --no-porcelain",
            "git commit --long --no-long",
            "git commit -z --no-null",
            "git commit --null --no-null",
            "git commit -- -m x",  # a path after `--`
            "git commit --end-of-options -m x",
            "git commit --author -m",  # the value of `--author`
            "git commit --date -mx",
            "git commit --cleanup -F",
            "git commit --pathspec-from-file -C",
            "git commit --squash -mx",
            "git commit --author --no-edit",
            "git commit -m -- --no-message",  # `--` is the message, so the last word cancels
            "git commit --message -- --no-message",
            "git commit --mes=x",  # git takes it; the policy wants the full name
            "git commit -ah",
            "env git commit",
            "RAVDO_JOBS=1 git commit -a",
            "git commit 2>/dev/null",
            "git commit -a | git status",
            "git add x && git commit",
        ):
            for rules in (None, cfg):
                with self.subTest(command=command, rules=rules):
                    out = verdict(command, rules)
                    self.assertEqual(out["verdict"], "escalate")
                    self.assertIn("opens the editor", out["reason"])

    def test_a_git_commit_that_starts_no_editor_stays_allowed(self):
        for command in (
            "git commit -m x",
            "git commit -mx",
            "git commit -am x",
            "git commit -qm x",
            "git commit --message=x",
            "git commit --message x",
            "git commit -F notes.txt",
            "git commit -Fnotes.txt",
            "git commit --file=notes.txt",
            "git commit --file notes.txt",
            "git commit -C HEAD",
            "git commit -CHEAD",
            "git commit --reuse-message=HEAD",
            "git commit --reuse-message HEAD",
            "git commit --fixup=HEAD",
            "git commit --fixup HEAD~1",
            "git commit --squash=HEAD -m x",
            "git commit --no-edit",
            "git commit -a --no-edit",
            "git commit --dry-run",
            "git commit --short",
            "git commit --porcelain",
            "git commit --long",
            "git commit -z",
            "git commit -az",
            "git commit --null",
            "git commit -h",
            "git commit --help",
            "git commit -u -mx",
            "git commit --author 'b <b>' -m x",
            "git commit --date=2026-01-01 -m x",
            "git commit -m x -- notes.txt",
            "git commit -m -- -a",
            "git commit --no-status --no-signoff --no-post-rewrite -m x",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_the_editor_rule_changes_no_other_verdict_or_reason(self):
        for command, want, part in (
            ("git commit --amend", "escalate", "`--amend`"),
            ("git commit -e", "escalate", "`-e`"),
            ("VISUAL=./x git commit", "escalate", "variable VISUAL "),
            ("git commit >*", "escalate", "redirect target"),
            ("git commit; git push", "deny", "deny rule"),
            ("git commit -a ../x", "deny", "outside"),
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], want)
                self.assertIn(part, out["reason"])
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["ls"]}}})
        self.assertEqual(verdict("git commit", cfg)["reason"], "no allow rule matches")

    def test_a_variable_the_policy_does_not_trust_escalates(self):
        # (line, the variable the reason names). In a scratch repository the `VISUAL`,
        # `XDG_CONFIG_HOME`, `RAVDO_BACKLOG_CLI`, `RAVDO_ROOT` and `PYTHONUSERBASE` forms ran a
        # program of the worktree (RV-282); the others are not known to be harmless.
        for command, name in (
            ("VISUAL=./x git commit", "VISUAL"),
            ("env VISUAL=./x git commit", "VISUAL"),
            ("XDG_CONFIG_HOME=cfg git diff", "XDG_CONFIG_HOME"),
            ("env XDG_CONFIG_HOME=cfg git status", "XDG_CONFIG_HOME"),
            ("GNUPGHOME=gpg git log", "GNUPGHOME"),
            ("RAVDO_BACKLOG_CLI=./x .ravdo/ravdo backlog task list", "RAVDO_BACKLOG_CLI"),
            ("env RAVDO_ROOT=other .ravdo/ravdo test", "RAVDO_ROOT"),
            ("RAVDO_CONFIG=x.toml ./.ravdo/ravdo check", "RAVDO_CONFIG"),
            ("RAVDO_UPGRADE_NEXT_COMMAND=x .ravdo/ravdo upgrade", "RAVDO_UPGRADE_NEXT_COMMAND"),
            ("RAVDO_FULL=1 .ravdo/ravdo test", "RAVDO_FULL"),
            ("PYTHONUSERBASE=ub .ravdo/ravdo test", "PYTHONUSERBASE"),
            ("env PYTHONHOME=py .ravdo/ravdo check", "PYTHONHOME"),
            ("npm_config_script_shell=./x .ravdo/ravdo backlog board", "npm_config_script_shell"),
            ("UV_INDEX_URL=x .ravdo/ravdo format", "UV_INDEX_URL"),
            ("ravdo_jobs=1 .ravdo/ravdo check", "ravdo_jobs"),
            ("POSIXLY_CORRECT=1 sed -n p notes.txt", "POSIXLY_CORRECT"),
            ("env GCONV_PATH=g grep x notes.txt", "GCONV_PATH"),
            ("LOCPATH=l ls", "LOCPATH"),
            ("LC_ALL=C grep x notes.txt", "LC_ALL"),
            ("TMPDIR=t cat notes.txt", "TMPDIR"),
            ("env FOO=1 head notes.txt", "FOO"),
            ("FOO= tail notes.txt", "FOO"),
            ("FOO=1 wc -l notes.txt", "FOO"),
            ("FOO=1 pwd", "FOO"),
            ("FOO=1 git add notes.txt", "FOO"),
            ("FOO=1 git show HEAD", "FOO"),
            ("RAVDO_JOBS=1 VISUAL=./x git commit", "VISUAL"),
            ("env UV_CACHE_DIR=.uv-cache VISUAL=./x git commit", "VISUAL"),
            ("git status && VISUAL=./x git commit", "VISUAL"),
            (">out VISUAL=./x git commit", "VISUAL"),
            ('"env" VISUAL=./x git commit', "VISUAL"),
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn(f"variable {name} ", out["reason"])
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["python3 scripts/*"]}}})
        self.assertEqual(verdict("FOO=1 python3 scripts/a.py", cfg)["verdict"], "escalate")

    def test_a_trusted_variable_takes_only_a_trusted_value(self):
        for command in (
            'RAVDO_JOBS="1 SHELL=./x" .ravdo/ravdo test',  # a command may expand it unquoted
            "RAVDO_JOBS=-f .ravdo/ravdo test",
            "env RAVDO_JOBS=x .ravdo/ravdo check",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("value of RAVDO_JOBS", out["reason"])

    def test_a_glob_in_a_value_for_env_escalates(self):
        # The shell globs the words of `env`, so a file named `UV_CACHE_DIR=..` chooses the value.
        for command in (
            "env UV_CACHE_DIR=* .ravdo/ravdo format",
            "env UV_CACHE_DIR=.? .ravdo/ravdo format",
            "env UV_CACHE_DIR=[.]. .ravdo/ravdo format",
            "env UV_CACHE_DIR=^x .ravdo/ravdo format",  # zsh with `extendedglob`, and the next
            "env UV_CACHE_DIR=.# .ravdo/ravdo format",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn("for `env`", out["reason"])
        for command in (
            "env 'UV_CACHE_DIR=a*' .ravdo/ravdo format",
            "UV_CACHE_DIR=* .ravdo/ravdo format",  # the shell does not glob a bare assignment
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_trusted_variables_stay_allowed(self):
        for command in (
            "RAVDO_JOBS=4 .ravdo/ravdo check",
            "env RAVDO_JOBS=1 .ravdo/ravdo test --full",
            "RAVDO_JOBS= .ravdo/ravdo check",
            'RAVDO_JOBS="4" .ravdo/ravdo check',
            'env "RAVDO_JOBS=4" .ravdo/ravdo check',  # env reads the word without its quotes
            r"env RAVDO_JOBS\=4 .ravdo/ravdo check",
            "UV_CACHE_DIR=.uv-cache .ravdo/ravdo format",
            'UV_CACHE_DIR=".uv cache" .ravdo/ravdo lint',
            "env UV_CACHE_DIR=.uv-cache RAVDO_JOBS=2 git status",
            ">out RAVDO_JOBS=1 .ravdo/ravdo test",
            "git status && RAVDO_JOBS=1 .ravdo/ravdo check",
            "env git status",
            "ls A=1 'B=2'",  # arguments, not assignments
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_quoted_assignment_is_a_command_and_escalates(self):
        # bash, dash and zsh ran the file `RAVDO_JOBS=./x` for the first of these (RV-282).
        for command, word in (
            ("'RAVDO_JOBS=./x' ls", "RAVDO_JOBS=./x"),
            (r"RAVDO_JOBS\=./x ls", "RAVDO_JOBS=./x"),
            ('"RAVDO_JOBS"=./x git status', "RAVDO_JOBS=./x"),
            (r"RAVDO\_JOBS=1 ls", "RAVDO_JOBS=1"),
            ('""RAVDO_JOBS=1 ls', "RAVDO_JOBS=1"),
            ('RAVDO_JOBS"="1 ls', "RAVDO_JOBS=1"),
            ('R"AVDO_JOB"S=1 ls', "RAVDO_JOBS=1"),
            ("UV_CACHE_DIR=ok 'RAVDO_JOBS=1' ls", "RAVDO_JOBS=1"),
            (">out 'UV_CACHE_DIR=x' cat notes.txt", "UV_CACHE_DIR=x"),
            ("git status; 'RAVDO_JOBS=1' ls", "RAVDO_JOBS=1"),
            ("'FOO=1' ls", "FOO=1"),
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn(f"`{word}` as a command", out["reason"])

    def test_an_unsafe_variable_does_not_soften_a_deny(self):
        # RV-286: the early escalate for these names used to hide the deny rule behind it.
        for command in (
            "GIT_DIR=x git push",
            "env GIT_DIR=x git push origin main",
            "LD_PRELOAD=x git push",
            "PATH=x curl example.test",
            "HOME=x EDITOR=y git push",
            "GIT_DIR=x git status; git push",
            "GIT_DIR=x git status && git push",
            "GIT_DIR=x cat /etc/passwd",
            "GIT_DIR=/etc/x git status",
            "LD_PRELOAD=/lib/x.so git status",
            "FOO=1 GIT_DIR=x git push",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")
        out = verdict("GIT_DIR=x git push")
        self.assertEqual(out["rule"], "git push")

    def test_an_unsafe_variable_on_an_undenied_line_escalates_and_never_allows(self):
        for command in (
            "GIT_DIR=x git status",
            "env PATH=x ls",
            "GIT_DIR=x git commit --amend",
            "GIT_DIR=x python3 x.py",
            "GIT_DIR=x",
            "SSH_AUTH_SOCK=x git log",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "escalate")

    def test_once_is_refused_for_a_denied_line_with_an_unsafe_variable(self):
        out = verdict("GIT_DIR=x git push")
        decision, refusal = approvals.decide(
            "once", out, approvals.Prompt(shape="claude", command="GIT_DIR=x git push"), {}
        )
        self.assertIsNone(decision)
        self.assertIn("denied by policy", refusal)

    def test_a_variable_never_changes_a_deny_or_an_earlier_escalation(self):
        for command in (
            "VISUAL=./x git push",
            "FOO=1 git commit -F ../x",
            "'RAVDO_JOBS=1' git push",
            "FOO=1 cat /etc/passwd",
            "FOO=/etc/x git status",
            "FOO=1 git status && git push",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")
        for command, text in (
            ("LD_PRELOAD=x git status", "LD_PRELOAD can change what runs"),
            ("GIT_DIR=x git status", "GIT_DIR can change what runs"),
            ("PATH=x ls", "PATH can change what runs"),
            ("GIT_DIR=x", "GIT_DIR can change what runs"),
            ("FOO=1 git commit --amend", "--amend"),
            ("FOO=$X git status", "expansion"),
            ("FOO=1 python3 x.py", "no allow rule"),
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "escalate")
                self.assertIn(text, out["reason"])

    def test_absolute_paths_escalate_when_the_worktree_is_unknown(self):
        self.assertEqual(verdict("cat /work/demo-wt/a", worktree="")["verdict"], "escalate")
        self.assertEqual(verdict("cat a.txt", worktree="")["verdict"], "allow")

    def test_the_verdict_names_its_rule_and_reason(self):
        out = verdict("git push origin main")
        self.assertEqual(out["rule"], "git push")
        self.assertIn("git push", out["reason"])

    def test_config_replaces_the_pattern_lists(self):
        cfg = config.Config(
            Path("/x"),
            {"worker": {"approvals": {"allow": ["python3 scripts/*"], "deny": ["git status"]}}},
        )
        self.assertEqual(verdict("python3 scripts/regen.py", cfg)["verdict"], "allow")
        self.assertEqual(verdict("git status", cfg)["verdict"], "deny")
        self.assertEqual(verdict("git diff", cfg)["verdict"], "escalate")

    def test_bad_config_is_reported(self):
        for bad in ({"allow": "git status"}, {"deny": [1]}, {"always": "yes"}, {"auto": 1}):
            cfg = config.Config(Path("/x"), {"worker": {"approvals": bad}})
            with self.assertRaises(approvals.ApprovalError):
                approvals.settings(cfg)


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

    def show(self, name):
        (self.root / "pane.txt").write_text(pane(name))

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

    def test_env_prefixed_commands_are_answered_in_both_shapes(self):
        for name, key in (("claude-env-ravdo.txt", "1"), ("codex-env-ravdo.txt", "y")):
            self.show(name)
            self.assertEqual(self.approve()[0], 0, name)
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

    def test_once_is_refused_for_a_gt_amp_target_that_hides_a_command_substitution(self):
        (self.root / "pane.txt").write_text(real_pane("cat a >&'$''(git push)'"))
        rc, out, err = self.approve("--once")
        self.assertEqual(rc, 1)
        self.assertIn("verdict: deny", out)
        self.assertIn("denied by policy", err)
        self.assertEqual(self.answers(), [])

    def test_a_named_redirect_exits_3_and_sends_nothing(self):
        (self.root / "pane.txt").write_text(real_pane("grep -e {v}>o -e /etc/passwd"))
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("ESCALATE", out)
        self.assertIn("named redirect", out)
        self.assertEqual(self.answers(), [])

    def test_a_comment_the_allow_rule_needs_exits_3_and_sends_nothing(self):
        (self.root / "pane.txt").write_text(real_pane("git commit # -m x"))
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("ESCALATE", out)
        self.assertIn("comment", out)
        self.assertEqual(self.answers(), [])

    def test_a_redirect_another_shell_reads_differently_exits_3_and_sends_nothing(self):
        (self.root / "pane.txt").write_text(real_pane("ls &>o curl"))
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("ESCALATE", out)
        self.assertIn("another shell", out)
        self.assertEqual(self.answers(), [])

    def test_a_zsh_command_path_argument_exits_3_and_sends_nothing(self):
        (self.root / "pane.txt").write_text(real_pane("git diff --src-prefix =ls"))
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("ESCALATE", out)
        self.assertIn("zsh", out)
        self.assertEqual(self.answers(), [])

    def test_a_zsh_extended_glob_exits_3_and_sends_nothing(self):
        (self.root / "pane.txt").write_text(real_pane("sed -n p ^x"))
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("ESCALATE", out)
        self.assertIn("zsh", out)
        self.assertEqual(self.answers(), [])

    def test_a_parameter_only_zsh_expands_exits_3_and_sends_nothing(self):
        (self.root / "pane.txt").write_text(real_pane("git commit $=''--amend"))
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("ESCALATE", out)
        self.assertIn("zsh", out)
        self.assertEqual(self.answers(), [])

    def test_a_grep_pattern_beside_an_option_glob_exits_3_and_sends_nothing(self):
        (self.root / "pane.txt").write_text(real_pane("grep /etc/passwd *"))
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("ESCALATE", out)
        self.assertIn("can become an option", out)
        self.assertEqual(self.answers(), [])

    def test_a_sed_script_that_runs_a_command_exits_3_and_sends_nothing(self):
        (self.root / "pane.txt").write_text(real_pane("sed -n '1e git push' notes.txt"))
        rc, out, _ = self.approve()
        self.assertEqual(rc, approvals.ESCALATED)
        self.assertIn("ESCALATE", out)
        self.assertIn("`sed` script", out)
        self.assertEqual(self.answers(), [])

    def test_a_glob_that_can_become_an_option_exits_3_and_sends_nothing(self):
        for command in ("sed -n p *", "grep x */x"):
            with self.subTest(command=command):
                (self.root / "pane.txt").write_text(real_pane(command))
                rc, out, _ = self.approve()
                self.assertEqual(rc, approvals.ESCALATED)
                self.assertIn("ESCALATE", out)
                self.assertIn("can become an option", out)
                self.assertEqual(self.answers(), [])

    def test_a_path_attached_to_a_short_option_exits_3_and_sends_nothing(self):
        for command in ("grep -f/etc/passwd notes.txt", "git commit -F../x"):
            with self.subTest(command=command):
                (self.root / "pane.txt").write_text(real_pane(command))
                rc, out, _ = self.approve()
                self.assertEqual(rc, approvals.ESCALATED)
                self.assertIn("ESCALATE", out)
                self.assertIn("short option", out)
                self.assertEqual(self.answers(), [])

    def test_accepting_a_changelog_section_exits_3_and_sends_nothing(self):
        for command in (
            ".ravdo/ravdo changelog accept 1.2.0",
            ".ravdo/ravdo changelog accept 1.2.0 --file docs/NOTES.md",
        ):
            with self.subTest(command=command):
                (self.root / "pane.txt").write_text(real_pane(command))
                rc, out, _ = self.approve()
                self.assertEqual(rc, approvals.ESCALATED)
                self.assertIn("ESCALATE", out)
                self.assertIn("released changelog section", out)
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
        (self.root / "pane.txt").write_text(OTHER_PANE)
        self.assertEqual(self.approve("--deny")[0], 0)
        (sent,) = self.answers()
        self.assertIn("declined an unrecognized prompt:", sent["message"])
        self.assertNotIn("`` ", sent["message"])
        self.assertNotIn("``:", sent["message"])
        self.assertIn("handoff", sent["message"])

    def test_an_unrecognized_prompt_is_not_called_folder_trust(self):
        (self.root / "pane.txt").write_text(OTHER_PANE)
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
            (self.root / "pane.txt").write_text(text)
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
        (self.root / "pane.txt").write_text(stale_codex_pane())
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
        (self.root / "pane.txt").write_text(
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
        (self.root / "pane.txt").write_text(auto_only_pane())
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
        (self.root / "pane.txt").write_text("working\n")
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
            patch.object(worker, "git_out", return_value="0"),
            patch.object(worker.time, "sleep"),
            contextlib.redirect_stdout(out),
        ):
            worker.watch(self.cfg, "rv1", self.root, handoff, base="main", interval=0)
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
        (self.root / "pane.txt").write_text(real_pane("git status", "git diff"))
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


class RereadSubstitutionTest(unittest.TestCase):
    """bash takes `>&word` as `&>word` and expands the word a second time, so a quoted `>&` target
    can hold a command substitution that the line's first reading never showed."""

    def test_a_gt_amp_target_with_a_split_quoted_substitution_is_denied(self):
        for command in (
            "cat a >&'$''(git push)'",
            "cat a >&\"$\"'(git push)'",
            "cat a 1>&'$''(git push)'",
            "cat a >&'x$''(git push)'",
            "cat a >&'$''(echo; git push)'",
            "cat a >&'$''(g\"\"it push)'",  # the second reading drops the quotes again
            "cat a >&'$''(cat /etc/passwd)'",
            r"cat a >&\$\(git\ push\)",
            "ls | cat a >&'$''(git push)'",
            ">&'$''(git push)' cat a",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "deny", out)
                self.assertIn("hides a command substitution", out["reason"])

    def test_the_deny_names_the_rule_that_matches_the_hidden_command(self):
        out = verdict("cat a >&'$''(git push)'")
        self.assertEqual(out["rule"], "git push")
        self.assertIn("matches deny rule `git push`", out["reason"])

    def test_a_deny_beats_an_escalation_found_earlier_in_the_line(self):
        for command in ("sed -e p >&'$''(git push)'", "python3 x >&'$''(git push)'"):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny", command)

    def test_a_configured_deny_rule_applies_to_the_hidden_command(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"deny": ["echo"]}}})
        self.assertEqual(verdict("cat a >&'$''(echo ran)'", cfg)["verdict"], "deny")

    def test_other_quoted_gt_amp_targets_still_escalate(self):
        for command in (
            "cat a >&'a b'",
            "cat a >&'$HOME'",
            'cat a >&"x"',
            "cat a >&'$''(echo ran)'",  # no deny rule matches it: a human decides (RV-292)
            "cat a >&'$''(echo ran; cat b)'",
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "escalate", command)

    def test_a_denied_substitution_in_a_target_that_is_not_reread_is_not_this_rule(self):
        for command in ("cat a >'$''(git push)'", "cat a &>'$''(git push)'", "cat '$''(git push)'"):
            with self.subTest(command=command):
                self.assertNotIn("hides a command substitution", verdict(command)["reason"])

    def test_a_substitution_in_a_target_that_is_not_reread_is_not_this_rule(self):
        for command in ("cat a >'$''(git push)'", "cat a &>'$''(git push)'", "cat '$''(x)'"):
            with self.subTest(command=command):
                self.assertNotIn("command substitution", verdict(command)["reason"])


class LineSubstitutionTest(unittest.TestCase):
    """RV-312: bash runs what a `$(...)` or backtick pair holds, so a denied command there denies
    the line. Only what bash runs counts: a deny cannot be answered with `--once`."""

    def test_a_denied_command_in_a_substitution_is_denied(self):
        for command in ("cat a $(git push)", "cat a `git push`"):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual(out["verdict"], "deny", out)
                self.assertEqual(out["rule"], "git push")
                self.assertIn("command substitution `git push`", out["reason"])

    def test_every_substitution_that_bash_runs_is_judged(self):
        for command in (
            'cat "$(git push)"',
            'cat "x `git push` y"',
            "cat a $(echo $(git push))",
            'cat a $(git push "$(git branch --show-current)")',
            "cat a $(git push origin ${BRANCH:-main})",
            "cat a ${X:-$(git push)}",
            "cat a $(cd x; git push)",
            "cat a $(ls && GIT_DIR=x git push)",
            "cat a $(ls\ngit push)",
            'cat "$(\ngit push\n)"',
            "cat a $(git \\\npush)",
            'cat a $(echo ")"; git push)',
            'cat "it\'s $(git push)"',
            "cat $'a\\'b' $(git push)",
            "cat a `echo \\`git push\\``",
            "cat a $((1 + $(git push)))",
            "cat a\n# don't\ncat $(git push)",
            "cat a <(ls) $(git push)",  # other syntax the policy cannot judge
            "cat a >&'$(git push)'",  # bash expands this target a second time
            "cat a >&'$''(echo $(git push))'",
            "cat a >&'$''(git push $(date))'",
            "cat a >&'`git push`'",
            'cat <<< "$(git push)"',  # a here-string is no heredoc
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny", command)

    def test_a_denied_command_beside_a_substitution_is_denied(self):
        for command in (
            "git push origin $(date)",
            'git push "`date`"',
            "git push '$(date)'",  # literal text, and the command is denied without it too
            "ls; GIT_DIR=$(pwd) git push",
            "echo $(date)\ngit push",
        ):
            with self.subTest(command=command):
                out = verdict(command)
                self.assertEqual((out["verdict"], out["rule"]), ("deny", "git push"), out)
                self.assertIn("without its substitutions", out["reason"])

    def test_the_outside_the_worktree_rule_applies_inside_a_substitution(self):
        out = verdict("cat a $(cat /etc/passwd)")
        self.assertEqual((out["verdict"], out["rule"]), ("deny", "outside the worktree"), out)

    def test_a_configured_deny_rule_applies_inside_a_substitution(self):
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"deny": ["echo"]}}})
        self.assertEqual(verdict("cat a $(echo ran)", cfg)["verdict"], "deny")

    def test_text_that_bash_does_not_run_still_escalates(self):
        for command in (
            "git commit -m 'docs: never `git push` here'",
            "echo '$(git push)'",
            "cat \\$(git push)",
            "cat \\`git push\\`",
            'cat "\\$(git push)"',
            "cat $'`git push`'",
            "cat $(echo $'a\ngit push\nb')",  # one quoted word over three lines
            "cat $(echo 'a\ngit push\nb')",
            'echo "$$(git push)"',
            "git status # `git push`",
            "git status;# $(git push)",
            "cat a $(echo git push)",
            "cat a $(ls)",
            "cat a $(git status) 'git push'",
            # a heredoc body can be literal text, so a line with `<<` is not read
            "git commit -m \"$(cat <<'EOF'\nnever `git push` here\nEOF\n)\"",
            "$(" * 5000 + "git push",  # too deep to read, and no crash
        ):
            with self.subTest(command=command[:80]):
                self.assertEqual(verdict(command)["verdict"], "escalate", command[:80])

    def test_the_prompt_is_read_as_one_line_and_its_description_as_prose(self):
        options = [approvals.Option(1, "Yes", "1"), approvals.Option(2, "No", "2")]
        for command, reason, want in (
            ("git status", "Check state before the coordinator runs `git push`", "allow"),
            ("git commit -m 'title\nnever `git push` here\n'", "", "escalate"),
            ("git status\ncat $(git push)", "", "deny"),
        ):
            with self.subTest(command=command):
                prompt = approvals.Prompt("claude", command=command, reason=reason, options=options)
                out = approvals.assess(config.Config(Path("/x"), {}), prompt, WT)
                self.assertEqual(out["verdict"], want, out)


class CommentTest(unittest.TestCase):
    """RV-239: bash passes no comment to the command, so an allow must hold without it."""

    CFG = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["python3 *"]}}})

    def test_a_comment_does_not_satisfy_an_allow_rule(self):
        for command in (
            "python3 #x",
            "python3\t#x",
            "python3 #x y",
            "python3 # x.py",
            "python3 >o #x",
            "python3 #x; python3 x.py",  # the comment runs to the end of the line
            "python3 #x && python3 x.py",
            "python3 x.py && python3 #x",
        ):
            with self.subTest(command=command):
                out = verdict(command, self.CFG)
                self.assertEqual((out["verdict"], out["rule"]), ("escalate", ""))
                self.assertIn("comment", out["reason"])
        self.assertIn("`#x`", verdict("python3 #x", self.CFG)["reason"])

    def test_a_hash_bash_reads_as_text_stays_allowed(self):
        # The rule needs the word with the `#`, so a comment found there would escalate.
        cfg = config.Config(Path("/x"), {"worker": {"approvals": {"allow": ["cat *#*"]}}})
        for command in (
            "cat a#x",
            "cat ''#x",
            r"cat \#x",
            r"cat \ #x",
            "cat '#x'",
            'cat "a #x"',
            "cat {#x",
            "cat x\r#x",  # a carriage return does not end a word
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command, cfg)["verdict"], "allow")

    def test_a_comment_after_a_line_the_policy_allows_without_it_stays_allowed(self):
        for command in ("python3 x.py #y", "python3 x.py # python3", "python3 x.py #;python3 y"):
            with self.subTest(command=command):
                self.assertEqual(verdict(command, self.CFG)["verdict"], "allow")

    def test_a_comment_does_not_hide_an_editor_or_a_missing_redirect_target(self):
        for command in (
            "git commit # -m x",  # bash runs `git commit`, which opens the editor
            "git commit -q # -F notes.txt",
            "cat notes.txt >#x",  # no target: every probed shell rejects the line
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "escalate")

    def test_a_comment_never_softens_a_deny(self):
        for command in ("git push #x", "git status #x; curl y", "cat #x /etc/passwd"):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "deny")

    def test_a_quote_a_comment_leaves_open_does_not_stop_an_allow(self):
        for command in (
            "git status # don't",
            "git status #don't",
            'git status # say "hi',
            "git status && git diff # it's done",
            "git status # don't; rm x",  # no shell runs `rm`: the quote swallows it
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "allow")

    def test_a_line_with_an_open_quote_in_a_comment_is_judged_as_one_without(self):
        for command, want in (
            ("git push # don't", "deny"),
            ("git status; curl y # don't", "deny"),
            ("cat # /etc/passwd isn't read", "deny"),
            ("git status # ; curl y ; don't", "deny"),
            ("git commit # don't", "escalate"),  # bash opens the editor
            ("git status; # don't", "escalate"),
            ("# don't", "escalate"),
            ("cat x ># don't", "escalate"),
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], want)
        out = verdict("python3 # don't", self.CFG)
        self.assertEqual(out["verdict"], "escalate")
        self.assertIn("`# don't` as a comment", out["reason"])

    def test_an_open_quote_outside_a_plain_comment_still_escalates(self):
        for command in (
            "git status don't # x",  # the quote opens before the `#`, so it is no comment
            "git status 'a # b",
            "git status # x\\",
            "git status # $(x) don't",
            "git status # `x` don't",
            "git status # ${x} don't",
            "git status # <<x don't",
            "git status # (don't)",
            "git status # & don't",
            "git status # $'\\''; rm x",  # a shell that reads `#` as a word runs `rm`
            "git status # $[ ' ]; rm x",
            "git status # ; (( ' )) ; rm x",
            "git status # don't\nrm x",  # the comment ends at the newline
            # Interactive zsh drops `!"` as history expansion, so `rm` is in no quote there.
            'git status #!"; rm x',
            'git log "!" # say "; rm x',
        ):
            with self.subTest(command=command):
                self.assertEqual(verdict(command)["verdict"], "escalate")

    def test_an_open_quote_in_a_comment_does_not_hide_a_denied_second_line(self):
        options = [approvals.Option(1, "Yes", "1")]
        command = "git status # don't\ngit push"
        prompt = approvals.Prompt("claude", command=command, options=options)
        self.assertEqual(approvals.assess(config.Config(Path("/x"), {}), prompt)["verdict"], "deny")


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
