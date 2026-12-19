import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scripts" / "factory"))
from verdict_parser import parse_verdict, verdict_supersedes  # noqa: E402

HEAD = "a" * 40
OLD = "b" * 40
TRUSTED = frozenset({"sohail-adnan"})


def parse(body, author="sohail-adnan", on_pr=True, head=HEAD):
    return parse_verdict(body, current_head=head, author=author,
                         trusted_authors=TRUSTED, on_pull_request=on_pr)


class TestVerdictParser(unittest.TestCase):
    def test_valid_pass_and_fail(self):
        self.assertTrue(parse(f"VERDICT PASS reviewer head={HEAD}").countable)
        self.assertEqual(
            parse(f"VERDICT FAIL reviewer head={HEAD}\n- Fix nonce").verdict,
            "FAIL")

    def test_fail_closed_cases(self):
        cases = [
            (parse(f"prose\nVERDICT PASS reviewer head={HEAD}"),
             "wrong_format"),
            (parse(f"> VERDICT PASS reviewer head={HEAD}"), "wrong_format"),
            (parse(f"VERDICT PASS reviewer head={OLD}"), "stale_head"),
            (parse(f"VERDICT PASS reviewer head={HEAD}",
                   author="random-bot"), "untrusted_author"),
            (parse(f"VERDICT PASS reviewer head={HEAD}", on_pr=False),
             "on_issue_not_pr"),
            (parse(""), "wrong_format"),
        ]
        for result, reason in cases:
            self.assertFalse(result.countable)
            self.assertEqual(result.reason, reason)

    def test_supersedes_is_utc_safe(self):
        stored = {"verdict_comment_id": 1,
                  "verdict_created_at": datetime(2026, 12, 19, 12, 0)}
        later = datetime(2026, 12, 19, 12, 5, tzinfo=timezone.utc)
        self.assertTrue(verdict_supersedes(
            stored, comment_id=2, comment_created_at=later))
        self.assertFalse(verdict_supersedes(
            stored, comment_id=1,
            comment_created_at=datetime(2026, 12, 19, 12, 0)))


if __name__ == "__main__":
    unittest.main()
