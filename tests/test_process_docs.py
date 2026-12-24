"""Process docs stay in sync with ravdo.toml defaults and stay model-neutral."""

import re
import unittest

import support  # noqa: F401
from ravdo import config  # noqa: E402
from ravdo.telemetry import harvest  # noqa: E402

DOCS = support.REPO / "framework" / "docs" / "process"
NAMES = (
    "delegation.md",
    "worker-contract.md",
    "gates.md",
    "plugins.md",
    "licensing.md",
    "decisions.md",
    "integration.md",
    "wave.md",
    "lessons.md",
    "automation-audit.md",
)
KEY = re.compile(r"`(" + "|".join(config.DEFAULTS) + r")\.(?!toml)([a-z_]+)`")
MODEL_WORDS = re.compile(r"\b(opus|sonnet|haiku|gpt[-\d.a-z]*|claude|gemini|o[134]-\w+)\b", re.I)


def text(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


class ProcessDocsTest(unittest.TestCase):
    def test_decision_flow_is_wired_into_planning_and_handoffs(self):
        body = text("decisions.md")
        for phrase in (
            "time-boxed",
            "human accepts",
            "proposed",
            "acceptance",
            "follow-up",
            "before",
            "spike",
            "gates.md",
            "integration.md",
        ):
            self.assertIn(phrase, body)
        for name in ("worker-contract.md", "integration.md"):
            self.assertIn("CDR candidates", text(name))
        handoff = (DOCS.parent.parent / "templates/handoff.md").read_text()
        self.assertIn("## CDR candidates", handoff)
        self.assertIn("decisions.md", text("kickoff.md"))

    def test_kickoff_creates_research_notes_home(self):
        body = text("kickoff.md")
        self.assertIn("docs/research/", body)
        self.assertIn("docs/research/README.md", body)
        self.assertIn("research", body.lower())

    def test_records_and_decisions_cite_research_notes(self):
        for name in ("records.md", "decisions.md"):
            body = text(name)
            self.assertIn("docs/research/", body, name)
            self.assertRegex(body, r"cite[sd]?\b[^.]*research", name)

    def test_smoke_rule_stays_outside_check(self):
        body = text("integration.md")
        for phrase in (
            "## Smoke run",
            "`ravdo smoke`",
            "[commands] smoke",
            "timeout",
            "disposable",
            "never",
            "[check] jobs",
            "[check.extra]",
            "before a release",
        ):
            self.assertIn(phrase, body)

    def test_docs_exist(self):
        for name in NAMES:
            self.assertTrue((DOCS / name).is_file(), name)

    def test_mentioned_config_keys_exist_in_defaults(self):
        found = set()
        for name in NAMES:
            for section, key in KEY.findall(text(name)):
                found.add((section, key))
                self.assertIn(key, config.DEFAULTS[section], f"{name}: {section}.{key}")
        for needed in (
            ("models", "tiers"),
            ("models", "ask_first"),
            ("policy", "max_codex"),
            ("policy", "wait_on_limits"),
            ("policy", "approval_table"),
            ("policy", "codex_retry_cap"),
            ("policy", "codex_starts_per_hour"),
            ("gates", "debt_label"),
            ("gates", "threshold"),
        ):
            self.assertIn(needed, found)

    def test_licensing_doc_lists_the_default_allowlist(self):
        body = text("licensing.md")
        for lic in config.DEFAULTS["licensing"]["allowlist"]:
            self.assertIn(f"| {lic} |", body)

    def test_no_doc_names_a_specific_model(self):
        for name in NAMES:
            self.assertIsNone(MODEL_WORDS.search(text(name)), name)

    def test_contract_template_has_placeholders(self):
        body = text("worker-contract.md")
        for placeholder in ("{prefix}", "{check}", "{handoff}"):
            self.assertIn(placeholder, body)

    def test_contract_has_standing_rules(self):
        body = text("worker-contract.md")
        for phrase in (
            "Deviations",
            "pattern",
            "test --full",
            "check --jobs 4",
            "format",
            "budget",
            "acceptance criterion",
            "HANDOFF COMPLETE",
            "reports/",
            "never rebase, merge or amend",
            "Coordinator review:",
            "Review fixes",
            "not verified",
        ):
            self.assertIn(phrase, body)

    def test_delegation_says_a_codex_worker_leaves_the_commit_to_the_coordinator(self):
        body = " ".join(text("delegation.md").split())
        self.assertNotIn("a worker can commit", body)
        self.assertIn("a worker cannot commit, rebase, merge or amend", body)

    def test_delegation_has_parity_sections(self):
        body = text("delegation.md")
        for key in (
            "hotspots.files",
            "policy.max_codex",
            "policy.wait_on_limits",
            "policy.codex_retry_cap",
            "policy.codex_starts_per_hour",
        ):
            self.assertIn(f"`{key}`", body)
        for phrase in (
            "| Provider |",
            "Codex",
            "keep current model",
            "continue from where you left off",
            "BLOCKED",
            "READY",
            "HANDOFF COMPLETE",
            "Review fixes",
            "Context",
            "worker launch",
            "worker watch",
            "HERDR_WS",
            "AGENT_NAME",
            "agent_not_ready",
            "not a stable API",
        ):
            self.assertIn(phrase, body)

    def test_delegation_says_how_to_claim_after_launch(self):
        body = text("delegation.md")
        for phrase in (
            "after launch",
            "claim on",
            "task edit",
            "AGENT_NAME",
            "@<prefix><N>",
            "not flagged",
            "assignee",
        ):
            self.assertIn(phrase, body)

    def test_no_questions_are_asked_during_a_running_wave(self):
        delegation = text("delegation.md")
        self.assertIn("## Questions are asked up front", delegation)
        for phrase in ("Deviations", "safest choice", "BLOCKED", "unanswered"):
            self.assertIn(phrase, delegation)
        contract = text("worker-contract.md")
        self.assertIn("not ask questions", contract)
        self.assertIn("safest choice inside the scope", contract)
        self.assertIn("Ask no questions during a running wave", contract)

    def test_approval_tables_show_open_questions(self):
        for name in ("delegation.md", "wave.md"):
            self.assertIn("Open questions", text(name), name)
        template = (support.REPO / "framework" / "templates" / "task.md").read_text()
        self.assertIn("## Open questions", template)

    def test_automation_audit_classifies_every_step(self):
        rows = [
            [c.strip() for c in line.strip("|").split("|")]
            for line in text("automation-audit.md").splitlines()
            if line.startswith("|") and not line.startswith("| ---")
        ][1:]
        self.assertGreaterEqual(len(rows), 20)
        for step, status, why in rows:
            self.assertTrue(why, step)
            self.assertRegex(
                status,
                r"^(automated|to automate \((F\d+|RV-\d+)\)|intentionally manual)$",
                step,
            )
        text_ = text("automation-audit.md")
        for step in ("Push to a remote", "worker close", "Merge, format"):
            self.assertIn(step, text_)

    def test_wave_has_the_loop(self):
        body = text("wave.md")
        for phrase in (
            "ready",
            "disjoint",
            "| Tier | Model | Effort |",
            "wait for the go",
            "do not claim it first",
            "worker launch",
            "worker watch",
            "Review fixes",
            "integration.md",
            "one line",
            "policy.approval_table",
            "policy.max_workers",
            "hotspots.files",
        ):
            self.assertIn(phrase, body)

    def test_integration_has_the_order(self):
        body = text("integration.md")
        steps = (
            "merge --no-ff",
            "git diff --name-only --diff-filter=U",
            "keep main",
            "format",
            "check --full",
            "telemetry outcome",
            "check_full",
            "corrections",
            "escalated_to",
            "regression",
            "fresh start",
            "Done",
            "CIR",
            "acceptance criterion",
            "gates.debt_label",
            "telemetry harvest",
            "worktree",
            "push_after_integrate",
            "CI run",
        )
        for phrase in steps:
            self.assertIn(phrase, body)
        for early, late in (
            ("merge --no-ff", "check --full"),
            ("check --full", "merge --ff-only"),
            ("merge --ff-only", "telemetry harvest"),
            ("telemetry harvest", "push_after_integrate"),
        ):
            self.assertLess(body.index(early), body.index(late))
        self.assertIn("Exit the worker", body)

    def test_integration_accepted_values_match_telemetry(self):
        # RV-144: telemetry outcome (RV-82) is the source of truth; accepted is a bool signal.
        self.assertIs(harvest.SIGNALS["accepted"], bool)
        body = text("integration.md")
        start = body.index("`accepted`")
        end = body.index("`escalated_to`", start)
        step = body[start:end]
        self.assertIn("true or false", step)
        self.assertNotIn("first_pass", body)
        self.assertNotIn("after_rework", body)

    def test_integration_has_the_post_push_ci_step(self):
        body = text("integration.md")
        self.assertIn("## Post-push CI", body)
        for phrase in (
            "newest hosted CI run",
            "failure",
            "revert",
            "canceled",
            "superseded",
            "Docs-only",
            "backlog/",
        ):
            self.assertIn(phrase, body)

    def test_lessons_carry_the_merge_and_busy_machine_lessons(self):
        body = text("lessons.md")
        for phrase in (
            "share an allowlist file",
            "conflict on merge",
            "busiest stretch",
            "full check",
        ):
            self.assertIn(phrase, body)

    def test_preset_helper_files_convention_is_documented_and_used(self):
        body = (DOCS / "presets.md").read_text(encoding="utf-8")
        self.assertIn("## Helper files", body)
        for phrase in (
            "framework/presets/<name>/",
            "sh .ravdo/presets/<name>/<tool>",
            "Install copies all of",
        ):
            self.assertIn(phrase, body)
        # The Godot preset is the reference use: its helper sits where the doc says and its
        # commands call it the way the doc says.
        godot = (support.REPO / "framework" / "presets" / "godot.toml").read_text(encoding="utf-8")
        self.assertTrue((support.REPO / "framework" / "presets" / "godot" / "godot-tool").is_file())
        self.assertIn('"sh .ravdo/presets/godot/godot-tool test"', godot)

    def test_lessons_cover_the_generic_rules(self):
        body = text("lessons.md")
        for phrase in (
            "check | tail",
            "two",
            "test --full",
            "allowlist",
            "pattern",
            "/clear",
            "docs/process/lessons.md",
        ):
            self.assertIn(phrase, body)
