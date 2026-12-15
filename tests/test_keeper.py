import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from keeper import days_until, evaluate, format_report

TODAY = date(2026, 12, 14)
ok_http = lambda url: (200, None)
down_http = lambda url: (None, "URLError: timed out")
no_tls = lambda host: None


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


if __name__ == "__main__":
    unittest.main()
