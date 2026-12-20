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
    def test_templates_and_path_instructions_exist(self):
        for path in ("templates/plugin/plugin.php.tmpl",
                     "templates/contract/spec.md.tmpl",
                     "templates/test/test_plugin.py.tmpl",
                     "templates/domain/typed-domain.php.tmpl",
                     ".github/instructions/php.instructions.md",
                     ".github/instructions/workflows.instructions.md",
                     "scripts/pre_commit.sh", "scripts/new_slice"):
            self.assertTrue((ROOT / path).is_file(), path)

    def test_ambiguity_marker_in_templates(self):
        spec = (ROOT / "templates/contract/spec.md.tmpl").read_text()
        self.assertIn("[NEEDS CLARIFICATION:", spec)
        self.assertIn("## Plan", spec)
        self.assertIn("## Tasks", spec)
        self.assertIn("WHEN", spec)  # EARS acceptance
        self.assertIn("SHALL", spec)
        prop = (ROOT / "templates/test/property_test.py.tmpl").read_text()
        self.assertIn("property", prop.lower())

    def test_new_slice_refuses_without_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for d in ("scripts", "templates", "specs", "tests",
                      "wp-content/plugins"):
                (tmp / d).mkdir(parents=True, exist_ok=True)
            shutil.copytree(ROOT / "templates", tmp / "templates",
                            dirs_exist_ok=True)
            for f in ("new_slice", "scaffold_plugin.sh"):
                shutil.copy(ROOT / f"scripts/{f}", tmp / f"scripts/{f}")
            (tmp / "wp-content/plugins/demo").mkdir(parents=True)
            r = subprocess.run(["bash", "scripts/new_slice", "demo", "99"],
                               cwd=tmp, capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)  # code w/o contract
            r = subprocess.run(["bash", "scripts/new_slice", "demo-two", "98"],
                               cwd=tmp, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertIn("RED", r.stdout)
            self.assertTrue((tmp / "specs/SPEC-98.md").is_file())
            self.assertTrue((tmp / "tests/test_demo_two.py").is_file())


if __name__ == "__main__":
    unittest.main()
