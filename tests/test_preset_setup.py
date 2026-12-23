"""RV-120: bundled presets offer a default [commands].setup that `ravdo setup` runs.

Projects are copies of one install per preset and fixture. Most tests run the configured command
as `ravdo setup` would, without starting ravdo first (RV-350).
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tomllib
import unittest
import zipfile

import support
from test_install import InstallTestCase

PIP_INSTALL = "-m pip --require-virtualenv install -r requirements-dev.txt"
# A requirements file that asks for nothing, so a real pip run needs no network.
NOTHING = "# no requirements\n"
# Stands in for cargo in a workspace member whose root is one folder up, with a stale root
# Cargo.lock: fetch --locked fails, a plain fetch rewrites it.
MEMBER_CARGO = """#!/bin/sh
if [ "$1" = locate-project ]; then
	[ "$*" = "locate-project --workspace --message-format plain" ] || exit 2
	echo "$(dirname "$PWD")/Cargo.toml"
	exit 0
fi
echo "stub-cargo $*"
case " $* " in *" --locked "*) exit 101 ;; esac
echo rewritten >../Cargo.lock
"""


def pyproject(name, *deps):
    """A synthetic project that depends on local folders only, so uv needs no network."""
    wanted = ", ".join(f'"{dep}"' for dep in deps)
    sources = "".join(f'{dep} = {{ path = "{dep}", package = false }}\n' for dep in deps)
    return (
        f'[project]\nname = "{name}"\nversion = "0.1.0"\nrequires-python = ">=3.11"\n'
        f"dependencies = [{wanted}]\n[tool.uv.sources]\n{sources}"
    )


class SetupCase(InstallTestCase):
    def project(self, name, *flags, fixture=None, files=None):
        """An installed project: a copy of a stack fixture, or an empty fresh directory."""
        target = self.box.base / name
        if fixture:
            flags = (*flags, "--yes", "--allow-dirty")
        # Not warmed: few of these tests start ravdo, and compiling each template costs more.
        self.install_copy(target, *flags, fixture=fixture, warm=False)
        for rel, text in (files or {}).items():
            (target / rel).write_text(text)
        return target

    def configured(self, target):
        return tomllib.loads((target / "ravdo.toml").read_text())["commands"].get("setup")

    def stub(self, *tools, code=0):
        """Put stand-ins that print their call first on PATH."""
        folder = self.box.base / "stub-bin"
        folder.mkdir(exist_ok=True)
        for tool in tools:
            (folder / tool).write_text(f'#!/bin/sh\necho "stub-{tool} $*"\nexit {code}\n')
            (folder / tool).chmod(0o755)
        self.box.env["PATH"] = f"{folder}:{self.box.env['PATH']}"

    def uv_project(self, name):
        """A Python preset project locked by the real uv, offline: (folder, lockfile bytes)."""
        target = self.project(name, "--preset", "python")
        (target / "pyproject.toml").write_text(pyproject("demo"))
        return target, self.uv_lock(target)

    def uv_workspace(self):
        """A preset project that is a uv workspace member: (member, root, root lockfile bytes)."""
        member = self.project("ws/demo", "--preset", "python")
        root = member.parent
        workspace = '[tool.uv.workspace]\nmembers = ["demo"]\n'
        (root / "pyproject.toml").write_text(pyproject("root") + workspace)
        (member / "pyproject.toml").write_text(pyproject("demo"))
        return member, root, self.uv_lock(root)

    def uv_lock(self, target):
        """Lock the project in `target` with the real uv, offline: the lockfile bytes."""
        self.uv_offline()
        subprocess.run(
            ["uv", "lock"], cwd=target, env=self.box.env, check=True, capture_output=True
        )
        return (target / "uv.lock").read_bytes()

    def uv_offline(self):
        """Keep the real uv off the network and inside the test's folders."""
        scratch = self.box.base / "uv-tmp"  # uv leaves lock files in TMPDIR
        scratch.mkdir()
        self.box.env.update(
            TMPDIR=str(scratch),
            UV_CACHE_DIR=str(self.box.base / "uv-cache"),
            UV_OFFLINE="1",
            UV_PYTHON=sys._base_executable,
            UV_PYTHON_DOWNLOADS="never",
        )

    def make_stale(self, target):
        """Add a dependency to the manifest that the lockfile does not know."""
        (target / "dep").mkdir()
        (target / "dep" / "pyproject.toml").write_text(pyproject("dep"))
        (target / "pyproject.toml").write_text(pyproject("demo", "dep"))

    def setup_run(self, target, *args):
        return self.run_configured(target, "setup", *args)

    def setup_output(self, target, *args):
        done = self.setup_run(target, *args)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout.strip()


class PythonSetupTest(SetupCase):
    COMMAND = "sh .ravdo/presets/python/python-tool setup"

    def test_uv_project_syncs_with_the_lockfile_locked(self):
        target = self.project("uv", fixture="python", files={"uv.lock": ""})
        self.assertEqual(self.configured(target), self.COMMAND)
        self.stub("uv")
        self.assertEqual(self.setup_output(target), "stub-uv sync --locked")
        self.assertEqual(self.setup_output(target, "--offline"), "stub-uv sync --locked --offline")

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_fails_on_a_stale_lockfile_and_leaves_it_unchanged(self):
        target, lock = self.uv_project("stale")
        self.setup_output(target)  # a lockfile that matches installs
        self.assertEqual((target / "uv.lock").read_bytes(), lock)

        self.make_stale(target)
        done = self.setup_run(target)
        self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("`--locked`", done.stderr)
        self.assertEqual((target / "uv.lock").read_bytes(), lock)

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_in_a_member_fails_on_a_stale_root_lockfile_and_leaves_it_unchanged(self):
        member, root, lock = self.uv_workspace()
        self.setup_output(member)  # a lockfile that matches installs
        self.assertEqual((root / "uv.lock").read_bytes(), lock)

        self.make_stale(member)
        done = self.box.ravdo(member, "setup")
        self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("`--locked`", done.stderr)
        self.assertEqual((root / "uv.lock").read_bytes(), lock)
        self.assertFalse((member / "uv.lock").exists())

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_outside_the_members_still_installs_requirements(self):
        member, root, _ = self.uv_workspace()
        # Without a pyproject.toml, uv itself would answer with the workspace above.
        plain = self.project("ws/plain", "--preset", "python")
        outsider = self.project("ws/outsider", "--preset", "python")
        (outsider / "pyproject.toml").write_text(pyproject("outsider"))
        tool_only = self.project("ws/toolonly", "--preset", "python")
        (tool_only / "pyproject.toml").write_text("[tool.ruff]\n")
        self.box.env["PYTHON_TOOL_DRY"] = "1"
        for target in (plain, outsider, tool_only):
            with self.subTest(target.name):
                (target / "requirements-dev.txt").write_text(NOTHING)
                self.assertEqual(self.setup_output(target), f"python3 {PIP_INSTALL}")

    def test_requirements_dev_is_installed_into_a_virtual_environment_only(self):
        target = self.project("req", fixture="python", files={"requirements-dev.txt": NOTHING})
        self.box.env["PYTHON_TOOL_DRY"] = "1"
        self.assertEqual(self.setup_output(target), f"python3 {PIP_INSTALL}")

    def test_fresh_project_with_nothing_to_install_says_so_and_succeeds(self):
        target = self.project("fresh", "--preset", "python")
        done = self.box.ravdo(target, "setup")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("no uv.lock or requirements-dev.txt; setup skipped", done.stderr)

    def setup_without_uv(self, target, **stubs):
        """Run the wrapper with a PATH that holds grep and the given stubs, so no uv."""
        tools = self.box.base / "only-bin"
        tools.mkdir()
        (tools / "grep").symlink_to(shutil.which("grep"))
        for tool, script in stubs.items():
            (tools / tool).write_text(f"#!/bin/sh\n{script}\n")
            (tools / tool).chmod(0o755)
        return subprocess.run(
            [shutil.which("sh"), ".ravdo/presets/python/python-tool", "setup"],
            cwd=target,
            env={"PATH": str(tools)},
            capture_output=True,
            text=True,
        )

    def test_uv_lock_without_uv_installs_requirements_and_says_the_lock_was_not_used(self):
        files = {"uv.lock": "synthetic\n", "requirements-dev.txt": NOTHING}
        target = self.project("pipfallback", "--preset", "python", files=files)
        done = self.setup_without_uv(target, python3='echo "stub-python3 $*"')
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.strip(), f"stub-python3 {PIP_INSTALL}")
        self.assertIn("uv.lock was not used", done.stderr)
        self.assertEqual((target / "uv.lock").read_text(), "synthetic\n")

    def test_requirements_without_uv_lock_does_not_mention_it(self):
        target = self.project(
            "piponly", "--preset", "python", files={"requirements-dev.txt": NOTHING}
        )
        done = self.setup_without_uv(target, python3='echo "stub-python3 $*"')
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertNotIn("uv.lock", done.stderr)

    def test_uv_lock_without_uv_or_requirements_fails_clearly(self):
        target = self.project("nouv", "--preset", "python", files={"uv.lock": ""})
        done = self.setup_without_uv(target)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("uv.lock found but uv is not on PATH", done.stderr)

    def base_python(self, folder):
        """PATH entry whose python3 is the interpreter behind any virtual environment."""
        folder.mkdir()
        (folder / "python3").symlink_to(os.path.realpath(sys._base_executable))
        self.box.env["PATH"] = f"{folder}:{self.box.env['PATH']}"

    @unittest.skipUnless(importlib.util.find_spec("pip"), "pip is not available")
    def test_real_pip_refuses_outside_a_virtual_environment(self):
        target = self.project(
            "system", "--preset", "python", files={"requirements-dev.txt": NOTHING}
        )
        self.base_python(self.box.base / "base-bin")
        done = self.setup_run(target)
        self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("virtualenv", (done.stdout + done.stderr).lower())

    @support.slow
    @unittest.skipUnless(importlib.util.find_spec("ensurepip"), "venv cannot install pip")
    def test_real_pip_installs_in_a_virtual_environment(self):
        target = self.project("venv", "--preset", "python", files={"requirements-dev.txt": NOTHING})
        venv = self.box.base / "venv-env"
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
        self.box.env["PATH"] = f"{venv / 'bin'}:{self.box.env['PATH']}"
        self.setup_output(target)

    def pyproject_only(self, name, manifest):
        target = self.project(name, "--preset", "python", files={"pyproject.toml": manifest})
        self.box.env["PYTHON_TOOL_DRY"] = "1"
        return target

    def test_pyproject_dev_group_and_dev_extra_are_installed_with_the_runtime_dependencies(self):
        manifest = """\
[project]
name = "demo"
version = "0.1.0"
dependencies = ["runtime"]
[project.optional-dependencies]
dev = ["Demo[docs]", "extra"]
docs = ["pages"]
[dependency-groups]
dev = ["group", {include-group = "Lint.Tools"}]
lint-tools = ["linter>=1; python_version >= '3'"]
unused = ["other"]
[tool.uv]
dev-dependencies = ["legacy", "group", "Demo[docs]"]
"""
        target = self.pyproject_only("declared", manifest)
        self.assertEqual(
            self.setup_output(target, "--quiet"),
            "python3 -m pip --require-virtualenv install runtime pages extra group "
            "linter>=1; python_version >= '3' legacy --quiet",
        )

    def test_pyproject_with_only_uv_legacy_dev_dependencies_is_installed(self):
        for index, key in enumerate(
            ("dev-dependencies", '"dev-dependencies"', "'dev-dependencies'")
        ):
            with self.subTest(key):
                manifest = (
                    '[project]\nname = "demo"\ndependencies = ["runtime"]\n'
                    f'[tool.uv]\n{key} = ["legacy>=1"]\n'
                )
                target = self.pyproject_only(f"legacy{index}", manifest)
                self.assertEqual(
                    self.setup_output(target, "--quiet"),
                    "python3 -m pip --require-virtualenv install runtime legacy>=1 --quiet",
                )

    def test_pyproject_without_dev_dependencies_is_skipped(self):
        for name, manifest in (
            ("none", '[project]\nname = "demo"\ndependencies = ["runtime"]\n'),
            ("others", '[dependency-groups]\ndocs = ["pages"]\n'),
            ("empty", "[dependency-groups]\ndev = []\n"),
            ("empty-legacy", "[tool.uv]\ndev-dependencies = []\n"),
        ):
            with self.subTest(name):
                done = self.setup_run(self.pyproject_only(name, manifest))
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertEqual(done.stdout, "")
                self.assertIn("setup skipped", done.stderr)

    def test_requirements_dev_outranks_pyproject(self):
        target = self.pyproject_only("both", '[dependency-groups]\ndev = ["group"]\n')
        (target / "requirements-dev.txt").write_text(NOTHING)
        self.assertEqual(self.setup_output(target), f"python3 {PIP_INSTALL}")

    def test_dependencies_pip_would_resolve_wrongly_fail_clearly(self):
        for name, manifest, message in (
            (
                "legacy-source",
                '[tool.uv]\ndev-dependencies = ["local-tool"]\n'
                '[tool.uv.sources]\nlocal_tool = { path = "tool" }\n',
                "local_tool",
            ),
            (
                "source",
                '[dependency-groups]\ndev = ["local-tool"]\n'
                '[tool.uv.sources]\nlocal_tool = { path = "tool" }\n',
                "local_tool",
            ),
            ("missing", '[dependency-groups]\ndev = [{include-group = "gone"}]\n', "gone"),
            ("cycle", '[dependency-groups]\ndev = [{include-group = "dev"}]\n', "includes itself"),
        ):
            with self.subTest(name):
                done = self.setup_run(self.pyproject_only(name, manifest))
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn(message, done.stderr)
                self.assertNotIn("Traceback", done.stderr)

    def test_pyproject_with_only_other_extras_does_not_start_the_helper(self):
        manifest = '[project.optional-dependencies]\ndocs = ["pages"]\n'
        target = self.project("docsonly", "--preset", "python", files={"pyproject.toml": manifest})
        done = self.setup_without_uv(target, python3="exit 99")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("setup skipped", done.stderr)

    def test_a_malformed_pyproject_fails_without_a_traceback(self):
        target = self.pyproject_only("broken", "[dependency-groups]\ndev = [\n")
        done = self.setup_run(target)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("pyproject.toml", done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def wheel(self, folder, name):
        """A synthetic empty wheel, so a real pip installs without a network."""
        info = f"{name}-1.0.dist-info"
        with zipfile.ZipFile(folder / f"{name}-1.0-py3-none-any.whl", "w") as out:
            out.writestr(f"{info}/METADATA", f"Metadata-Version: 2.1\nName: {name}\nVersion: 1.0\n")
            out.writestr(f"{info}/WHEEL", "Wheel-Version: 1.0\nTag: py3-none-any\n")
            out.writestr(f"{info}/RECORD", "")

    @support.slow
    @unittest.skipUnless(importlib.util.find_spec("ensurepip"), "venv cannot install pip")
    def test_real_pip_installs_pyproject_dev_dependencies_in_a_virtual_environment(self):
        manifest = (
            '[project.optional-dependencies]\ndev = ["fromextra"]\n'
            '[dependency-groups]\ndev = ["fromgroup"]\n'
        )
        target = self.project("real", "--preset", "python", files={"pyproject.toml": manifest})
        wheels = self.box.base / "wheels"
        wheels.mkdir()
        for name in ("fromextra", "fromgroup"):
            self.wheel(wheels, name)
        venv = self.box.base / "venv-env"
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
        self.box.env.update(
            PATH=f"{venv / 'bin'}:{self.box.env['PATH']}",
            PIP_NO_INDEX="1",
            PIP_FIND_LINKS=str(wheels),
        )
        self.setup_output(target)
        listed = subprocess.run(
            [venv / "bin" / "python", "-m", "pip", "freeze"], capture_output=True, text=True
        ).stdout
        self.assertIn("fromextra==1.0", listed)
        self.assertIn("fromgroup==1.0", listed)

    @support.slow
    @unittest.skipUnless(importlib.util.find_spec("ensurepip"), "venv cannot install pip")
    def test_real_pip_installs_uv_legacy_dev_dependencies_in_a_virtual_environment(self):
        manifest = (
            '[project]\nname = "demo"\nversion = "0.1.0"\ndependencies = ["fromruntime"]\n'
            '[tool.uv]\ndev-dependencies = ["fromlegacy"]\n'
        )
        target = self.project("legacy", "--preset", "python", files={"pyproject.toml": manifest})
        wheels = self.box.base / "wheels"
        wheels.mkdir()
        for name in ("fromruntime", "fromlegacy"):
            self.wheel(wheels, name)
        venv = self.box.base / "venv-env"
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
        self.box.env.update(
            PATH=f"{venv / 'bin'}:{self.box.env['PATH']}",
            PIP_NO_INDEX="1",
            PIP_FIND_LINKS=str(wheels),
        )
        self.setup_output(target)
        listed = subprocess.run(
            [venv / "bin" / "python", "-m", "pip", "freeze"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.split()
        self.assertEqual(listed, ["fromlegacy==1.0", "fromruntime==1.0"])

    def uv_venv(self):
        """A virtual environment made by the real uv (so without pip), first on PATH."""
        self.uv_offline()
        venv = self.box.base / "uv-venv"
        subprocess.run(["uv", "venv", str(venv)], env=self.box.env, check=True, capture_output=True)
        self.box.env["PATH"] = f"{venv / 'bin'}:{self.box.env['PATH']}"
        return venv

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_venv_without_pip_gets_the_pyproject_dev_dependencies(self):
        manifest = (
            '[project]\nname = "demo"\nversion = "0.1.0"\ndependencies = ["fromruntime"]\n'
            '[project.optional-dependencies]\ndev = ["fromextra"]\n'
            '[dependency-groups]\ndev = ["fromgroup"]\n'
            '[tool.uv]\ndev-dependencies = ["fromlegacy"]\n'
        )
        target = self.project("uvpip", "--preset", "python", files={"pyproject.toml": manifest})
        wheels = self.box.base / "wheels"
        wheels.mkdir()
        for name in ("fromruntime", "fromextra", "fromgroup", "fromlegacy"):
            self.wheel(wheels, name)
        venv = self.uv_venv()
        self.setup_output(target, "--no-index", "--find-links", str(wheels))
        listed = subprocess.run(
            ["uv", "pip", "freeze", "--python", str(venv / "bin" / "python")],
            env=self.box.env,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.split()
        self.assertEqual(
            listed, ["fromextra==1.0", "fromgroup==1.0", "fromlegacy==1.0", "fromruntime==1.0"]
        )

    def src_project(self, name, manifest):
        """A src-layout project whose test imports its package, which imports a runtime stub."""
        target = self.project(name, "--preset", "python", files={"pyproject.toml": manifest})
        (target / "src" / "demo").mkdir(parents=True)
        (target / "src" / "demo" / "__init__.py").write_text("VALUE = 1\n")
        (target / "test_demo.py").write_text(
            "import unittest\n\nimport demo\n\n\n"
            "class DemoTest(unittest.TestCase):\n"
            "    def test_value(self):\n"
            "        self.assertEqual(demo.VALUE, 1)\n"
        )
        return target

    def assert_tests_pass(self, target):
        done = self.box.ravdo(target, "test")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("Ran 1 test", done.stdout + done.stderr)

    @support.slow
    @unittest.skipUnless(importlib.util.find_spec("ensurepip"), "venv cannot install pip")
    def test_real_pip_setup_makes_a_src_layout_package_importable(self):
        project = '[project]\nname = "demo"\nversion = "0.1.0"\n'
        target = self.src_project("srcpip", project + '[dependency-groups]\ndev = ["fromgroup"]\n')
        wheels = self.box.base / "wheels"
        wheels.mkdir()
        self.wheel(wheels, "fromgroup")
        venv = self.box.base / "venv-env"
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
        self.box.env.update(
            PATH=f"{venv / 'bin'}:{self.box.env['PATH']}",
            PIP_NO_INDEX="1",
            PIP_FIND_LINKS=str(wheels),
        )
        self.setup_output(target)
        self.setup_output(target)  # a second run changes nothing
        self.assert_tests_pass(target)
        self.assertEqual(len(list(venv.glob("lib/*/site-packages/_ravdo_src_*.pth"))), 1)

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_venv_src_layout_without_dev_dependencies_is_importable(self):
        for name, dependencies in (("srcbare", ""), ("srcruntime", '"fromruntime"')):
            with self.subTest(name):
                manifest = f'[project]\nname = "demo"\ndependencies = [{dependencies}]\n'
                target = self.src_project(name, manifest)
                if dependencies:
                    (target / "src" / "demo" / "__init__.py").write_text(
                        'import importlib.metadata\n\nimportlib.metadata.version("fromruntime")\n'
                        "VALUE = 1\n"
                    )
                wheels = self.box.base / f"wheels-{name}"
                wheels.mkdir()
                self.wheel(wheels, "fromruntime")
                if not (self.box.base / "uv-venv").exists():
                    self.uv_venv()
                done = self.box.ravdo(target, "setup", "--no-index", "--find-links", str(wheels))
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertNotIn("setup skipped", done.stderr)
                self.assert_tests_pass(target)

    def test_src_layout_outside_a_virtual_environment_writes_nothing(self):
        target = self.src_project("srcsystem", '[project]\nname = "demo"\ndependencies = ["x"]\n')
        self.base_python(self.box.base / "base-bin")
        done = self.setup_run(target)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("activate a virtual environment", done.stderr)
        self.assertIn("setup skipped", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_src_without_python_code_does_not_start_the_helper(self):
        manifest = '[project]\nname = "demo"\n'
        target = self.project("rustsrc", "--preset", "python", files={"pyproject.toml": manifest})
        (target / "src").mkdir()
        (target / "src" / "lib.rs").write_text("")
        done = self.setup_without_uv(target, python3="exit 99")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("setup skipped", done.stderr)

    def test_src_layout_without_dev_dependencies_stays_skipped_before_python_3_11(self):
        target = self.src_project("srcold", '[project]\nname = "demo"\n')
        # The stand-in fails every call, as `import tomllib` does on an older Python.
        done = self.setup_without_uv(target, python3="exit 1")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("setup skipped", done.stderr)

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_a_venv_without_pip_or_uv_fails_clearly(self):
        manifest = '[dependency-groups]\ndev = ["group"]\n'
        target = self.project("nopip", "--preset", "python", files={"pyproject.toml": manifest})
        python3 = self.uv_venv() / "bin" / "python3"
        done = self.setup_without_uv(target, python3=f'exec "{python3}" "$@"')
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("no pip", done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_without_pip_outside_a_virtual_environment_uv_is_not_used(self):
        manifest = '[dependency-groups]\ndev = ["group"]\n'
        target = self.pyproject_only("system-nopip", manifest)
        # -S leaves site-packages out, so this base interpreter has no pip.
        base = os.path.realpath(sys._base_executable)
        folder = self.box.base / "nopip-bin"
        folder.mkdir()
        (folder / "python3").write_text(f'#!/bin/sh\nexec "{base}" -S "$@"\n')
        (folder / "python3").chmod(0o755)
        self.box.env["PATH"] = f"{folder}:{self.box.env['PATH']}"
        self.assertEqual(
            self.setup_output(target), "python3 -m pip --require-virtualenv install group"
        )

    def wheels(self, *names):
        folder = self.box.base / "req-wheels"
        folder.mkdir()
        for name in names:
            self.wheel(folder, name)
        return folder

    def pip_venv(self):
        """A virtual environment with pip, first on PATH."""
        venv = self.box.base / "pip-venv"
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
        self.box.env["PATH"] = f"{venv / 'bin'}:{self.box.env['PATH']}"
        return venv

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_venv_without_pip_gets_requirements_dev(self):
        target = self.project(
            "uvreq", "--preset", "python", files={"requirements-dev.txt": "fromfile\n"}
        )
        wheels = self.wheels("fromfile")
        venv = self.uv_venv()
        self.setup_output(target, "--no-index", "--find-links", str(wheels))
        listed = subprocess.run(
            ["uv", "pip", "freeze", "--python", str(venv / "bin" / "python")],
            env=self.box.env,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.split()
        self.assertEqual(listed, ["fromfile==1.0"])

    def requirements_src_project(self, name, manifest='[project]\nname = "demo"\n'):
        target = self.src_project(name, manifest)
        (target / "requirements-dev.txt").write_text("fromfile\n")
        return target

    @support.slow
    @unittest.skipUnless(importlib.util.find_spec("ensurepip"), "venv cannot install pip")
    def test_real_pip_requirements_setup_makes_a_src_layout_package_importable(self):
        target = self.requirements_src_project("reqsrcpip")
        wheels = self.wheels("fromfile")
        self.pip_venv()
        self.box.env.update(PIP_NO_INDEX="1", PIP_FIND_LINKS=str(wheels))
        self.setup_output(target)
        self.assert_tests_pass(target)

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_real_uv_venv_requirements_setup_makes_a_src_layout_package_importable(self):
        # A uv source does not concern the requirements file, so it does not fail setup.
        manifest = (
            '[project]\nname = "demo"\ndependencies = ["local"]\n'
            '[tool.uv.sources]\nlocal = { path = "local" }\n'
        )
        target = self.requirements_src_project("reqsrcuv", manifest)
        wheels = self.wheels("fromfile")
        self.uv_venv()
        self.setup_output(target, "--no-index", "--find-links", str(wheels))
        self.assert_tests_pass(target)

    @support.slow
    @unittest.skipUnless(importlib.util.find_spec("ensurepip"), "venv cannot install pip")
    def test_a_malformed_pyproject_does_not_stop_the_requirements_install(self):
        target = self.requirements_src_project("reqbroken", "[project\n")
        wheels = self.wheels("fromfile")
        venv = self.pip_venv()
        self.box.env.update(PIP_NO_INDEX="1", PIP_FIND_LINKS=str(wheels))
        done = self.box.ravdo(target, "setup")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("src/ is not importable", done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(len(list(venv.glob("lib/*/site-packages/fromfile-*"))), 1)

    def test_requirements_src_layout_outside_a_virtual_environment_is_not_linked(self):
        target = self.requirements_src_project("reqsystem")
        self.base_python(self.box.base / "base-bin")
        self.box.env["PYTHON_TOOL_DRY"] = "1"
        done = self.setup_run(target)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.strip(), f"python3 {PIP_INSTALL}")
        self.assertIn("activate a virtual environment", done.stderr)

    @support.slow
    @unittest.skipUnless(shutil.which("uv"), "uv is not available")
    def test_requirements_in_a_venv_without_pip_or_uv_fails_clearly(self):
        target = self.project(
            "reqnopip", "--preset", "python", files={"requirements-dev.txt": NOTHING}
        )
        python3 = self.uv_venv() / "bin" / "python3"
        done = self.setup_without_uv(target, python3=f'exec "{python3}" "$@"')
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("no pip", done.stderr)
        self.assertNotIn("Traceback", done.stderr)


class NodeSetupTest(SetupCase):
    def test_npm_ci_runs_for_the_fixture_lockfile(self):
        target = self.project("node", "--preset", "node", fixture="node")
        self.assertEqual(self.configured(target), "sh .ravdo/presets/node/node-tool setup")
        self.stub("npm")
        self.assertEqual(self.setup_output(target), "stub-npm ci")
        self.assertEqual(self.setup_output(target, "--no-audit"), "stub-npm ci --no-audit")

    def test_without_a_lockfile_npm_installs_plainly(self):
        target = self.project("nolock", "--preset", "node", files={"package.json": "{}"})
        self.stub("npm")
        self.assertEqual(self.setup_output(target), "stub-npm install")
        self.assertEqual(self.setup_output(target, "--no-audit"), "stub-npm install --no-audit")

    def test_the_lockfile_picks_the_package_manager(self):
        target = self.project("locks", "--preset", "node", files={"package.json": "{}"})
        self.stub("pnpm", "yarn", "bun")
        for lockfile, call in (
            ("package-lock.json", "npm ci"),
            ("bun.lockb", "bun install --frozen-lockfile"),
            ("bun.lock", "bun install --frozen-lockfile"),
            ("yarn.lock", "yarn install --frozen-lockfile"),
            ("pnpm-lock.yaml", "pnpm install --frozen-lockfile"),
        ):  # each lockfile outranks the ones before it
            (target / lockfile).write_text("")
            if lockfile == "package-lock.json":
                self.stub("npm")
            self.assertEqual(self.setup_output(target), f"stub-{call}", lockfile)

    def test_without_a_lockfile_the_package_manager_field_picks_the_tool(self):
        target = self.project("field", "--preset", "node", files={"package.json": "{}"})
        self.stub("npm", "pnpm", "yarn", "bun")
        for field, tool in (
            ("pnpm@9.0.0+sha512.0000", "pnpm"),
            ("yarn@4.9.2", "yarn"),
            ("bun@1.2.0", "bun"),
        ):
            with self.subTest(field):
                (target / "package.json").write_text(json.dumps({"packageManager": field}))
                call = f"stub-{tool} install"
                self.assertEqual(self.setup_output(target), call)
                self.assertEqual(self.setup_output(target, "--extra"), call + " --extra")

    def test_a_lockfile_outranks_the_package_manager_field(self):
        files = {"package.json": '{"packageManager": "pnpm@9.0.0"}', "package-lock.json": ""}
        target = self.project("outrank", "--preset", "node", files=files)
        self.stub("npm", "pnpm")
        self.assertEqual(self.setup_output(target), "stub-npm ci")

    def test_a_named_package_manager_that_is_missing_fails_clearly(self):
        target = self.project("notool", "--preset", "node", files={"package.json": "{}"})
        tools = self.box.base / "only-bin"
        tools.mkdir()
        (tools / "python3").symlink_to(sys.executable)
        (tools / "npm").write_text('#!/bin/sh\necho "stub-npm $*"\n')
        (tools / "npm").chmod(0o755)
        for tool in ("pnpm", "yarn", "bun"):
            with self.subTest(tool):
                field = json.dumps({"packageManager": f"{tool}@1.0.0"})
                (target / "package.json").write_text(field)
                done = subprocess.run(
                    [shutil.which("sh"), ".ravdo/presets/node/node-tool", "setup"],
                    cwd=target,
                    env={"PATH": str(tools)},
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertEqual(done.stdout, "")
                self.assertIn(f"packageManager names {tool}", done.stderr)
                self.assertIn("not on PATH", done.stderr)

    def test_a_setup_script_does_not_replace_the_install(self):
        scripts = '{"scripts": {"setup": "echo other"}}'
        target = self.project("script", "--preset", "node", files={"package.json": scripts})
        self.stub("npm")
        self.assertEqual(self.setup_output(target), "stub-npm install")

    def test_install_failure_is_passed_through(self):
        target = self.project("fails", "--preset", "node", fixture="node")
        self.stub("npm", code=7)
        self.assertEqual(self.box.ravdo(target, "setup").returncode, 7)

    def test_without_package_json_setup_fails_clearly(self):
        target = self.project("empty", "--preset", "node")
        done = self.box.ravdo(target, "setup")
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("node-tool: no package.json", done.stderr)


class RustGoSetupTest(SetupCase):
    def test_without_a_lockfile_cargo_fetches_plainly(self):
        target = self.project("rust", fixture="rust")
        self.assertEqual(self.configured(target), "sh .ravdo/presets/rust/rust-tool setup")
        self.stub("cargo")
        self.assertEqual(self.setup_output(target), "stub-cargo fetch")
        self.assertEqual(self.setup_output(target, "--quiet"), "stub-cargo fetch --quiet")

    def test_cargo_lock_is_fetched_locked(self):
        target = self.project("locked", fixture="rust", files={"Cargo.lock": ""})
        self.stub("cargo")
        self.assertEqual(self.setup_output(target), "stub-cargo fetch --locked")
        self.assertEqual(self.setup_output(target, "--quiet"), "stub-cargo fetch --locked --quiet")

    def cargo_member(self):
        """A preset project that is a Cargo workspace member, with the stand-in cargo."""
        member = self.project("cargo-ws/member", fixture="rust")
        self.stub("cargo")
        (self.box.base / "stub-bin" / "cargo").write_text(MEMBER_CARGO)
        return member

    def test_a_member_is_fetched_locked_and_leaves_a_stale_root_lock_unchanged(self):
        member = self.cargo_member()
        lock = member.parent / "Cargo.lock"
        lock.write_text("# synthetic stale lockfile\n")
        done = self.setup_run(member, "--quiet")
        self.assertEqual(lock.read_text(), "# synthetic stale lockfile\n")
        self.assertEqual(done.returncode, 101, done.stdout + done.stderr)
        self.assertEqual(done.stdout.strip(), "stub-cargo fetch --locked --quiet")

    def test_a_member_of_a_workspace_without_a_lockfile_fetches_plainly(self):
        member = self.cargo_member()
        self.assertEqual(self.setup_output(member), "stub-cargo fetch")

    def test_when_cargo_cannot_locate_the_workspace_it_fetches_plainly(self):
        # As with --manifest-path in a folder that has no Cargo.toml.
        target = self.project("nomanifest", "--preset", "rust")
        self.stub("cargo")
        (self.box.base / "stub-bin" / "cargo").write_text(
            '#!/bin/sh\n[ "$1" != locate-project ] || { echo no manifest >&2; exit 101; }\n'
            'echo "stub-cargo $*"\n'
        )
        done = self.setup_run(target, "--manifest-path", "sub/Cargo.toml")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.strip(), "stub-cargo fetch --manifest-path sub/Cargo.toml")
        self.assertNotIn("no manifest", done.stderr)

    def test_cargo_failure_is_passed_through(self):
        target = self.project("cargofails", fixture="rust", files={"Cargo.lock": ""})
        self.stub("cargo", code=101)
        self.assertEqual(self.box.ravdo(target, "setup").returncode, 101)

    def test_go_downloads_modules(self):
        target = self.project("go", fixture="go")
        self.stub("go")
        self.assertEqual(self.setup_output(target), "stub-go mod download")


class NoDefaultTest(SetupCase):
    def test_generic_and_godot_leave_setup_unset_and_setup_fails_clearly(self):
        for name in ("generic", "godot"):
            with self.subTest(name):
                target = self.project(name, "--preset", name)
                self.assertIsNone(self.configured(target))
                done = self.box.ravdo(target, "setup")
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn("no 'setup' command in ravdo.toml [commands]", done.stderr)
                self.assertNotIn("Traceback", done.stderr)
