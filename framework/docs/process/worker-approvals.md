# Worker approval prompts

Reading tier: coordinator and worker reference (on demand).

A worker parked on a tool approval prompt shows as BLOCKED. The coordinator answers it or
escalates it with the exact question, so the human need not find the pane, except to say yes to a
prompt with no parsed command.

```
.ravdo/ravdo worker approve <agent> [--once|--always|--deny] [--dry-run] [--worktree PATH]
```

It reads the pane through the launcher, prints the parsed prompt (shape, command, reason,
options) and the verdict, then acts. `--worktree` is the worker's checkout (the BLOCKED event
passes it); without it any absolute or `..` path in a command escalates.

| Verdict | No flag | Exit |
| --- | --- | --- |
| allow | answers yes **once** | 0 |
| deny | refuses, then tells the worker what to do differently | 0 |
| escalate | prints `ESCALATE: <agent> asks to run <command> ...`, sends nothing | 3 |

Flags resolve an escalation. `--once` answers yes once and `--deny` refuses with the same
guidance; neither is needed for allow and deny. `--once` and `--always` are refused for a command a
deny rule matches. `--always` ("yes, do not ask again") is refused unless
`[worker.approvals] always = true`; no verdict ever picks it. `--dry-run` prints and sends nothing.
Both are also refused (exit 1) when no command was parsed, as on an unrecognized prompt: nothing was
judged, and no flag or config overrides this. To say yes, answer in the worker's pane; `--deny`
still refuses it from here.
A "yes, and switch to auto mode" option is never chosen by any verdict or flag. A prompt with no
other yes option escalates an allowed command, and only `--deny` can answer it.
A folder-trust prompt (the RV-95 case) always escalates and rejects every flag: trust belongs to the
human, see [worker folder trust](../../worker/README.md). Its `ESCALATE` line suggests no flag and
points to the worker's pane.

## Policy

```toml
[worker.approvals]
# allow = ["git status", ".ravdo/ravdo", "python3 scripts/*"]  # replaces the default allow list
# deny = ["git push", "gh", "curl"]                            # replaces the default deny list
# always = false  # true lets --always answer "yes, do not ask again" (never chosen automatically)
# auto = false    # true lets `worker watch` answer allow and deny verdicts itself
```

A pattern is a command prefix of whitespace-separated words; `*` and `?` match inside a word.
Every simple command in a line (split on `;`, `&&`, `||`, `|`) is judged; one deny denies the line,
any unknown command escalates it, all allowed allows it. As in bash, only unquoted, unescaped
operators split a line or redirect (`grep ';' notes.txt` is one command), only space and tab separate
words, and a number is a redirect's descriptor only when it is unquoted and touches the `<` or `>`
(`2>out`, not `2 >out`). A `-` right after `>&` or `<&` ends that redirect (`>&-x` passes `x`).
Defaults, in `approvals.py`:

- **allow**: `.ravdo/ravdo` (also `./.ravdo/ravdo`), `git add|commit|status|diff|log|show`, `ls`,
  `cat`, `head`, `tail`, `grep`, `wc`, `pwd`, `sed -n`. The built-in rules below narrow them.
- **deny**: `git push|remote|fetch|pull|clone|config|clean`, `git reset --hard`, `gh`, `curl`,
  `wget`, `ssh`, `scp`, `rsync`, `sudo`, package installs (`pip`, `npm`, `npx`, `yarn`, `pnpm`,
  `cargo`, `go`, `gem`, `bundle`, `apt`, `brew`) and `rm -r`, `rm -rf`.
- **deny, built in**: any path (argument, `--opt=path`, redirect target, env value) outside the
  worktree, except `/dev/null`. A `grep` pattern (the first non-option word, or each `-e` /
  `--regexp` value) is not a path. It is still checked when it holds an unquoted, unescaped `*`,
  `?`, `[` or `{` (`grep /etc/*` is denied, `grep "/etc/*" notes.txt` is not), or when the command
  has `-f`, an option the policy does not know, or `-e` after a non-option word. Quoted and escaped
  ones are checked too when the simple command does not start with `grep` (an env prefix), or the
  line has a shell expansion that can hide a path (below). They are checked too when the line holds
  both an unquoted `*`, `?`, `[` or `{`, which could expand into an option, and a carriage return or
  a quoted or escaped `<`, `>`, `;`, `|` or `&` (also inside a pattern). A redirect alone does not
  have them checked: `grep "/etc/[x]" notes.txt > out.txt` is allowed (the target is still a
  path). Redirects are read as bash reads them; a form another shell reads differently never leaves
  a line allowed (below).
- **env prefix** (RV-69): leading `NAME=value` words and `env NAME=value` are stripped, so
  `RAVDO_JOBS=4 .ravdo/ravdo check` matches `.ravdo/ravdo`. Some variables that change what runs
  (`PATH`, `LD_*`, `GIT_*`, `HOME`, `SHELL`, `PYTHONPATH`, `NODE_OPTIONS`, ...) escalate on a line
  no deny rule matches, and never soften one that does: `GIT_DIR=x git push` is denied, so `--once`
  is refused for it (RV-286). Every other name falls under the trusted-variable rule below.
- **escalate, built in**: `$(...)`, backticks, `${...}`, heredocs, subshells, background `&`,
  unbalanced quotes, `git -C ...` and other git global options, `env` options. A line with a
  substitution and a denied command is denied instead (next).
- **deny, built in**: a line with `$(` or a backtick that holds a command which a deny rule or
  the outside-the-worktree rule matches (RV-312), in a substitution, nested ones included, or
  outside them: `cat a $(git push)` and `git push origin $(date)` are denied, so `--once` is
  refused for them. No answer overrides a deny, so a substitution counts only when bash runs it:
  not in single quotes, after a backslash or in a comment (`` git commit -m 'never `git push`' ``
  escalates). Each line is split like a command line of its own; one the policy cannot split (a
  subshell, `&`) escalates, as does `<(git push)`. A command with `<<` other than `<<<` anywhere
  is not read this way, because a heredoc body can be literal text: read it before answering
  `--once`. Neither the prompt's description nor a single line of a longer command is read this
  way.
- **escalate, built in**: a line that would otherwise be allowed but holds a shell expansion that
  can hide a path: `$VAR`, `$1`, `$'...'` and `$"..."` (also `$VAR` inside double quotes), an
  unquoted brace list or sequence (`{a,b}`, `{a..c}`), or an unquoted `~` after `=` or `:`. Single
  quotes and a backslash keep the text literal. A deny still denies, including a leading `~/...`
  or a visible outside path.
- **escalate, built in**: a line that would otherwise be allowed but holds an unquoted glob that
  can match `..`: a path component that starts with `.` or `..` followed at once by `*`, `?` or `[`
  (`.?/x`, `.[.]/x`, `.*`), wherever it sits. The dot counts even when quoted (`\.?`); a quoted
  glob (`'.*'`) is literal. `.git*` and `*/x` are not affected. Three hidden-file forms that cannot
  match `..` are not affected either: a component that starts with `.??`, `..?` or `.[!.]`
  (`ls .??*`, `ls ..?*`, `ls .[!.]*`), when nothing in its word is quoted or escaped. `..*` and
  `.[^.]*` still escalate. A deny still denies.
- **escalate, built in**: a `grep` whose unchecked pattern, read as a file, is outside the
  worktree (or a path, when the worktree is unknown), beside a glob that can become an option: one
  with an unquoted `*`, `?` or `[` first in its word or after a leading `-` (`*`, `?e`, `*.txt`,
  `-e*`). A file named `-e` turns `grep /etc/passwd *` into a read of that file. Not affected:
  other patterns (`grep TODO *`), a glob after other literal text (`src/*.py`), a long option with
  a literal `=` (`--include=*.py`) and quoted globs. The check is looser than bash: where the glob
  stands in the command, even after `--`, is not judged. A deny still denies.
- **escalate, built in**: `ravdo changelog`, under any allow rule, because `changelog accept`
  (with or without `--file`) pins an edit of a
  [released changelog section](checks.md#accepting-a-reviewed-correction), which takes a review. It
  concerns a command whose first word is `ravdo` or a path ending in `/ravdo` (`.ravdo/ravdo`,
  `./.ravdo/ravdo`) and whose next word is `changelog`, or holds an unquoted `*`, `?`, `[` or `{`
  that a file name could turn into it (`chan*log`). Every `changelog` command escalates, `--help`
  too. After reviewing the section, answer `--once`. The shipped Claude worker settings list
  `.ravdo/ravdo changelog` and `./.ravdo/ravdo changelog` under `ask`, so Claude Code prompts
  although `.ravdo/ravdo` is allowed. That match is on the command's text and can miss other
  spellings; a worker launched before this change keeps its old settings. Neither rule stops an
  edit of `.ravdo-changelog.json` itself: review that file's diff before merging
  (`worker finish` [stops until you say so](delegation.md#integration)). A deny still
  denies.
- **escalate, built in**: any `sed` command, under any allow rule, whose options or script are not
  on this list, because a script can run a command (`e`, `s///e`) or read or write a file (`r`,
  `R`, `w`, `W`, `s///w`), and `-i` rewrites files. Options: `-n`, `-E`, `-r`, `-s`, `-u`, `-z`,
  `-e`, `--expression`, `--quiet`, `--silent`, `--regexp-extended`, `--separate`,
  `--null-data`, `--unbuffered`, `--posix`, `--debug` and `--`; one after the script or a file name
  escalates, because `POSIXLY_CORRECT` or a comment can hide it from `sed`. A script is
  `;`-separated commands `p`, `P`, `l`, `=`, `d`, `n`, `N`, `q` or `Q`, with no argument, each after
  at most two addresses (a line number, `$`, `first~step` or `/regex/` with `I` or `M`; the second
  may also be `+N` or `~N`) and an optional `!`. So `s`, `{}`, `y`, a custom regex delimiter
  (`\%x%`) and a script word with an unquoted `*`, `?`, `[` or `{` escalate, even when harmless.
  The policy ends a regex at its first unescaped `/`. GNU `sed` also keeps a `/` inside `[...]`
  in the regex, so some harmless scripts with one escalate. A script that starts with `/` is still
  denied as an outside path. A glob among the file names falls under the next rule. A deny still
  denies.
- **escalate, built in**: a glob that can become an option of the command, under any allow rule,
  because a file or folder name then chooses what the command does: with `sed -n p *` a file named
  `-e1e id` runs `id`, and with `grep x */x` or `git diff */x` a folder named `--file=..` or
  `--output=..` reads or writes `../x`. It concerns an unquoted `*`, `?` or `[` that comes first in
  its word or after a leading `-`. Such a word (`*`, `*.txt`, `-e*`; not a long option with a
  literal `=`) escalates, except for `cat`, `head`, `ls`, `pwd`, `tail` and `grep`. When the glob
  is in the first path component and a `/` follows (`*/x`, `*/`, `--output=*/x`; a literal `=`
  changes nothing here), the word escalates for `grep` too. So `ls *`, `cat */x` and `grep TODO *`
  stay allowed (`grep` has the pattern rule above), while `git add *`, `wc -l *` and
  `grep -r TODO */` need `--once`. Starting the word with literal text (`./*`, `src/*.py`) avoids
  this rule. The check is looser than the commands: where the word stands, even after `--`, is not
  judged, and a configured rule such as `python3 scripts/*` is narrowed too. zsh's globs count as
  well (the zsh glob rule below). A deny still denies.
- **escalate, built in**: a path attached to a short option that can be outside the worktree, under
  any allow rule (`grep -f/etc/passwd`, `git commit -F../x`, in a cluster `grep -rf/x`). It concerns
  a word that starts with one `-`. Apart from the commit message below, the policy does not judge
  which options take a value, so the value may start after the option character, after any letter
  or digit that follows, or after any later punctuation except `.`, `/` and `~` (`-Wl,/x`,
  `-Wl,-rpath,../x`), also behind the letters of an option there (`-Wl,-L/x`), and is checked like
  any path (inside the worktree and `/dev/null` pass). Some
  harmless words escalate too (`git diff -B50%/70%`). A
  `grep -e` pattern that the policy reads as a pattern (above), a `sed -e` script and a
  `git commit` message attached to `-m` are not affected: only the letters without a value (`q`,
  `s`, `a`, `i`, `o`, `z`, `h`) may come before that `m`, so `-madd/remove` and `-am/x` stay
  allowed, while `-F/etc/x`, `-um/x` and `-tm/x` do not. The message in the next word (`-m "/api
  returns 404"`, `-am /x`, `--message /x`) and in `--message=/x` is text too, and the
  outside-worktree rule does not read it as a path. That holds only while every option before it is
  a letter without a value, another message (`--message=a`) or a long option known to take none
  (`--all`, `--quiet`, `--signoff`, `--no-signoff`, `--allow-empty`, `--allow-empty-message`,
  `--status`, `--no-status`, `--include`, `--only`, `--reset-author`, `--verify`,
  `--post-rewrite`, `--no-post-rewrite`, `--no-verbose`, `--no-gpg-sign`, `--no-edit`, the
  dry-run forms): `-F -m /x` and `--author -m /x` keep the `/x` a path. A message that holds a
  glob, or a separate one that starts with `-`, is judged as before, and so is a shortened name
  such as `--mes /x`. The check is looser than the
  commands: a `/` after letters or digits reads as an absolute path, so `grep -fsub/patterns` and
  `git log -S/api` need `--once`. A relative value can be a separate word instead
  (`-f sub/patterns`). A deny still denies.
- **escalate, built in**: a long option or a word with no dash that holds a path outside the
  worktree after punctuation, under any allow rule (`--p=a,/etc/x`, `--rpath,../x`, `@/etc/x`,
  `out=/etc/x`, `file:///etc/x`). The punctuation is that of the short options above, also before a
  further short option (`--p=@-L/etc/x`), except that a space does not count and that a `/` right
  after `)`, `]`, `}`, `*`, `?` or `_` ends a folder name (`app/[id]/page.tsx`, `__tests__/x`).
  git's `@~1` and `^~2` are no home folder. `cat`, `head`, `ls`, `pwd`, `tail` and `sed` take
  such words literally and are not affected; nor are a `grep` pattern and a `git commit` message
  that are read as such (above). Some harmless words escalate too: `git show :/fix`, a URL, or a
  quoted title with `(/api)` passed to `.ravdo/ravdo`. A path after a space (`'--cmd=rm /x'`) is
  not judged. A deny still denies.
- **grep is ugrep in a Claude Code shell**: there `grep` is a function that runs the ugrep inside
  Claude Code (`-G --ignore-files --hidden -I`, GNU grep for any `-z`/`-Z`/`--null`/`--config`
  option). Every grep option the policy reads was probed against it
  (`tests/test_approvals_ugrep.py`, skipped without ugrep): none takes a word the policy leaves as
  a pattern or file. Differences that only lose or reorder output are not judged: `-r` on one file
  prints its name, `.gitignore` and binary files are skipped, results are in another order, and
  ugrep rejects the abbreviations (`--coun`) that GNU grep accepts (escalated anyway). Not probed:
  zsh and other ugrep versions than 7.4.2 and 7.8.4.
- **escalate, built in**: a typed option of `git add`, `commit`, `status`, `diff`, `log` or
  `show`, under any allow rule, that lets the command write a file, rewrite history, run a
  program or skip hooks:

  | Command | Long options | Short letters, also in a cluster |
  | --- | --- | --- |
  | `add` | `--force` (adds ignored files), `--edit`, `--interactive`, `--patch` | `f`, `e`, `i`, `p` (`-fv`, `-Ae`) |
  | `commit` | `--amend`, `--edit`, `--reedit-message`, `--template`, `--fixup` with an `amend:` or `reword:` value, `--interactive`, `--patch`, `--gpg-sign`, `--trailer`, `--verbose`, `--no-verify` (skips the `pre-commit` and `commit-msg` hooks) | `e`, `c`, `t`, `p`, `S`, `v`, `n` (`-aS`, `-an`) |
  | `status` | `--verbose` (shows a diff through a configured text conversion program, as `commit --verbose` can) | `v` (`-sv`) |
  | `diff`, `log`, `show` | `--output`, `--ext-diff`, `--textconv`, `--submodule=diff`, `--show-signature`, `--remerge-diff`, `--diff-merges=remerge` (also `r`), `--alternate-refs`; for `log` and `show` also a `%G` format (`--format=%G?`) | none |

  Any start of a long name counts (`--amen`, `--outpu=x`, `--f`), because git takes an unambiguous
  one for `add`, `commit` and `status` (git 2.47 rejected each one tried for the three others);
  `--text` is its own option and stays allowed, as do `--no-...` forms other than `--no-verify`.
  For that one, git 2.47 takes `--no-veri` and `--no-verif` too; the shorter starts (`--no-v`,
  `--no`, `--n`), which git rejects as ambiguous, escalate as well. `-n` is `--no-verify` only for
  `commit`: `git add -n` (a dry run) and `git log -n 3` stay allowed. In a short word of `add`,
  `commit` or `status`, the letters are read until one takes the rest of the word as its value
  (`-m`, `-F`, `-C`, `-u`, and `-M` of `status`: `-mfix` and `-am x` stay allowed) or is no letter
  or digit; a letter the policy does not know escalates too. The check is looser than git: it also
  reads a word after `--` and one that is another option's value, so `git commit -m --amend`
  escalates, and so do forms that show no diff (`git status -sv`, `git commit -v -m x`).
  `--output-indicator-new=x`, `--submodule=log`, `--fixup=HEAD`, `-C HEAD` and `--verify` stay
  allowed. So do options that only ask `log` to show or search a diff (`-p`, `-S`, `-G`), although
  they run a configured text conversion program, as plain `git diff` does.
  Only typed options are judged, besides the editor rule below: configuration, attributes and
  hooks can still run programs on an allowed line (`git diff` runs a configured diff or text
  conversion program by default). This rule sees only lines a worker prompts
  for. The shipped Claude worker settings allow these git commands but list the long options above
  (and their short prefixes, as `--am`) under `ask`, which beats `allow`, so
  `git commit -m x --amend` prompts, as does `git status --verbose`. The short letters of `add`,
  `commit` and `status` prompt too, as the first word after the command or a later one, alone or
  after one flag letter (`-e`, `-n`, `-v`, `-ae`, `-an`, `-Af`, `-sv`), so `git commit -ae -m x`,
  `git add -f x` and `git status -v` prompt while `git add src/a-f.py` and `git status -sb` do not.
  After two flag letters, `add` and `status` still prompt (`-nvf`, `-sbv`), and `commit` prompts
  on any word that starts with two of `-q`, `-s`, `-a`, `-i`, `-o`, `-z`, whatever follows: that
  holds `-aie`, and also `git commit -qam x` and `-asm x`, which `worker approve` allows. `-h`
  is not counted among the two letters, since git then only prints the usage. A word with such a
  letter after a space and dash inside a message (`-m "a -e b"`) prompts too. Claude Code applies
  these rules to each command of a line, without a quoted heredoc body,
  so `git commit -m x; cat <<'EOF'` with `-p` in the body does not prompt. On some lines it matches
  the whole string instead, and `*` then runs on into later commands: with `${HOME}`, `$'a'` or a
  `{ true; }` group, `git commit -m x; echo ${HOME}; echo -p` prompts. A rule cannot prevent that;
  run git as its own call. In `default` mode a redirect to a file (`cat > f <<'EOF'`) prompts by
  itself, whatever the rules. Seen headless in Claude Code 2.1.353 on Linux. Not listed, so such
  a line may run unprompted: an `add` or `status` cluster with three or more flag letters before
  the risky one (`-nvAf`, `-sbzv`), an option whose name the shell builds (`--a""mend`,
  `$=''--amend`), a `%G` format and `--submodule=diff`.
  Exactly `git commit`, `git commit -a` and `git commit --all`, which open the editor, prompt too.
  A worker launched before this change keeps its old settings. Since RV-340 the Codex rules
  forbid `git add`, `git commit`, `rebase` and `merge` and allow nothing: a Codex worker does
  not commit, so the hook-skipping and editor cases below do not arise for it (the earlier
  `--no-verify` prompt rule, RV-303, and the allow rules are gone). Newly launched Codex workers
  get the rules; already launched workers keep their copy and their allow rules, so relaunch
  them or tighten the copy by hand.
- **escalate, built in**: a `git commit` that can open the editor, under any allow rule
  (`git commit`, `-a`, `--squash=HEAD`, `-m x --no-message`, `-z --no-null`), also to conclude a
  merge: it runs the configured editor, or `vi`, where a worker can hang. Allowed are the forms
  that give a message or start no editor: `-m`, `-F`, `-C` (also attached, or after flags without
  a value, as `-am x`), `--message`, `--file`, `--reuse-message`, `--fixup`, `--no-edit`,
  `--dry-run`, `--short`, `--porcelain`, `--long`, `--null`, `-z`, `--help` and `-h`. The check is
  stricter than git about them: a long name counts only in full (`--mes=x` escalates), nothing
  after `--` counts, nor does the value of `--author`, `--date`, `--cleanup`,
  `--pathspec-from-file` or `--squash`, and a `--no-` form that can take one back, or any start of
  it (`--no-mes`), escalates wherever it stands. A line that was not allowed keeps its verdict and
  reason. As above, only lines a worker prompts for are seen. The shipped Claude settings prompt
  only for the three exact lines above: a rule cannot say "no `-m`", so other such lines (`-q`, `-s`,
  `--squash=HEAD`, a path) may run unprompted. The Codex rules forbid `git commit` whole (RV-340), so no
  form reaches the editor. (The one Claude Code shell checked had
  `GIT_EDITOR=true`, so no editor opened there; the policy does not rely on that.)
- **escalate, built in**: a line that would otherwise be allowed but sets a variable, or a value,
  that is not trusted, with or without `env` and under any allow rule. Trusted are only:

  | Variable | Trusted values |
  | --- | --- |
  | `RAVDO_JOBS` | digits, or empty: a project's command may expand it unquoted |
  | `UV_CACHE_DIR` | any, judged as a path like every value |

  After `env`, an unquoted glob in the value escalates (`env UV_CACHE_DIR=* ...`), because the
  shell can replace the word with file names.

  Another name can choose a program, a configuration file or options, for the allowed command or
  for one it starts: `VISUAL=./x git commit` runs `./x` as the editor, `XDG_CONFIG_HOME=cfg git
  diff` reads a git configuration that can name a diff program, `RAVDO_ROOT=other .ravdo/ravdo test`
  runs another folder's test command and `PYTHONUSERBASE=ub .ravdo/ravdo test` runs Python code
  under `ub`. No list of such names is complete, so harmless ones (`LC_ALL=C grep x f`,
  `TZ=UTC git log`) need `--once` too, with no opt-out. Without `env`, a word whose name or `=` is
  quoted or escaped (`'RAVDO_JOBS=1' ls`, `RAVDO_JOBS\=1 ls`) also escalates: the shell runs it as
  a command. Only the line is judged: variables already set in the worker's shell are not, nor is
  the content of the cache `UV_CACHE_DIR` names, from which uv can run code. This rule sees only
  lines a worker prompts for. A deny still denies, and no line is newly denied.
- **escalate, built in**: a line that would be allowed with a comment's words but not without them.
  bash passes nothing from a `#` that starts a word, so with the rule `python3 *`, `python3 #x`
  runs `python3` alone and escalates, and `git commit # -m x` opens the editor. The line is judged
  both ways and must be allowed both ways, because a shell may read the `#` as a word:
  `git status # check` stays allowed. `a#x`, `''#x`, `\#x` and `'#x'` are ordinary words. The
  comment's words are still judged: they can still deny or escalate a line. A quote that the
  comment leaves open (`git status # don't`) is closed for this judgment, since a shell reading
  the `#` as a word rejects the line. It stays open, and the line escalates, when the line holds a
  `!` (interactive zsh history expansion), ends in a backslash, or holds `$(`, `${`, `<<` or a
  backtick.
- **escalate, built in**: a line that would otherwise be allowed but may hold a named redirect: an
  unquoted `{...}` that starts a word and touches `<` or `>` (`{v}>out`, `{a[0]}<in`). bash takes
  it as the redirect's name and does not pass it to the command, so
  `grep -e {v}>out -e /etc/passwd` reads that file. The check is looser than bash (`{1}>out`
  escalates too, as does a harmless `ls {v}>out`). `'{v}'>out` passes an ordinary word; `{v} >out`
  does in bash but not in zsh (below). A deny still denies, but deny rules read `{v}` as a word:
  `git {v}>out push` escalates.
- **escalate, built in**: a line that would otherwise be allowed but holds an unquoted redirect
  form that dash, zsh or busybox sh reads differently from bash, because a worker's commands are not
  known to run in bash:

  | Form | Another shell | Instead |
  | --- | --- | --- |
  | `&>`, `&>>` | dash ends the command at `&`: `ls &>out curl` runs `curl` | `>out 2>&1` |
  | two or more digits touching `<` or `>` (`12>out`) | dash and zsh pass the number as a word; busybox sh drops one too large for bash (`2147483648>out`) | a one-digit descriptor |
  | `>!`, `>>!`, `>&!` | in zsh `!` is part of the operator, so what follows is the target | a space: `> !name` |
  | text right after `>&-` or `<&-`, also `>& -x` | zsh and busybox sh can read a file `-x` | a space after the `-` |
  | `<->`, `<1-9>` | zsh reads a glob of numbered file names | spaces: `<name >out` |
  | a target starting with `=` | zsh takes the path of that command: `>=ls` writes over it | `./=name` |
  | `{v} >out`: letters, digits or `_` in braces, then blanks and `<` or `>` | zsh still takes `{v}` as the redirect's name: `grep -e {v} >out -e /etc/passwd` reads that file | quotes: `'{v}' >out` |

  The check is looser than the shells: where the form stands is not judged, so `ls x>!y` escalates
  although only the target differs. This table covers redirects; the next rule covers `=name`, and
  other differences between the shells are not all judged. A deny still denies, read as bash reads
  the line.
- **escalate, built in**: a line that would otherwise be allowed but holds a word in which zsh may
  replace `=name` with the path of the command `name`, because a worker's commands are not known to
  run in bash: in zsh `cat =ls` reads the file of the command `ls`. It
  concerns an unquoted `=` with text after it:

  | Where the `=` is | Examples | zsh expands it |
  | --- | --- | --- |
  | first in a word (argument, command, `grep` pattern, redirect target), also after empty quotes | `=ls`, `=\ls`, `="ls"`, `""=ls`, `>''=ls` | by default |
  | after the `=` of an assignment, or a later `:` (even a quoted one) | `A==ls`, `A=x:=ls`, `A=x\:=ls` | by default |
  | the same places in any other word | `--src-prefix==ls`, `env A==ls`, `--src-prefix=x:=ls` | with `magicequalsubst` |
  | anywhere after `$^`, `$=` or `$~` in the word, quoted or not | `$^''=ls`, `"$="=ls` | by default, when they name nothing |

  Quote the `=` to pass it as text (`'=ls'`, `\=ls`). A lone `=`, `--src-prefix=ls` and `x:=ls` stay
  allowed. The check is looser than zsh: it also escalates `grep a==b notes.txt`, which zsh keeps
  without that option, and `=""`. Other uses of `$^`, `$=` and `$~` fall under the two rules
  below. A deny still denies.
- **escalate, built in**: a line that would otherwise be allowed but that a zsh glob can turn into
  an option or an outside path, because a worker's commands are not known to run in bash, or in zsh
  without `extendedglob`. With that option `sed -n p ^x` expands to every name but `x`, so a file
  named `-e1e id` runs `id`.

  | Where | What zsh does | Escalates |
  | --- | --- | --- |
  | `^` first in a word, or after a leading `-` (`^x`, `^main`, `-^x`) | matches any other name | as an option glob (above) |
  | `#` after a first character, with more text (`a#-*`, `.#-x`, `'a'#-*`) | that character may occur no times | as an option glob |
  | a long option with `^`, `#` or `~` before its `=`, or `#` right after it (`--x=#*`, `--x~y=*`) | can match plain `--x` | as an option glob |
  | those starts before the first `/` (`^s/x`, `a#-x/y`) | a folder `--file=..` gives `--file=../x` | as an option glob before `/`, `grep` too |
  | a glob after `$^`, `$=` or `$~` (`$=''*`), also without `extendedglob` | drops them, so the glob can come first | as an option glob |
  | `~` after other text in a word with `*`, `?`, `[`, `^` or `#` (`../x~/../name*`) | can pass only what precedes `~`: `../x` | any command, redirects too, when that part is outside the worktree |
  | a `grep` pattern with `^` or `#` (`grep /etc/^x f`) | expands it to file names | when, read as a path, it is outside the worktree |
  | a `sed` script, or the word after `ravdo`, with `^` or `#` | replaces it with file names | as in the `sed` and `changelog` rules |
  | `env NAME=#...` | the `=` may occur no times, giving `env` another word | always |

  Quote the word (`'^main'`) or, for a path, start it with literal text (`./^x`, `src/^x`). A `~`
  alone is no glob, and a literal first character that stays cannot start an option, so `HEAD~1`,
  `HEAD^`, `HEAD~2..HEAD^`, `HEAD^:x`, `x#`, `--grep=^fix` and `grep ^foo notes.txt` stay allowed.
  zsh can still replace `HEAD^` with names in the worktree that start with `HEAD` (a redirect
  target falls under the next rule). Parenthesized forms (`(#i)x`) and `<->` already escalate. The
  check is looser than zsh: `git log -S#x` and `git commit -m C#sharp` escalate. A deny still
  denies, and no line is newly denied.
- **escalate, built in**: a line that would otherwise be allowed but redirects output (`>`, `>>`,
  `>&`, `&>`, `&>>`, also after a descriptor) to a glob, under any allow rule: zsh, unlike bash,
  writes to every file that matches, so `cat notes.txt >*` overwrites each file the `*` matches. It
  concerns a target with an unquoted `*`, `?`, `[`, `{` or `^`, or a `#` after its first character
  (`^` and `#` are globs with `extendedglob`). Name one file instead or, after `>` and `>>`, quote
  the character (`>'*'`). Not affected: input redirects, which only read (`cat <*`), and a `~`
  alone (`>a~b`). The check is looser than zsh: a lone match and `>x{y}` escalate too. A deny still
  denies, and no line is newly denied.
- **escalate, built in**: a line that would otherwise be allowed but quotes or escapes any part of
  a `>&` target, under any allow rule: bash takes `>&word` as `&>word` and expands the already
  unquoted word a second time. So `cat a >&'$''(cmd)'` runs `cmd`, as `<(...)` or backticks there
  do, and `$HOME`, `~`, a glob or a backslash in it can name another file. An unquoted target reads
  the same both times, so the other rules judge it (`>&2`, `2>&1`, `>&-`, `>&out.txt`). The check
  is looser than bash: the text is not judged (`>&'out.txt'` escalates; write `>'out.txt' 2>&1`),
  nor the descriptor, although bash 5.2 expands twice only for `>&` and `1>&`, not `2>&`, `<&`,
  `&>` or `>`. A `$(...)` or backtick pair inside such a target is read as a command line of its
  own, and a deny rule or the outside-the-worktree rule that matches it denies the whole line
  (RV-300): `>&'$''(git push)'` is denied, so `--once` is refused for it. The check is looser than
  bash there too: any `$(` text counts, whatever the descriptor. One the policy does not deny stays
  escalated (`>&'$''(echo ran)'`: read it before answering `--once`), as does one it cannot read
  (an unbalanced quote). Substitutions elsewhere in the line are judged as above. A deny still
  denies.
  Live probe (RV-299, 2026-12-20, Claude Code 2.1.353, Codex 0.177.3, bash 5.2): with the shipped
  Claude settings, `git log >&'$''(echo ran)'` (also `1>&`, and the backslash form) is held and
  never runs, under `--permission-mode default` and `acceptEdits`, because Claude Code refuses a
  redirect target with a `$`; no `ask` rule is needed. With the shipped Codex rules in a
  `workspace-write` sandbox (`on-request`) the same line runs unprompted and `echo ran` executes,
  so a forbidden command inside the target runs there too (`git log >&'$''(git merge --help)'`).
  `worker approve` never sees it, because Codex never prompts.
  **Accepted risk (RV-310, human 2026-12-21): no Codex rule can see inside a redirect target.**
  Rule patterns are whole literal words, and Codex judges a script with a redirect as the one
  command `bash -lc "<script>"`
  ([Codex rules](https://learn.chatgpt.com/docs/agent-configuration/rules)), so no `git` or `gh`
  rule applies to anything in it. A `prompt` rule on `bash -lc` does stop the line, but it does
  not read the script: probed (Codex 0.177.3), it also stopped `git status --short 2>&1`,
  `echo "$HOME" >/dev/null` and a heredoc, which run unprompted without it. It is not shipped.
  The remaining guard is the `workspace-write` sandbox. In a linked worktree, checked with
  `codex sandbox` (Linux), it refused network access, a write beside the worktree and a write to
  the git directory. It allowed writes in the worktree and in `/tmp`, so it does not undo damage
  there, and it is not a limit on what a script reads.
  **Answered (RV-330, decided in RV-340, 2026-12-21).** `git push 2>&1` and
  `.ravdo/ravdo changelog accept 1.0.0 2>&1` run unprompted under the shipped Codex rules, and
  that is now the intended behavior, not a hole: the rules allow nothing, so a line that matches
  none runs inside the sandbox. The push cannot reach the network or the git directory. The
  changelog accept writes its record in the worktree, where `worker finish` stops on a changed
  `.ravdo-changelog.json` and the coordinator reads the diff first. The `forbidden` rules cover
  the split commands as defense in depth, not as the boundary. What the rules cover: a command
  Codex splits into words (`git push`, `gh pr list`), nothing inside a script.
- **escalate, built in**: a line that would otherwise be allowed but holds a `$` form that zsh
  expands or drops and bash keeps as text, because a worker's commands are not known to run in
  bash:

  | After the `$` | Examples | What zsh does |
  | --- | --- | --- |
  | `=`, `^`, `~` | `$=HOME/x`, `"$~HOME/x"`, `$=''--amend` | expands the parameter named next; with no name, drops both characters, so what follows can come first |
  | `+` | `$+HOME` | before a name, passes `1` or `0` for set or unset |
  | a character outside ASCII | `$` and a combining mark, then `/etc/passwd` | in a UTF-8 locale, can read it as the name of an unset parameter and drop it, leaving `/etc/passwd` |

  It concerns any word (command, argument, pattern, `sed` script, assignment, redirect target),
  unquoted or inside double quotes, also at the end of a word: zsh passes `sed -n "$="` an empty
  script. To pass the text as it is, use single quotes (`sed -n '$=' notes.txt`) or escape the `$`
  (`\$=`). The check is looser than zsh: a `$+` before no name and any character outside ASCII
  escalate, although zsh keeps some of them. A deny still denies, and no line is newly denied.

The guidance sent with a refusal names the command (or, when none was parsed, calls it an
unrecognized prompt) and the reason, and tells the worker to stay in the worktree, use
`.ravdo/ravdo` and local git, and put the need under Follow-ups in its handoff.
Invalid `[worker.approvals]` values fail `worker approve` and are reported once by `worker watch`.

## Prompt shapes

Parsed from the last numbered `Yes`/`No` options block when at most three lines follow it (an older
prompt higher up is never answered). Box-drawing borders are ignored.

| Shape | Recognized by | Keys |
| --- | --- | --- |
| Claude | `Bash command` header; command between the `╌` rules, description above them (`Tip:` lines ignored), or without rules command on the next line, description below. Several lines between the rules are never allowed | option number; to refuse, `esc` when the `No` option shows it, else its number |
| Codex | `$ <command>` line, only blank lines before the options, and the live prompt's `Reason:` line | the `(y)`, `(p)` hotkeys; `esc` to refuse |
| trust | "Do you trust ..." text | none: never answered |

The policy judges the command line. Claude's description line is also scanned and a deny rule match
on it denies the prompt. A prompt of another kind is escalated with its question. Unrecognized panes
are reported, never answered.

A `Bash command` header names the command only when the live question is "Do you want to proceed?"
and no earlier option, unindented `●` output or new prompt frame follows the header.

A Codex `$` line names the command only when nothing but blank lines separates it from the options,
so an old one further up names nothing. A command shown on several lines is therefore not parsed:
the prompt escalates as unrecognized, even when a deny rule would match, and only `--deny` can
answer it from here.

The Codex `Reason:` line is the nearest one above that `$` line. There is none when another `$`
line, a "Would you like to ..." question, an earlier option, unindented `●` output or a new prompt
frame comes first, so an older block's reason is neither shown nor judged.

## BLOCKED event

`worker watch` reads the pane when a stretch of BLOCKED begins and appends the verdict:

```
BLOCKED: needs approval: deny git push origin feat/rv-1-demo (rule: git push); run: .ravdo/ravdo worker approve rv1
BLOCKED: needs approval: escalate python3 scripts/regen.py --all; run: .ravdo/ravdo worker approve rv1
```

With `auto = true` an allow or deny verdict is answered by the watch (`-> answered once (key 1)`);
escalations never are. When the pane cannot be read or parsed the line is the plain
`BLOCKED: needs approval`. The notifier receives the same line.

## Launcher verbs

Pane access uses two optional [launcher](worker-launchers.md) verbs, listed in `capabilities` only
when supported. The bundled Herdr launcher supports both (`herdr agent read|send-keys|prompt`). A
launcher without them makes `worker approve` fail naming the missing verb; watch keeps the plain line.

- `read` takes `{worker}` and returns `{text}`, the visible pane.
- `answer` takes `{worker, key, message?}`, presses `key` (a character or `esc`) and then submits
  `message` to the worker, and returns `{sent: true}`. The Herdr launcher first waits up to 5s for
  the worker to leave blocked; if it does not, the message is not sent and the verb fails.

## Known limitations

These rules are convenience, not the worker boundary (ADR-0008 in the ravdo repository). A sandboxed
Claude worker never prompts, so they matter for Codex and for `[worker] sandbox = "off"`.

- Denied commands inside a heredoc body, a process substitution, a background or subshell line, or
  beside a `${...}` escalate instead of being denied.
- Allowed today although they can do more than the rule intends: `wc --files0-from`, a path after a
  space inside a quoted long option, and some `!` history expansions in interactive zsh.
- The shipped Claude settings do not prompt for a risky `git add` or `git status` letter that follows
  three or more flag letters.
