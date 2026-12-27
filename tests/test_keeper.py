import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from keeper import days_until, evaluate, format_report, main

TODAY = date(2026, 12, 14)
ok_http = lambda url: (200, None)
down_http = lambda url: (None, "URLError: timed out")
no_tls = lambda host, port=443: None


class TestKeeper(unittest.TestCase):
    def test_days_until(self):
        self.assertEqual(days_until("2026-12-24", today=TODAY), 10)
        self.assertEqual(days_until("2026-12-04", today=TODAY), -10)
        self.assertIsNone(days_until(None, today=TODAY))

    def test_healthy_item(self):
        r = evaluate({"name": "site", "url": "https://a.example", "expires": "2036-12-13"},
                     30, today=TODAY, http_checker=ok_http, tls_checker=no_tls)
        self.assertTrue(r["ok"])
        self.assertEqual(r["http_status"], 200)

    def test_tls_uses_parsed_https_endpoint(self):
        for url, endpoint in [
            ("HTTPS://Site.example?view=1", ("site.example",)),
            ("https://example.test:8443/status", ("example.test", 8443)),
            ("https://[::1]:9443/", ("::1", 9443)),
            ("https://[::1]/", ("::1",)),
        ]:
            with self.subTest(url=url):
                tls = Mock(return_value=2)
                result = evaluate({"url": url}, 5, http_checker=ok_http, tls_checker=tls)
                tls.assert_called_once_with(*endpoint)
                self.assertEqual(result["tls_days"], 2)
                self.assertFalse(result["ok"])

    def test_http_does_not_check_tls(self):
        tls = Mock()
        evaluate({"url": "http://site.test:8080/"}, 5, http_checker=ok_http, tls_checker=tls)
        tls.assert_not_called()

    def test_expiring_soon_warns(self):
        r = evaluate({"name": "domain", "url": "https://a.example", "expires": "2026-12-20"},
                     30, today=TODAY, http_checker=ok_http, tls_checker=no_tls)
        self.assertFalse(r["ok"])
        self.assertIn("expires in 6 days", r["problems"][0])

    def test_down_site_warns(self):
        r = evaluate({"name": "site", "url": "https://a.example"},
                     30, today=TODAY, http_checker=down_http, tls_checker=no_tls)
        self.assertFalse(r["ok"])

    def test_report_mentions_problems(self):
        r = evaluate({"name": "domain", "url": "https://a.example", "expires": "2026-12-01"},
                     30, today=TODAY, http_checker=ok_http, tls_checker=no_tls)
        report = format_report([r], 30)
        self.assertIn("EXPIRED", report)
        self.assertIn("0/1 healthy", report)


class TestKeeperCLI(unittest.TestCase):
    def run_config(self, config, *, raw=False, args=()):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            if config is not None:
                path.write_text(config if raw else json.dumps(config), encoding="utf-8")
            output, errors = io.StringIO(), io.StringIO()
            # Never hit a real endpoint in this suite.
            with patch("keeper.evaluate", side_effect=lambda item, warn:
                       evaluate(item, warn, today=TODAY, http_checker=ok_http,
                                tls_checker=no_tls)) as checked:
                with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                    code = main([str(path), *args])
            return code, output.getvalue(), errors.getvalue(), checked.call_count

    def test_missing_and_malformed_config(self):
        for value, raw in [(None, False), ("{broken", True)]:
            with self.subTest(value=value):
                code, out, err, count = self.run_config(value, raw=raw)
                self.assertEqual(code, 2)
                self.assertIn("Configuration error", err)
                self.assertEqual(count, 0)
                self.assertNotIn("healthy", out)

    def test_empty_or_non_checkable_targets_are_errors(self):
        invalid = [{}, {"items": []}, {"items": [{}]}, {"items": None},
                   {"items": ["site"]}, [], {"items": [{"url": "ftp://example.test"}]},
                   {"items": [{"url": "https://user:secret@example.test"}]},
                   {"items": [{"url": "https://"}]},
                   {"items": [{"url": "https://example.test:99999"}]},
                   {"items": [{"url": "https://example.test:0"}]},
                   {"items": [{"expires": "not-a-date"}]},
                   {"items": [{"expires": "2036-02-30"}]},
                   {"items": [{"url": 123}]},
                   {"warn_days": -1, "items": [{"expires": "2036-01-01"}]}]
        for value in invalid:
            with self.subTest(value=value):
                code, out, err, count = self.run_config(value)
                self.assertEqual(code, 2)
                self.assertEqual(count, 0)
                self.assertIn("Configuration error", err)
                self.assertNotIn("healthy", out)

    def test_validates_all_targets_before_first_network_check(self):
        config = {"items": [{"url": "https://example.test"}, {}]}
        code, _, _, count = self.run_config(config)
        self.assertEqual(code, 2)
        self.assertEqual(count, 0)

    def test_valid_expiry_only_item(self):
        code, out, _, count = self.run_config({"items": [{"expires": "2036-12-13"}]})
        self.assertEqual((code, count), (0, 1))
        self.assertIn("1/1 healthy", out)

    def test_warning_exit_and_json_report(self):
        code, out, _, count = self.run_config(
            {"items": [{"expires": "2026-12-20"}]}, args=("--json",))
        self.assertEqual((code, count), (1, 1))
        self.assertFalse(json.loads(out)["results"][0]["ok"])

    def test_configured_healthy_url(self):
        code, out, _, count = self.run_config({"items": [{"url": "https://example.test"}]})
        self.assertEqual((code, count), (0, 1))
        self.assertIn("HTTP 200", out)

    def test_utf8_redirected_report(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            item = {"name": "站点 🌱", "expires": "2099-01-01"}
            path.write_text(json.dumps({"items": [item]}), encoding="utf-8")
            cli = [sys.executable, str(Path(__file__).resolve().parents[1] / "keeper.py")]
            result = subprocess.run([*cli, str(path), "--json"], capture_output=True,
                                    env=dict(os.environ, PYTHONIOENCODING="ascii"), check=True)
            self.assertEqual(json.loads(result.stdout)["results"][0]["name"], item["name"])

    def test_cli_entrypoint_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.json"
            cli = [sys.executable, str(Path(__file__).resolve().parents[1] / "keeper.py"), str(path)]
            for config, expected in [({}, 2), ({"items": [{"expires": "2036-12-13"}]}, 0),
                                     ({"items": [{"expires": "2000-01-01"}]}, 1)]:
                path.write_text(json.dumps(config), encoding="utf-8")
                result = subprocess.run(cli, capture_output=True, encoding="utf-8", check=False)
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
