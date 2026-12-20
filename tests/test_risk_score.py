import sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/factory"))
from risk_score import load_policy, score_diff  # noqa: E402

POLICY = load_policy(ROOT / "policy/risk-policy.yml")


class TestRiskScore(unittest.TestCase):
    def test_bands_and_critical_hard_high(self):
        low = score_diff(POLICY, files=["docs/a.md", "tests/test_a.py"],
                         additions=20, deletions=2, tests_changed=True)
        self.assertEqual(low["band"], "green")
        self.assertFalse(low["auto_approve_eligible"])  # OFF shadow mode
        self.assertTrue(low["shadow_eligible"])
        crit = score_diff(POLICY, files=[".github/workflows/dev-ci.yml"],
                          additions=5, deletions=0, tests_changed=True)
        self.assertEqual(crit["band"], "red")
        self.assertTrue(crit["hard_high"])
        self.assertFalse(crit["auto_approve_eligible"])
        med = score_diff(POLICY, files=[f"src/{i}.py" for i in range(8)],
                         additions=250, deletions=50, tests_changed=False,
                         history_fixes=2, owasp_tier="L2")
        self.assertIn(med["band"], ("yellow", "red"))
        self.assertGreaterEqual(med["score"], 0.30)

    def test_unknown_blocks_and_sample_deterministic(self):
        r = score_diff(POLICY, files=["docs/a.md"], additions=5,
                       deletions=0, tests_changed=True,
                       unknown_signals=["history"])
        self.assertFalse(r["auto_approve_eligible"])
        samples = [score_diff(POLICY, files=["docs/a.md"], additions=5,
                              deletions=0, tests_changed=True,
                              sample_key=str(i))["sample_review"]
                   for i in range(100)]
        self.assertTrue(5 <= sum(samples) <= 20)
        again = score_diff(POLICY, files=["docs/a.md"], additions=5,
                           deletions=0, tests_changed=True, sample_key="7")
        self.assertEqual(again["sample_review"], samples[7])

    def test_policy_thresholds_and_ci_base_read(self):
        self.assertEqual(POLICY["green_below"], 0.30)
        self.assertEqual(POLICY["red_at"], 0.80)
        ci = (ROOT / ".github/workflows/dev-ci.yml").read_text()
        self.assertIn("risk_score.py", ci)
        self.assertIn("risk-policy.yml", ci)
        self.assertIn("policy-approved", ci)


if __name__ == "__main__":
    unittest.main()
