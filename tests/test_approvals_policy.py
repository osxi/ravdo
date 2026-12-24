"""The `worker approve` policy: one simple command is judged, anything else escalates (RV-344)."""

import unittest
from pathlib import Path

import support  # noqa: F401
from ravdo import approvals, config

WT = "/work/demo-wt"


def rules(**table):
    return config.Config(Path("/x"), {"worker": {"approvals": table}} if table else {})


def verdict(command, cfg=None, worktree=WT):
    return approvals.classify(cfg or rules(), command, worktree)


class PolicyCase(unittest.TestCase):
    def check(self, want, commands, cfg=None, worktree=WT):
        for command in commands:
            with self.subTest(command=command[:80]):
                out = verdict(command, cfg, worktree)
                self.assertEqual(out["verdict"], want, out)


class SimpleCommandTest(PolicyCase):
    def test_a_simple_command_an_allow_rule_matches_is_allowed(self):
        self.check(
            "allow",
            (
                "git status --short",
                "git add framework/lib/ravdo/approvals.py",
                "git commit -m 'feat: x'",
                "git diff",
                ".ravdo/ravdo check --jobs 4",
                "./.ravdo/ravdo format",
                ".ravdo/ravdo backlog task RV-1 --plain",
                "cat tests/test_x.py",
                "ls -la framework/lib",
                "cat /work/demo-wt/README.md",
                "cat /dev/null",
                "  ls\tsrc ",
                "cat 'a b.txt' \"it's.txt\"",
                "ls 'a;b' 'x*' '$HOME' '#x' '!y' 'a>b'",  # quoted: ordinary text
                "cat src/__tests__/x.js 'app/(group)/page.tsx'",
            ),
        )

    def test_a_command_a_deny_rule_matches_is_denied(self):
        self.check(
            "deny",
            (
                "git push origin main",
                "git remote add origin x",
                "git fetch",
                "git pull",
                "git clone x",
                "git config user.name x",
                "git clean -fd",
                "git reset --hard HEAD~1",
                "gh pr create",
                "curl -sSL https://example.invalid/x",
                "wget x",
                "pip install requests",
                "npm install",
                "cargo install ripgrep",
                "rm -rf build",
                "'git' \"push\"",
                "g''it push",
            ),
        )
        out = verdict("git push origin main")
        self.assertEqual(out["rule"], "git push")
        self.assertIn("git push", out["reason"])

    def test_a_path_outside_the_worktree_is_denied(self):
        self.check(
            "deny",
            (
                "cat /etc/passwd",
                "ls ../other",
                "cat ~/.ssh/id_x",
                "cat sub/../../x",
                "cat '/etc/passwd'",
                "git diff --output=../x",
                "git add ../x",
                "grep x /etc/passwd",
                "sed -n 1p /etc/passwd",
                "git commit -F /etc/x",
                "git commit --file=/etc/x",
                "git commit -m /api /etc/x",
                "git commit -m x -- /etc/x",
            ),
        )
        self.assertEqual(verdict("cat /etc/passwd")["rule"], "outside the worktree")
        self.check("escalate", ("cat /work/demo-wt/a", "cat ~/a", "cat ../a"), worktree="")
        self.check("allow", ("cat a.txt",), worktree="")

    def test_a_command_no_rule_matches_escalates(self):
        self.check("escalate", ("python3 scripts/regen.py --all", "bash -c 'git status'", "", " "))

    def test_config_replaces_the_lists(self):
        cfg = rules(allow=["python3 scripts/*"], deny=["git status"])
        self.check("allow", ("python3 scripts/regen.py",), cfg)
        self.check("deny", ("git status",), cfg)
        self.check("escalate", ("git diff",), cfg)

    def test_bad_config_is_reported(self):
        for bad in ({"allow": "git status"}, {"deny": [1]}, {"always": "yes"}, {"auto": 1}):
            with self.assertRaises(approvals.ApprovalError):
                approvals.settings(rules(**bad))


class NotSimpleTest(PolicyCase):
    """Whatever the lists say: `*` allows every command and these still escalate."""

    LINES = (
        # chains, pipes, the background and subshells
        "git status && git diff",
        "git status; ls",
        "ls || ls",
        "ls | head",
        "ls &",
        "(ls)",
        "{ ls; }",
        "ls\nls",
        "ls\r",
        # redirects
        "git status 2>/dev/null",
        "ls >out",
        "cat <notes.txt",
        "ls >&'out'",
        "ls {v}>out",
        "cat <<< x",
        # substitutions and variables
        "cat $(ls)",
        "cat `ls`",
        'cat "$(ls)"',
        'cat "`ls`"',
        "cat $F",
        'cat "$F"',
        "cat ${F}",
        "cat $'x'",
        "cat <(ls)",
        "cat '$(ls)'",  # text here, but refused all the same
        "git commit -m 'never `git push` here'",
        "grep 'a << b' notes.txt",
        "RAVDO_JOBS=4 .ravdo/ravdo check",
        "PATH=bin ls",
        "'A=1' ls",
        "env ls",
        "env RAVDO_JOBS=1 .ravdo/ravdo test",
        # globs, braces, comments and history
        "ls *",
        "ls src/?.py",
        "ls [ab]",
        "ls {a,b}",
        "ls ^x",
        "git diff HEAD^",
        "ls a#b",
        "ls # x",
        "ls !x",
        'ls "!x"',
        # words zsh replaces
        "cat =ls",
        "cat ''=ls",
        "cat a==ls",
        "cat a:=ls",
        # a home folder in the middle of a word
        "grep a=~/x notes.txt",
        "grep a:~/x notes.txt",
        # quoting it does not read
        r"cat a\ b",
        r'cat "a\"b"',
        "git status 'open",
        "git status # don't",
        "ls é",
    )

    def test_a_line_that_is_not_one_simple_command_escalates(self):
        self.check("escalate", self.LINES)
        self.check("escalate", self.LINES, rules(allow=["*"], deny=[]))

    def test_a_denied_command_in_such_a_line_escalates_and_is_never_allowed(self):
        self.check(
            "escalate",
            (
                "git status && git push",
                "RAVDO_JOBS=4 git push",
                "cat a $(git push)",
                "echo hi > /tmp/x",
                "cat a >&'$''(git push)'",
                "$(" * 5000 + "git push",
            ),
        )

    def test_the_reason_says_what_is_judged(self):
        self.assertIn("one simple command", verdict("ls | head")["reason"])


class SupersededTaskTest(PolicyCase):
    """The criteria of the tasks RV-336 closed as superseded, each as a line that must escalate."""

    CASES = {
        "RV-238": ("git {v}>o push",),
        "RV-254": (
            "sed -n 's/a/b/p' notes.txt",
            "sed -n 's/a/b/w o' notes.txt",
            "sed -n 's/a/b/e' notes.txt",
        ),
        "RV-255": ("sed -n '/def/p' notes.txt", "sed -n 'w /tmp/x' notes.txt"),
        "RV-259": ("wc --files0-from=list.txt", "wc --files0-from=*", "wc --files0 list.txt"),
        "RV-287": ("LC_ALL=C grep x notes.txt",),
        "RV-324": (
            "cat <<EOF\n$(git push)\nEOF",
            "cat <<'EOF'\n$(git push)\nEOF",
        ),
        "RV-325": ("cat <(git push)",),
        "RV-326": ("git push ${REMOTE}", "git push &", "(git push)"),
        "RV-328": ("git add -nvAf x", "git status -sbzv"),
        "RV-334": ("git status !\"'\"'; rm x \\'", "git status #!\"'\"'; rm x \\'"),
    }

    def test_each_criterion_escalates(self):
        for task, commands in self.CASES.items():
            with self.subTest(task=task):
                self.check("escalate", commands)

    def test_rv_328_the_harmless_letters_are_allowed(self):
        self.check("allow", ("git add -nv x", "git status -sb"))

    def test_rv_331_a_path_after_a_space_in_a_quoted_option_escalates(self):
        cfg = rules(allow=["python3 scripts/*"])
        self.check("escalate", ("python3 scripts/x.py '--cmd=rm /etc/x'",), cfg)
        self.check("allow", ("python3 scripts/x.py '--cmd=rm x'",), cfg)


class SingleCommandRiskTest(PolicyCase):
    """An allow rule matches the first words only. These single commands do more than they show."""

    def test_a_git_option_that_is_not_listed_escalates(self):
        commands = (
            "git add -f x",
            "git add --force x",
            "git add --forc x",
            "git add -p",
            "git add -e",
            "git add -i",
            "git add -- -f",
            "git status -v",
            "git status --verbose",
            "git diff --output=x",
            "git diff --outpu x",
            "git diff --ext-diff",
            "git show --textconv HEAD:x",
            "git log --show-signature",
            "git log --format=%G?",
            "git log '--format=%h %-GK'",
            "git show --pretty %GS",
            "git log --remerge-diff",
            "git log --alternate-refs",
            "git diff --submodule=diff",
            "git -C sub status",
            "git --no-pager log",
        )
        self.check("escalate", commands)
        self.check("escalate", commands, rules(allow=["git"]))

    def test_everyday_git_options_are_allowed(self):
        self.check(
            "allow",
            (
                "git add -A",
                "git add -u -v",
                "git add --all",
                "git status -uno",
                "git status --porcelain=v1 --branch",
                "git diff --stat --cached",
                "git diff -U5 main..HEAD",
                "git diff HEAD~1 -- src/x.py",
                "git log --oneline -5",
                "git log -n 3 --graph --all",
                "git log --format=%h/%s",
                "git log -p src/x.py",
                "git show --stat HEAD",
                "git show HEAD:notes.txt",
                "git show 'HEAD^'",
            ),
        )

    def test_a_commit_needs_a_message_and_only_listed_options(self):
        commands = (
            "git commit",
            "git commit -a",
            "git commit x",
            "git commit --amend",
            "git commit --amend -m x",
            "git commit -m x --amend",
            "git commit -m -- --amend",
            "git commit -m x -- --amend",
            "git commit --amen -m x",
            "git commit --amend --no-edit",
            "git commit -n -m x",
            "git commit -an -m x",
            "git commit -nm x",
            "git commit --no-verify -m x",
            "git commit -e -m x",
            "git commit -v -m x",
            "git commit -S -m x",
            "git commit -c HEAD",
            "git commit -t notes.txt",
            "git commit -m x --no-message",
            "git commit --fixup=amend:HEAD",
            "git commit --trailer a=b -m x",
            "git commit --author -m",
            "git commit -- -m x",
            "git commit -m",
            "git commit -m -F/etc/x",
            "git commit -F../x",
        )
        self.check("escalate", commands)
        self.check("escalate", commands, rules(allow=["git"]))
        self.assertIn("editor", verdict("git commit -a")["reason"])

    def test_a_commit_message_is_text(self):
        for worktree in (WT, ""):
            self.check(
                "allow",
                (
                    "git commit -m /api",
                    'git commit -m "/api returns 404"',
                    "git commit -am '../x, and never git push; ok'",
                    "git commit -m a -m /b",
                    "git commit --message=/api",
                    "git commit --message /api",
                    "git commit -mfix",
                    "git commit -F notes.txt",
                    "git commit --no-edit",
                    "git commit -qs -m x src/x.py",
                ),
                worktree=worktree,
            )

    def test_a_grep_pattern_is_text(self):
        self.check(
            "allow",
            (
                "grep -nE '/home/|@' notes.txt docs/a.md",
                "grep -rn --include='*.py' /etc/x framework",
                "grep -n -A 3 -m1 /etc/x notes.txt",
                "grep '..' notes.txt",
                "grep -c TODO notes.txt",
            ),
        )

    def test_a_grep_option_that_is_not_listed_escalates(self):
        # It can change which word is the pattern, so no word is taken for one.
        self.check(
            "escalate",
            (
                "grep /etc/passwd -e x",
                "grep -e x /etc/passwd",
                "grep -f /etc/x notes.txt",
                "grep -f/etc/x notes.txt",
                "grep --file=/etc/x notes.txt",
                "grep -d skip x notes.txt",
                "grep -A x /etc/passwd",
                "grep -- /etc/x notes.txt",
            ),
        )

    def test_sed_only_prints_lines(self):
        self.check(
            "allow",
            (
                "sed -n 5p notes.txt",
                "sed -n '10,20p' a.txt b.txt",
                "sed -n '$p' a",
                "sed -n '1,5p;9p' a",
            ),
        )
        commands = (
            "sed -n",
            "sed -n '1e git push' notes.txt",
            "sed -n 'w out.txt' notes.txt",
            "sed -n -i p notes.txt",
            "sed -n 1p notes.txt -i",
            "sed -n -f script.sed notes.txt",
            "sed -i 1d notes.txt",
        )
        self.check("escalate", commands)
        self.check("escalate", commands, rules(allow=["sed"]))

    def test_wc_takes_only_its_counting_options(self):
        self.check("allow", ("wc -l notes.txt", "wc -lw a b", "wc --lines a"))

    def test_a_ravdo_changelog_command_escalates(self):
        for allow in (approvals.ALLOW, ["*"], [".ravdo/ravdo changelog accept"]):
            self.check(
                "escalate",
                (
                    ".ravdo/ravdo changelog accept 1.2.0",
                    "./.ravdo/ravdo 'changelog' accept 1.2.0",
                    f"{WT}/.ravdo/ravdo changelog accept 1.2.0",
                ),
                rules(allow=allow),
            )
        self.assertIn(
            "released changelog section", verdict(".ravdo/ravdo changelog accept 1")["reason"]
        )
        self.check("allow", (".ravdo/ravdo records new cir 'changelog accept'",))

    def test_a_path_inside_a_word_escalates(self):
        cfg = rules(allow=["python3 scripts/*", "git", "ls"])
        self.check(
            "escalate",
            (
                "python3 scripts/x.py -o../x",
                "python3 scripts/x.py -vo/etc/x",
                "python3 scripts/x.py -Wl,-T,/etc/x",
                "python3 scripts/x.py --p=a,/etc/x",
                "python3 scripts/x.py --p=a/b:../x",
                "python3 scripts/x.py --p=@-L/etc/x",
                "python3 scripts/x.py @/etc/x",
                "python3 scripts/x.py out=/etc/x",
                "python3 scripts/x.py a=~/x",
                "python3 scripts/x.py file:///etc/x",
                "git show :/fix",
                "ls -I/etc",
            ),
            cfg,
        )
        self.check(
            "allow",
            (
                "python3 scripts/x.py --p=a,sub/x",
                "python3 scripts/x.py --p=a,/work/demo-wt/x",
                "python3 scripts/x.py @sub/my-lib/x",
                "git rebase main",  # only the commands on the default list have option lists
            ),
            cfg,
        )


class PromptTest(unittest.TestCase):
    OPTIONS = [approvals.Option(1, "Yes", "1"), approvals.Option(2, "No", "2")]

    def assess(self, command, reason=""):
        prompt = approvals.Prompt("claude", command=command, reason=reason, options=self.OPTIONS)
        return approvals.assess(rules(), prompt, WT)["verdict"]

    def test_a_command_on_several_lines_is_never_allowed(self):
        for command, want in (
            ("git status\ngit diff", "escalate"),
            ("git status\ngit push", "deny"),  # a whole line that a deny rule matches
            ("git status # don't\ngit push", "deny"),
            ("git commit -m 'title\nnever `git push` here\n'", "escalate"),
        ):
            with self.subTest(command=command):
                self.assertEqual(self.assess(command), want)

    def test_a_description_that_may_hold_a_denied_command_is_not_allowed(self):
        # A pane without rules around the command can show its second line as the description.
        for reason, want in (
            ("Show the tree", "allow"),
            ("Don't change anything; just look", "allow"),
            ("git push", "deny"),
            ("cat /etc/passwd", "deny"),
            ("ls; git push", "escalate"),
            ('ls;g""it push', "escalate"),
            ("ls && cat a >/etc/x", "escalate"),
            ("cat $(git push)", "escalate"),
            ("GIT_DIR=x git push", "escalate"),
            ("FOO=/etc/x git status", "escalate"),
        ):
            with self.subTest(reason=reason):
                self.assertEqual(self.assess("git status", reason), want)


if __name__ == "__main__":
    unittest.main()
