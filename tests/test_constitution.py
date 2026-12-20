import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = (ROOT / "AGENTS.md").read_text()


class TestConstitution(unittest.TestCase):
    def test_agents_constitution_shape(self):
        lines = AGENTS.splitlines()
        self.assertLess(len(lines), 150)
        self.assertIn("## Commands", AGENTS)
        self.assertLess(AGENTS.index("## Commands"),
                        AGENTS.index("## Boundaries"))
        for heading in ("### Always", "### Ask first", "### Never"):
            self.assertIn(heading, AGENTS)
        self.assertIn("skills/", AGENTS)
        self.assertIn(".github/instructions/", AGENTS)
        self.assertIn("[NEEDS CLARIFICATION:", AGENTS)
        self.assertIn("Constitution check", AGENTS)
        for skill in ("contract-proof", "security-review"):
            self.assertTrue((ROOT / f"skills/{skill}/SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
