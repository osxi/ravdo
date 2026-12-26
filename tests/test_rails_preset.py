"""PRE-003: the Rails preset installs into a Rails-shaped fixture; its helper detects tools."""

import shutil
import subprocess
import tomllib

import support
from ravdo import presets
from test_preset_setup import SetupCase

HELPER = support.REPO / "framework" / "presets" / "rails" / "rails-tool"
TOOL = "sh .ravdo/presets/rails/rails-tool"
SYSTEM = "spec/system/**/*_spec.rb"
CATEGORIES = {"FE", "BE", "API", "DB", "UX", "OPS", "EN", "HU"}


class RailsPresetTest(SetupCase):
    def test_detected_fixture_installs_with_helper_commands(self):
        target = self.box.base / "rails"
        shutil.copytree(support.REPO / "tests" / "fixtures" / "presets" / "rails", target)
        done = self.install_ok(target, "--yes", "--allow-dirty")
        text = (target / "ravdo.toml").read_text()
        data = tomllib.loads(text)
        self.assertIn("# Preset: rails", text)
        self.assertNotIn("no preset for stack", done.stderr)
        self.assertEqual(
            data["commands"],
            {
                "setup": f"{TOOL} setup",
                "format": f"{TOOL} format",
                "lint": f"{TOOL} lint",
                "test": f"{TOOL} test",
                "test_full": f"{TOOL} test-full",
                "run": "bin/dev",
            },
        )
        self.assertEqual(set(data["board"]["roadmap_categories"]), CATEGORIES)
        self.assertTrue((target / ".ravdo" / "presets" / "rails" / "rails-tool").is_file())
        agents = (target / "AGENTS.md").read_text()
        self.assertIn("bin/rails db:prepare", agents)
        self.assertIn("playwright screenshot", agents)

    def test_check_runs_lint_and_tests_through_the_helper(self):
        target = self.project("check", fixture="rails")
        self.stub("bundle")
        done = self.box.ravdo(target, "check", "--jobs", "2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("All checks passed.", done.stdout)
        logs = target / "reports" / "check"
        self.assertIn("stub-bundle exec rubocop", (logs / "lint.log").read_text())
        self.assertIn("stub-bundle exec rails test", (logs / "test.log").read_text())

    @support.slow
    def test_check_scans_the_stock_kamal_sample_and_accepts_its_git_remote(self):
        # `rails new` writes this sample with a bare GitHub SSH remote prefix.
        stock = ".kamal/hooks/pre-deploy.sample"
        line = 'url.start_with?("git@github.com:")\n'
        target = self.box.base / "kamal"
        shutil.copytree(support.REPO / "tests" / "fixtures" / "presets" / "rails", target)
        (target / stock).parent.mkdir(parents=True)
        (target / stock).write_text(line)
        self.install_ok(target, "--yes", "--allow-dirty")
        data = tomllib.loads((target / "ravdo.toml").read_text())
        self.assertEqual(data.get("privacy", {}).get("skip_prefixes", []), [])
        self.stub("bundle")
        done = self.box.ravdo(target, "check", "--jobs", "2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        (target / stock).write_text(line + "someone@corp.test\n")  # privacy-ok
        done = self.box.ravdo(target, "check", "--jobs", "2")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(f"{stock}:2: possible email", done.stdout)

    def test_check_runs_rspec_when_the_project_has_it(self):
        target = self.project("spec", fixture="rails", files={".rspec": "--require spec_helper\n"})
        self.stub("bundle")
        done = self.box.ravdo(target, "check", "--jobs", "2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        log = (target / "reports" / "check" / "test.log").read_text()
        self.assertIn("stub-bundle exec rspec", log)
        self.assertNotIn("rails test", log)

    def test_only_test_full_runs_the_system_tests(self):
        target = self.project("full", fixture="rails")
        self.stub("bundle")
        for args, call in (
            (("test",), "stub-bundle exec rails test"),
            (("test", "--full"), "stub-bundle exec rails test:all"),
        ):
            with self.subTest(args=args):
                done = self.box.ravdo(target, *args)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertEqual(done.stdout.strip(), call)

    def test_only_test_full_runs_the_rspec_system_specs(self):
        target = self.project("rspec-full", fixture="rails", files={".rspec": ""})
        (target / "spec" / "system").mkdir(parents=True)
        (target / "spec" / "system" / "b_spec.rb").write_text("")
        self.stub("bundle")
        for args, call in (
            (("test",), f"stub-bundle exec rspec --exclude-pattern {SYSTEM}"),
            (("test", "--full"), "stub-bundle exec rspec"),
        ):
            with self.subTest(args=args):
                done = self.box.ravdo(target, *args)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertEqual(done.stdout.strip(), call)

    @support.slow
    def test_doctor_warns_when_an_rspec_project_has_no_test_full(self):
        target = self.project("doctor", fixture="rails", files={".rspec": ""})
        toml = target / "ravdo.toml"
        installed = toml.read_text()
        fast = f'test = "{TOOL} test"\n'
        full = f'test_full = "{TOOL} test-full"\n'
        self.assertIn(fast, installed)
        self.assertIn(full, installed)
        warning = "missing commands.test_full: "

        def doctor(text):
            toml.write_text(text)
            return self.box.ravdo(target, "doctor", "--offline")

        complete = doctor(installed)
        self.assertNotIn(warning, complete.stdout)
        for case, line in (("absent", ""), ("empty", 'test_full = ""\n')):
            with self.subTest(warns=case):
                done = doctor(installed.replace(full, line))
                self.assertEqual(done.returncode, complete.returncode, done.stdout)
                self.assertIn(warning, done.stdout)
                self.assertIn(f"add under [commands]: {full}", done.stdout)
        without = installed.replace(full, "")
        for case, command in (("custom", "bin/ci"), ("test-full", f"{TOOL} test-full")):
            with self.subTest(silent=case):
                done = doctor(without.replace(fast, f'test = "{command}"\n'))
                self.assertNotIn(warning, done.stdout)
        with self.subTest(silent="no rspec"):
            (target / ".rspec").unlink()
            self.assertNotIn(warning, doctor(without).stdout)

    @support.slow
    def test_a_failing_test_command_fails_check(self):
        target = self.project("red", fixture="rails")
        self.stub("bundle", code=1)
        done = self.box.ravdo(target, "check", "--jobs", "2")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def frozen_stub(self):
        """A bundle stand-in that also prints the BUNDLE_FROZEN it was given."""
        self.stub("bundle")
        (self.box.base / "stub-bin" / "bundle").write_text(
            '#!/bin/sh\necho "frozen=${BUNDLE_FROZEN-unset} stub-bundle $*"\n'
        )
        self.box.env.pop("BUNDLE_FROZEN", None)

    def test_setup_without_a_lockfile_is_a_plain_bundle_install(self):
        target = self.project("setup", fixture="rails")
        self.assertEqual(self.configured(target), f"{TOOL} setup")
        self.frozen_stub()
        self.assertEqual(self.setup_output(target), "frozen=unset stub-bundle install")

    def test_setup_with_a_lockfile_is_a_frozen_bundle_install(self):
        target = self.project("locked", fixture="rails", files={"Gemfile.lock": ""})
        self.frozen_stub()
        self.assertEqual(self.setup_output(target), "frozen=true stub-bundle install")
        self.assertEqual(
            self.setup_output(target, "--jobs=2"), "frozen=true stub-bundle install --jobs=2"
        )

    def test_preset_states_the_database_and_screenshot_rules(self):
        rules = presets.load("rails").rules()
        for phrase in ("db/schema.rb", "bin/rails db:prepare", "playwright screenshot"):
            self.assertIn(phrase, rules)


class RailsToolTest(SetupCase):
    def run_helper(self, files, word, *args):
        root = support.mkdtemp(prefix="ravdo-rails-tool-")
        for name, body in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(body)
        env = {"PATH": "/usr/bin:/bin", "RAILS_TOOL_DRY": "1"}
        return subprocess.run(
            ["sh", str(HELPER), word, *args], cwd=root, env=env, capture_output=True, text=True
        )

    def dry(self, files, word, *args):
        out = self.run_helper({"Gemfile": "", **files}, word, *args)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout.strip()

    def test_setup_is_frozen_only_with_a_lockfile(self):
        self.assertEqual(self.dry({}, "setup"), "bundle install")
        # bin/bundle is not a stub the helper prefers: setup runs Bundler from PATH.
        self.assertEqual(
            self.dry({"bin/bundle": ""}, "setup", "--jobs=2"), "bundle install --jobs=2"
        )
        self.assertEqual(
            self.dry({"Gemfile.lock": ""}, "setup"), "env BUNDLE_FROZEN=true bundle install"
        )

    def test_minitest_is_the_default(self):
        self.assertEqual(self.dry({}, "test"), "bundle exec rails test")
        self.assertEqual(self.dry({"bin/rails": ""}, "test"), "bin/rails test")
        files = {"bin/rails": "", "test/test_helper.rb": ""}
        self.assertEqual(self.dry(files, "test"), "bin/rails test")

    def test_minitest_full_runs_test_all(self):
        self.assertEqual(self.dry({}, "test-full"), "bundle exec rails test:all")
        self.assertEqual(self.dry({"bin/rails": ""}, "test-full"), "bin/rails test:all")

    def test_each_rspec_marker_picks_rspec(self):
        lock = "GEM\n  specs:\n    rspec-rails (8.0.0)\n"
        for files in ({".rspec": ""}, {"spec/rails_helper.rb": ""}, {"Gemfile.lock": lock}):
            for word in ("test", "test-full"):
                with self.subTest(files=list(files), word=word):
                    with_rails = {"bin/rails": "", **files}
                    self.assertEqual(self.dry(with_rails, word), "bundle exec rspec")
                    with_binstub = {"bin/rspec": "", **with_rails}
                    self.assertEqual(self.dry(with_binstub, word), "bin/rspec")

    def test_rspec_wins_over_a_test_directory(self):
        files = {"test/test_helper.rb": "", "spec/rails_helper.rb": ""}
        self.assertEqual(self.dry(files, "test"), "bundle exec rspec")

    def test_fast_rspec_leaves_out_system_specs(self):
        files = {".rspec": "", "spec/models/a_spec.rb": "", "spec/system/b_spec.rb": ""}
        flag = f"--exclude-pattern {SYSTEM}"
        self.assertEqual(self.dry(files, "test"), f"bundle exec rspec {flag}")
        self.assertEqual(self.dry({"bin/rspec": "", **files}, "test"), f"bin/rspec {flag}")
        self.assertEqual(self.dry(files, "test-full"), "bundle exec rspec")
        for args in (("spec/models",), ("--seed", "1")):
            with self.subTest(args=args):
                self.assertEqual(
                    self.dry(files, "test", *args), f"bundle exec rspec {flag} {' '.join(args)}"
                )

    def test_a_named_system_spec_path_still_runs(self):
        files = {".rspec": "", "spec/models/a_spec.rb": "", "spec/system/b_spec.rb": ""}
        for path in ("spec/system", "./spec/system/", "spec/system/b_spec.rb:3"):
            with self.subTest(path=path):
                self.assertEqual(self.dry(files, "test", path), f"bundle exec rspec {path}")

    def test_with_only_system_specs_the_fast_test_says_so_and_still_runs_rspec(self):
        files = {"Gemfile": "", ".rspec": "", "spec/system/admin/b_spec.rb": ""}
        note = "no specs outside spec/system"
        out = self.run_helper(files, "test")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), f"bundle exec rspec --exclude-pattern {SYSTEM}")
        self.assertIn(note, out.stderr)
        self.assertNotIn(note, self.run_helper(files, "test-full").stderr)
        unit = {**files, "spec/models/a_spec.rb": ""}
        self.assertNotIn(note, self.run_helper(unit, "test").stderr)

    def test_other_names_do_not_pick_rspec(self):
        lock = "GEM\n  specs:\n    rspec-mocks (3.13.0)\n      rspec-rails-extras (1.0)\n"
        files = {"spec/javascript/app_spec.js": "", "Gemfile.lock": lock}
        self.assertEqual(self.dry(files, "test"), "bundle exec rails test")

    def test_extra_arguments_reach_the_tool(self):
        self.assertEqual(
            self.dry({"bin/rails": ""}, "test", "test/models"), "bin/rails test test/models"
        )
        self.assertEqual(self.dry({"bin/rubocop": ""}, "format", "app"), "bin/rubocop -a app")
        self.assertEqual(
            self.dry({"bin/rails": ""}, "test-full", "--seed=1"), "bin/rails test:all --seed=1"
        )

    def test_rubocop_comes_from_the_binstub_else_bundle(self):
        self.assertEqual(self.dry({"bin/rubocop": ""}, "lint"), "bin/rubocop")
        self.assertEqual(self.dry({".rubocop.yml": ""}, "lint"), "bundle exec rubocop")
        self.assertEqual(self.dry({".rubocop.yml": ""}, "format"), "bundle exec rubocop -a")
        lock = "GEM\n  specs:\n    rubocop (1.80.0)\n"
        self.assertEqual(self.dry({"Gemfile.lock": lock}, "lint"), "bundle exec rubocop")

    def test_without_rubocop_lint_and_format_are_skipped_with_a_message(self):
        for word in ("lint", "format"):
            out = self.run_helper({"Gemfile": ""}, word)
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertEqual(out.stdout, "")
            self.assertIn(f"rails-tool: rubocop not configured; {word} skipped", out.stderr)

    def test_without_a_gemfile_the_helper_fails(self):
        out = self.run_helper({}, "test")
        self.assertEqual(out.returncode, 2)
        self.assertIn("rails-tool: no Gemfile", out.stderr)

    def test_unknown_command_prints_usage(self):
        out = self.run_helper({"Gemfile": ""}, "deploy")
        self.assertEqual(out.returncode, 2)
        self.assertIn("usage: rails-tool setup|test|test-full|lint|format|doctor", out.stderr)
