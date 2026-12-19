import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scripts" / "factory"))
from file_bug_issues import (count_filed_today, finding_title,  # noqa: E402
                             is_publicly_fileable, plan_filings)

TODAY = date(2026, 12, 19)


def finding(n):
    return {"check_id": f"rule-{n}", "path": f"wp-content/x{n}.php",
            "start": {"line": n}, "extra": {"message": "m"}}


def existing(n, created):
    return {"title": finding_title(finding(n)), "createdAt": created}


class TestBugFiler(unittest.TestCase):
    def test_daily_cap_not_per_run(self):
        already = [existing(90, "2026-12-19T01:00:00Z"),
                   existing(91, "2026-12-19T05:00:00Z")]
        self.assertEqual(count_filed_today(already, TODAY), 2)
        self.assertEqual(
            plan_filings([finding(1), finding(2)], already, TODAY), [])

    def test_yesterday_does_not_consume_budget(self):
        already = [existing(90, "2026-12-18T23:00:00Z")]
        planned = plan_filings(
            [finding(1), finding(2), finding(3)], already, TODAY)
        self.assertEqual(len(planned), 2)

    def test_security_findings_never_filed_publicly(self):
        sec = {"check_id": "php.lang.security.xss", "path": "x.php",
               "start": {"line": 1}, "extra": {"message": "m"}}
        self.assertFalse(is_publicly_fileable(sec))
        self.assertEqual(plan_filings([sec], [], TODAY), [])

    def test_dedupe_by_title(self):
        already = [existing(1, "2026-12-18T10:00:00Z")]
        planned = plan_filings([finding(1), finding(2)], already, TODAY)
        self.assertEqual([finding_title(p) for p in planned],
                         [finding_title(finding(2))])


if __name__ == "__main__":
    unittest.main()
