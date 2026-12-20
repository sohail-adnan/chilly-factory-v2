import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = (ROOT / "AGENTS.md").read_text()


class TestLeanGovernance(unittest.TestCase):
    def test_risk_tiers_and_gate_budget(self):
        self.assertLess(len(AGENTS.splitlines()), 150)
        for phrase in ("Low risk", "Medium risk", "High risk",
                       "property tests", "one reviewer",
                       "Gate budget", "measured defect",
                       "under about 2 minutes",
                       "queue or rework cost exceeds",
                       "cut it", "story is the contract",
                       "cannot reinterpret",
                       "blocks the ready label"):
            self.assertIn(phrase, AGENTS)

    def test_issue_template_is_contract(self):
        tpl = ROOT / ".github/ISSUE_TEMPLATE/slice.yml"
        self.assertTrue(tpl.is_file())
        text = tpl.read_text()
        for phrase in ("Risk tier", "requires", "ensures", "forbidden",
                       "WHEN", "SHALL", "Paths:",
                       "[NEEDS CLARIFICATION:"):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
