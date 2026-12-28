"""Synthetic browser boards; never contact a person's board on port 6420."""

import contextlib
import http.client
import io
import json
import socket
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import Mock, patch

import support
from ravdo import backlog_browser, board, config, doctor_checks


def project(settings='project_name: "Synthetic board"\ndefault_port: 16420\n'):
    root = support.mkdtemp(prefix="ravdo-browser-")
    (root / "backlog").mkdir()
    (root / "backlog/config.yml").write_text(settings, encoding="utf-8")
    return config.Config(root, config.merge(config.DEFAULTS, {"project": {"name": "different"}}))


def replies(version="1.53.0", name="Synthetic board"):
    return {"/api/version": {"version": version}, "/api/config": {"projectName": name}}


class BrowserTest(unittest.TestCase):
    def test_old_board_names_both_versions_port_and_restart(self):
        fetch = Mock(side_effect=lambda port, path, timeout: replies()[path])
        message = backlog_browser.warning(project(), ports=[16420], fetch=fetch)
        self.assertIsInstance(message, str)
        for text in ("1.53.0", "2.1.0", "16420", "Ctrl-C", ".ravdo/ravdo backlog browser"):
            self.assertIn(text, message)
        self.assertEqual(
            [c.args[:2] for c in fetch.call_args_list],
            [(16420, "/api/config"), (16420, "/api/version")],
        )
        self.assertTrue(all(0 < c.args[2] <= 0.05 for c in fetch.call_args_list))

    def test_silent_for_current_other_project_and_errors(self):
        for data in (
            replies("2.1.0"),
            replies(name="Another board"),
            {"/api/config": []},
            {"/api/config": {}},
            {"/api/config": {"projectName": "Synthetic board"}, "/api/version": {}},
            replies(version=123),
            replies(version="bad\nmessage"),
        ):
            with self.subTest(data=data):
                fetch = Mock(side_effect=lambda port, path, timeout, data=data: data[path])
                self.assertIsNone(backlog_browser.warning(project(), ports=[16420], fetch=fetch))
        for error in (TimeoutError(), OSError(), ValueError("bad JSON")):
            self.assertIsNone(
                backlog_browser.warning(project(), ports=[16420], fetch=Mock(side_effect=error))
            )

    def test_only_backlog_md_and_readable_config_are_probed(self):
        cfg = project()
        fetch = Mock()
        self.assertIsNone(
            backlog_browser.warning(cfg.having({"board": {"backend": "sqlite"}}), fetch=fetch)
        )
        (cfg.workflow / "backlog/config.yml").unlink()
        self.assertIsNone(backlog_browser.warning(cfg, fetch=fetch))
        fetch.assert_not_called()

    def test_configured_port_and_two_neighbors_find_board_behind_other_project(self):
        cfg = project("project_name: 'Synthetic board' # comment\ndefault_port: 16430 # port\n")

        def fetch(port, path, timeout):
            return replies(name="Another board" if port == 16430 else "Synthetic board")[path]

        mock = Mock(side_effect=fetch)
        self.assertIn("16431", backlog_browser.warning(cfg, fetch=mock))
        self.assertEqual(
            [c.args[:2] for c in mock.call_args_list],
            [(16430, "/api/config"), (16431, "/api/config"), (16431, "/api/version")],
        )

    def test_no_server_probes_only_three_ports_and_has_shared_budget(self):
        fetch = Mock(side_effect=OSError("no server"))
        self.assertIsNone(backlog_browser.warning(project(), fetch=fetch))
        self.assertEqual([c.args[0] for c in fetch.call_args_list], [16420, 16421, 16422])
        times = iter([0, 0, 0])

        def clock():
            return next(times, 0.21)

        with patch.object(backlog_browser.time, "monotonic", clock):
            fetch.reset_mock()
            self.assertIsNone(backlog_browser.warning(project(), fetch=fetch))
        self.assertEqual(fetch.call_count, 1)

    def test_any_different_version_uses_the_project_pin(self):
        cfg = project().having({"board": {"backlog_version": "2.0.5"}})
        fetch = Mock(side_effect=lambda port, path, timeout: replies("2.1.0")[path])
        message = backlog_browser.warning(cfg, ports=[16420], fetch=fetch)
        self.assertIn("2.0.5", message)
        self.assertIn("2.1.0", message)

    def test_invalid_config_is_silent_and_workflow_config_is_used(self):
        for settings in (
            "project_name: demo\ndefault_port: nope\n",
            "project_name: demo\ndefault_port: 65536\n",
            "project_name: []\n",
        ):
            fetch = Mock(side_effect=OSError())
            self.assertIsNone(backlog_browser.warning(project(settings), fetch=fetch))
        code = support.mkdtemp(prefix="ravdo-browser-code-")
        cfg = project()
        linked = config.Config(code, cfg.data, cfg.workflow)
        fetch = Mock(side_effect=lambda port, path, timeout: replies()[path])
        self.assertIn("16420", backlog_browser.warning(linked, ports=[16420], fetch=fetch))

    def test_http_transport_is_loopback_bounded_and_closes_on_errors(self):
        for status, body, expected in (
            (200, b'{"version":"1.53.0"}', True),
            (302, b"", False),
            (500, b"", False),
            (200, b"invalid", False),
            (200, b" " * 16385, False),
        ):
            with self.subTest(status=status, length=len(body)):
                response = Mock(status=status)
                response.read.return_value = body
                connection = Mock()
                connection.getresponse.return_value = response
                with patch.object(
                    backlog_browser.http.client, "HTTPConnection", return_value=connection
                ) as transport:
                    if expected:
                        self.assertEqual(
                            backlog_browser._fetch(16420, "/api/version", 0.05),
                            {"version": "1.53.0"},
                        )
                    else:
                        with self.assertRaises(ValueError):
                            backlog_browser._fetch(16420, "/api/version", 0.05)
                transport.assert_called_once_with("127.0.0.1", 16420, timeout=0.05)
                connection.request.assert_called_once_with("GET", "/api/version")
                connection.close.assert_called_once()
                if status == 200:
                    response.read.assert_called_once_with(16385)

    def test_http_errors_are_advisory(self):
        for error in (http.client.BadStatusLine("bad"), http.client.IncompleteRead(b"")):
            self.assertIsNone(
                backlog_browser.warning(project(), ports=[16420], fetch=Mock(side_effect=error))
            )

    def test_doctor_and_plain_ready_print_full_advice_without_failing(self):
        cfg = project()
        message = "browser board running 1.53.0; pinned 2.1.0; port 16420; restart"
        with patch.object(backlog_browser, "warning", return_value=message) as warning:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                doctor_checks.tool_lines(cfg)
            self.assertIn(message, out.getvalue())
            warning.assert_called_once_with(cfg)
            for args in ([], ["--warnings"], ["--brief"]):
                with (
                    patch.object(board, "snapshot", return_value=({}, set(), [])),
                    patch.object(board.records, "proposed", return_value=[]),
                    contextlib.redirect_stdout(io.StringIO()) as out,
                    contextlib.redirect_stderr(out),
                ):
                    self.assertEqual(board.main(args, cfg), 0)
                self.assertEqual(message in out.getvalue(), "--brief" not in args)


class RealServerTest(unittest.TestCase):
    def server(self, data, *, status=200):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                seen.append(self.path)
                self.send_response(status)
                self.send_header("Location", "/redirected")
                self.end_headers()
                value = data.get(self.path, {})
                self.wfile.write(value if isinstance(value, bytes) else json.dumps(value).encode())

        seen = []
        try:
            server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        except PermissionError as error:
            self.skipTest(f"sandbox cannot bind localhost: {error}")
        self.assertNotEqual(server.server_port, 6420)
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        return server.server_port, seen

    def test_real_old_current_and_other_project(self):
        for data, expected in (
            (replies(), True),
            (replies("2.1.0"), False),
            (replies(name="Another board"), False),
        ):
            with self.subTest(data=data):
                port, seen = self.server(data)
                with patch.dict(
                    "os.environ",
                    {
                        "http_proxy": "http://127.0.0.1:1",
                        "HTTP_PROXY": "http://127.0.0.1:1",
                        "NO_PROXY": "",
                        "no_proxy": "",
                    },
                ):
                    message = backlog_browser.warning(project(), ports=[port])
                self.assertEqual(bool(message), expected)
                self.assertIn("/api/config", seen)

    def test_real_bad_json_and_redirect_are_silent_without_following(self):
        for data, status in (({"/api/config": b"not JSON"}, 200), (replies(), 302)):
            port, seen = self.server(data, status=status)
            self.assertIsNone(backlog_browser.warning(project(), ports=[port]))
            self.assertEqual(seen, ["/api/config"])

    def test_real_no_answer_is_bounded(self):
        try:
            listener = socket.socket()
            self.addCleanup(listener.close)
            listener.bind(("127.0.0.1", 0))
        except PermissionError as error:
            self.skipTest(f"sandbox cannot bind localhost: {error}")
        listener.listen()
        port = listener.getsockname()[1]
        self.assertNotEqual(port, 6420)
        start = time.monotonic()
        self.assertIsNone(backlog_browser.warning(project(), ports=[port]))
        self.assertLess(time.monotonic() - start, 0.5)
