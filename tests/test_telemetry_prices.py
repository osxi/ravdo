import contextlib
import io
import json
import unittest
from unittest import mock

import support
from ravdo import telemetry
from ravdo.telemetry import prices

FIXTURES = support.REPO / "tests" / "fixtures" / "prices"
TODAY = "2026-11-01"


def page(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def fake_fetch(claude=None, openai=None):
    pages = {
        prices.PAGES["claude"]: page("claude.html") if claude is None else claude,
        prices.PAGES["openai"]: page("openai.html") if openai is None else openai,
    }

    def fetch(url):
        value = pages[url]
        if isinstance(value, Exception):
            raise value
        return value

    return fetch


class ParserTest(unittest.TestCase):
    def test_dated_model_ids_use_base_prices_but_exact_prices_take_precedence(self):
        base = {"input": 2.0}
        exact = {"input": 3.0}
        rates = {"claude-sonnet-5-5": base, "gpt-x": base}
        for model in ("claude-sonnet-5-5-20261001", "gpt-x-2026-10-01"):
            with self.subTest(model=model):
                self.assertIs(prices.rate_of(rates, model), base)
                self.assertEqual(prices.cost(rates, {"input": 1000000}, model), 2.0)
                self.assertIs(prices.rate_of({**rates, model: exact}, model), exact)
        for model in ("claude-sonnet-5-5-latest", "gpt-x-2026", "unknown-20261001"):
            self.assertIsNone(prices.rate_of(rates, model))

    def test_cost_prices_disjoint_cache_buckets_and_legacy_counts(self):
        rates = {"synthetic": {"cache_write": 2.5, "cache_write_long": 4.0}}
        self.assertEqual(prices.cost(rates, {"cache_write": 1000000}, "synthetic"), 2.5)
        self.assertEqual(
            prices.cost(rates, {"cache_write": 1000000, "cache_write_long": 1000000}, "synthetic"),
            6.5,
        )
        for missing in ({}, {"cache_write_long": None}):
            table = {"synthetic": {"cache_write": 2.5, **missing}}
            self.assertEqual(
                prices.cost(table, {"cache_write": 1000000, "cache_write_long": 0}, "synthetic"),
                2.5,
            )
            self.assertIsNone(prices.cost(table, {"cache_write_long": 1}, "synthetic"))

    def test_claude_rows_become_rates_per_million_tokens(self):
        rows = prices.parse_claude(page("claude.html"))
        self.assertEqual(sorted(rows), ["claude-aster-9-1", "claude-birch-5-5", "claude-cedar-5-5"])
        self.assertEqual(
            rows["claude-birch-5-5"],
            {
                "name": "Claude Birch 5.5",
                "input": 2.0,
                "output": 10.0,
                "cache_read": 0.1,
                "cache_write": 2.5,
                "cache_write_long": 4.0,
            },
        )

    def test_claude_long_prompt_tier_row_does_not_overwrite_the_base_rate(self):
        self.assertEqual(prices.parse_claude(page("claude.html"))["claude-cedar-5-5"]["input"], 0.1)

    def test_openai_reads_only_the_first_table_and_dashes_are_none(self):
        rows = prices.parse_openai(page("openai.html"))
        self.assertEqual(sorted(rows), ["gpt-x-big", "gpt-x-mid", "gpt-x-research"])
        self.assertEqual(rows["gpt-x-big"]["input"], 10.0)
        self.assertEqual(rows["gpt-x-mid"]["cache_read"], 0.1)
        self.assertIsNone(rows["gpt-x-research"]["cache_write"])

    def test_openai_short_and_long_context_prices_are_read_at_the_short_price(self):
        rows = prices.parse_openai(page("openai_long_context.html"))
        self.assertEqual(rows, prices.parse_openai(page("openai.html")))
        self.assertEqual(rows["gpt-x-big"]["input"], 10.0)
        self.assertEqual(rows["gpt-x-big"]["cache_write_long"], 25.0)

    def test_a_malformed_two_price_cell_raises(self):
        html = page("openai_long_context.html")
        cell = "Short $10.00 Long $20.00"
        for bad in ("Short $10.00", "Long $20.00 Short $10.00", cell + " Batch $5.00"):
            with self.subTest(bad), self.assertRaises(prices.PriceError):
                prices.parse_openai(html.replace(cell, bad, 1))

    def test_a_changed_layout_raises_instead_of_guessing(self):
        broken = {
            "no table": "<html><body><p>pricing moved</p></body></html>",
            "renamed column": page("claude.html").replace("5m writes", "Short writes"),
            "bad price": page("claude.html").replace("$10 / MTok", "contact sales", 1),
            "unknown model name": page("claude.html").replace("Claude Birch 5.5", "Birch"),
        }
        for label, html in broken.items():
            with self.subTest(label), self.assertRaises(prices.PriceError):
                prices.parse_claude(html)
        for label, html in {
            "no table": "<html></html>",
            "bad price": page("openai.html").replace("$10.00", "n/a", 1),
            "short row": page("openai.html").replace("<td>$0.10</td>", ""),
        }.items():
            with self.subTest("openai " + label), self.assertRaises(prices.PriceError):
                prices.parse_openai(html)


class RefreshTest(unittest.TestCase):
    def setUp(self):
        self.seed = support.mkdtemp() / "telemetry_prices.json"
        self.path = self.seed.with_name("telemetry_prices.local.json")

    def refresh(self, argv, today=TODAY, **pages):
        out, err = io.StringIO(), io.StringIO()
        with (
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
            mock.patch.object(prices, "PRICES_FILE", self.seed),
            mock.patch.object(prices, "today", return_value=today),
        ):
            rc = telemetry.main(["prices", *argv], mock.Mock(), fetch=fake_fetch(**pages))
        return rc, out.getvalue(), err.getvalue()

    def test_proposal_lists_every_new_model_with_its_source_and_writes_nothing(self):
        rc, out, _ = self.refresh([])
        self.assertEqual(rc, 0)
        self.assertIn("claude-birch-5-5", out)
        self.assertIn("gpt-x-mid", out)
        self.assertIn(prices.PAGES["claude"], out)
        self.assertIn("--apply", out)
        self.assertFalse(self.path.exists())

    def test_apply_writes_the_file_with_sources_and_effective_dates(self):
        rc, out, _ = self.refresh(["--apply"])
        self.assertEqual(rc, 0)
        data = json.loads(self.path.read_text())
        self.assertEqual(data["unit"], "USD per million tokens")
        birch = data["models"]["claude-birch-5-5"]
        self.assertEqual(birch["provider"], "claude")
        self.assertEqual(birch["source"], prices.PAGES["claude"])
        self.assertEqual(birch["effective"], TODAY)
        self.assertEqual(data["models"]["gpt-x-mid"]["provider"], "openai")
        self.assertIn("wrote", out)
        self.assertFalse(self.seed.exists())

    def test_local_refresh_takes_precedence_and_leaves_the_seed_unchanged(self):
        original = json.dumps({"models": {"synthetic": {"input": 7.0}}})
        self.seed.write_text(original)
        self.refresh(["--apply"])
        self.assertEqual(self.seed.read_text(), original)
        with mock.patch.object(prices, "PRICES_FILE", self.seed):
            self.assertIn("claude-birch-5-5", prices.models())
            self.assertEqual(prices.models()["synthetic"]["input"], 7.0)

    def test_second_run_reports_up_to_date_and_leaves_the_file_alone(self):
        self.refresh(["--apply"])
        before = self.path.read_text()
        rc, out, _ = self.refresh(["--apply"])
        self.assertEqual(rc, 0)
        self.assertIn("up to date", out)
        self.assertEqual(self.path.read_text(), before)

    def test_changed_price_shows_old_and_new_and_moves_only_that_effective_date(self):
        self.refresh(["--apply"])
        cheaper = page("claude.html").replace("$2 / MTok", "$1.50 / MTok", 1)
        _, out, _ = self.refresh([], today="2026-12-01", claude=cheaper)
        self.assertIn("claude-birch-5-5", out)
        self.assertIn("input 2.0 -> 1.5", out)
        self.assertNotIn("claude-aster-9-1", out)
        self.refresh(["--apply"], today="2026-12-01", claude=cheaper)
        models = json.loads(self.path.read_text())["models"]
        self.assertEqual(models["claude-birch-5-5"]["input"], 1.5)
        self.assertEqual(models["claude-birch-5-5"]["effective"], "2026-12-01")
        self.assertEqual(models["claude-aster-9-1"]["effective"], TODAY)

    def test_model_gone_from_the_page_is_kept_and_flagged(self):
        self.refresh(["--apply"])
        trimmed = page("openai.html").replace("<td>gpt-x-research</td>", "<td>gpt-x-renamed</td>")
        _, out, _ = self.refresh(["--apply"], openai=trimmed)
        self.assertIn("gpt-x-research", out)
        self.assertIn("not on the page", out)
        models = json.loads(self.path.read_text())["models"]
        self.assertIn("gpt-x-research", models)
        self.assertIn("gpt-x-renamed", models)

    def test_one_bad_page_does_not_block_the_other_providers_prices(self):
        for bad, good_model, bad_model in (
            ("openai", "claude-birch-5-5", "gpt-x-mid"),
            ("claude", "gpt-x-mid", "claude-birch-5-5"),
        ):
            with self.subTest(bad):
                self.path.unlink(missing_ok=True)
                rc, out, err = self.refresh(["--apply"], **{bad: "<html>moved</html>"})
                self.assertEqual(rc, 1)
                self.assertIn(f"{bad}: {prices.PAGES[bad]} no longer parses", err)
                self.assertIn(f"{bad} prices were not updated", err)
                self.assertIn("1 of 2 pages", out)
                models = json.loads(self.path.read_text())["models"]
                self.assertIn(good_model, models)
                self.assertNotIn(bad_model, models)

    def test_failed_providers_models_are_kept_and_not_reported_as_gone(self):
        self.refresh(["--apply"])
        before = json.loads(self.path.read_text())["models"]
        cheaper = page("claude.html").replace("$2 / MTok", "$1.50 / MTok", 1)
        rc, out, _ = self.refresh(["--apply"], claude=cheaper, openai="<html>moved</html>")
        self.assertEqual(rc, 1)
        self.assertNotIn("not on the page", out)
        models = json.loads(self.path.read_text())["models"]
        self.assertEqual(models["claude-birch-5-5"]["input"], 1.5)
        self.assertEqual(models["gpt-x-mid"], before["gpt-x-mid"])

    def test_partial_failure_exits_nonzero_for_a_proposal_and_when_up_to_date(self):
        rc, _, _ = self.refresh([], openai="<html>moved</html>")
        self.assertEqual(rc, 1)
        self.assertFalse(self.path.exists())
        self.refresh(["--apply"])
        before = self.path.read_text()
        rc, out, _ = self.refresh(["--apply"], openai="<html>moved</html>")
        self.assertEqual(rc, 1)
        self.assertIn("up to date", out)
        self.assertEqual(self.path.read_text(), before)

    def test_both_pages_bad_writes_nothing(self):
        for argv in ([], ["--apply"]):
            rc, _, err = self.refresh(argv, claude="<html></html>", openai="<html></html>")
            self.assertEqual(rc, 1)
            self.assertIn("claude:", err)
            self.assertIn("openai:", err)
            self.assertIn("nothing was written", err)
            self.assertFalse(self.path.exists())

    def test_network_failure_is_reported_not_raised(self):
        rc, _, err = self.refresh(["--apply"], claude=OSError("offline"))
        self.assertEqual(rc, 1)
        self.assertIn("offline", err)
        self.assertIn("gpt-x-mid", json.loads(self.path.read_text())["models"])

    def test_unknown_flag_is_a_usage_error(self):
        self.assertEqual(self.refresh(["--nope"])[0], 2)


class ShippedFileTest(unittest.TestCase):
    def test_seeded_file_has_sources_dates_and_only_price_fields(self):
        data = json.loads(prices.PRICES_FILE.read_text(encoding="utf-8"))
        allowed = {"provider", "name", "source", "effective", *prices.RATES}
        self.assertTrue(data["models"])
        for model, rec in data["models"].items():
            self.assertLessEqual(set(rec), allowed, model)
            self.assertIn(rec["provider"], prices.PAGES, model)
            self.assertEqual(rec["source"], prices.PAGES[rec["provider"]], model)
            self.assertRegex(rec["effective"], r"^\d{4}-\d{2}-\d{2}$", model)
            for key in ("input", "output"):
                self.assertGreater(rec[key], 0, model)
        self.assertEqual(prices.load()["models"], data["models"])

    def test_seeded_file_prices_the_models_this_project_has_used(self):
        table = json.loads(prices.PRICES_FILE.read_text(encoding="utf-8"))["models"]
        for model in (
            "claude-sonnet-5-5",
            "claude-sonnet-5-6",
            "claude-opus-5-5",
            "claude-opus-5-6",
            "claude-haiku-5-5",
            "gpt-6.1-sol",
        ):
            self.assertIsNotNone(prices.rate_of(table, model), model)


if __name__ == "__main__":
    unittest.main()
