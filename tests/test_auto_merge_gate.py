import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scripts" / "factory"))
from auto_merge_gate import evaluate_pr  # noqa: E402

HEAD = "a" * 40


def pr(**overrides):
    base = {
        "headRefName": "agent/issue-1",
        "headRefOid": HEAD,
        "labels": [],
        "files": [{"path": "wp-content/plugins/x/x.php"}],
        "statusCheckRollup": [{"conclusion": "SUCCESS"}],
        "comments": [{
            "body": f"VERDICT PASS reviewer head={HEAD}",
            "author": {"login": "sohail-adnan"},
            "createdAt": "2026-12-19T12:00:00Z",
            "databaseId": 10,
        }],
    }
    base.update(overrides)
    return base


class TestAutoMergeGate(unittest.TestCase):
    def test_happy_path(self):
        self.assertEqual(evaluate_pr(pr()),
                         (True, "ci_green_and_verdict_pass"))

    def test_blocks(self):
        cases = [
            (pr(headRefName="feature/x"), "not_agent_branch"),
            (pr(isCrossRepository=True),
             "fork_pull_request_never_auto_merges"),
            (pr(files=[{"path": "wp-content/plugins/x/payment.php"}]),
             "high_risk_path_without_policy_approved"),
            (pr(labels=[{"name": "needs-human"}]), "needs_human"),
            (pr(files=[{"path": "AGENTS.md"}]),
             "protected_path_without_policy_approved"),
            (pr(statusCheckRollup=[]), "no_checks"),
            (pr(statusCheckRollup=[{"conclusion": "FAILURE"}]),
             "checks_not_all_success"),
            (pr(statusCheckRollup=[{"conclusion": None}]),
             "checks_not_all_success"),
            (pr(comments=[]), "no_countable_verdict"),
        ]
        for candidate, reason in cases:
            self.assertEqual(evaluate_pr(candidate), (False, reason))

    def test_policy_approved_protected_path_allowed(self):
        ok, _ = evaluate_pr(pr(
            files=[{"path": "scripts/factory/dispatcher.py"}],
            labels=[{"name": "policy-approved"}]))
        self.assertTrue(ok)

    def test_latest_fail_beats_earlier_pass(self):
        comments = pr()["comments"] + [{
            "body": f"VERDICT FAIL reviewer head={HEAD}",
            "author": {"login": "sohail-adnan"},
            "createdAt": "2026-12-19T12:05:00Z",
            "databaseId": 11,
        }]
        self.assertEqual(evaluate_pr(pr(comments=comments)),
                         (False, "latest_verdict_fail"))


if __name__ == "__main__":
    unittest.main()
