import json, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/factory"))
from check_owasp_policy import check_policy  # noqa: E402


class TestOwaspPolicy(unittest.TestCase):
    def setUp(self):
        self.policy = json.loads((ROOT / "policy/owasp.json").read_text())

    def test_policy_levels_and_mappings(self):
        self.assertEqual(check_policy(ROOT), [])
        levels = self.policy["levels"]
        self.assertIn("all stories", levels["L1"]["applies_to"])
        for surface in ("auth", "payment", "wallet", "supplier",
                        "reseller"):
            self.assertIn(surface, levels["L2"]["applies_to"])
        self.assertIn("payment", levels["L3"]["applies_to"])
        self.assertIn("provisioning", levels["L3"]["applies_to"])
        text = json.dumps(self.policy)
        for token in ("ASVS", "Top10", "Semgrep", "Gitleaks", "Trivy",
                      "Zizmor", "WPCS", "IDOR", "CSRF", "injection",
                      "headers", "rate-limit", "error leakage",
                      "nonce", "capability", "prepared SQL"):
            self.assertIn(token, text)
        tpl = (ROOT / "templates/contract/spec.md.tmpl").read_text()
        self.assertIn("OWASP", tpl)
        self.assertIn("ASVS", tpl)

    def test_unknown_blocks_and_exceptions_expire(self):
        self.assertEqual(self.policy["evidence"]["UNKNOWN"], "blocks")
        for exc in self.policy["exceptions"]:
            self.assertTrue(exc["policy_approved"])
            self.assertRegex(exc["expiry"], r"^\d{4}-\d{2}-\d{2}$")
        # PHPStan is honestly UNKNOWN/planned, WPCS is the live gate.
        tools = {t["name"]: t["status"] for t in self.policy["ci_tools"]}
        self.assertEqual(tools["WPCS"], "implemented")
        self.assertEqual(tools["PHPStan"], "UNKNOWN")
        self.assertIn("OWASP", (ROOT / "AGENTS.md").read_text())


if __name__ == "__main__":
    unittest.main()
