import os, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
class FirstBuild(unittest.TestCase):
    def test_local_ci_reproduces_full_ci(self):
        p = ROOT / "scripts/local_ci.sh"
        self.assertTrue(p.exists())  # invoked via bash; connector push drops exec bit
        s = p.read_text()
        for needle in ["php -l", "composer install", "composer run lint",
                       "tests/run.py", "node --check", "qa_gate.mjs", "gitleaks",
                       "semgrep", "trivy", "zizmor", "playwright@1.49.0",
                       "TDD violation", "\\( -name '*.js' -o -name '*.mjs' \\) -print0"]:
            self.assertIn(needle, s)
    def test_agents_rules(self):
        s = (ROOT / "AGENTS.md").read_text().lower()
        for needle in ["local_ci.sh", "before opening a pull request",
                       "bypass-class checklist", "extensionless", "nul",
                       "symlink", "canonical", "per-pattern",
                       "false positive", "convergence bar", "round 3",
                       "documented limits"]:
            self.assertIn(needle, s)
    def test_bootstrap_ships_amendments(self):
        s = (ROOT / "bootstrap_factory.sh").read_text().lower()
        for needle in ["scripts/local_ci.sh", "phpunit.xml.dist",
                       "bypass-class checklist", "convergence bar"]:
            self.assertIn(needle, s)
if __name__ == "__main__":
    unittest.main()
