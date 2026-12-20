import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "factory"))
from check_plugin_contract import check_tree  # noqa: E402


def scaffold(cwd, *args):
    return subprocess.run(
        ["bash", str(ROOT / "scripts/scaffold_plugin.sh"), *args],
        cwd=cwd, capture_output=True, text=True)


class TestScaffold(unittest.TestCase):
    def make_tree(self, tmp):
        for d in ("scripts/templates/plugin", "specs", "tests",
                  "wp-content/plugins"):
            (Path(tmp) / d).mkdir(parents=True, exist_ok=True)
        shutil.copytree(ROOT / "scripts/templates/plugin",
                        Path(tmp) / "scripts/templates/plugin",
                        dirs_exist_ok=True)
        shutil.copy(ROOT / "scripts/scaffold_plugin.sh",
                    Path(tmp) / "scripts/scaffold_plugin.sh")

    def test_scaffold_creates_spec_test_and_secure_plugin(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make_tree(tmp)
            r = scaffold(tmp, "demo-widget", "99")
            self.assertEqual(r.returncode, 0, r.stderr)
            plugin = Path(tmp, "wp-content/plugins/demo-widget/"
                          "demo-widget.php").read_text()
            for token in ("wp_verify_nonce", "current_user_can", "esc_html",
                          "esc_attr", "ABSPATH", "sanitize_text_field",
                          "wp_unslash"):
                self.assertIn(token, plugin)
            self.assertNotIn("__SLUG__", plugin)
            spec = Path(tmp, "specs/SPEC-99.md").read_text()
            self.assertIn("Risk: high", spec)
            test = Path(tmp, "tests/test_demo_widget.py").read_text()
            self.assertIn("demo-widget", test)
            # Generated test passes; gate accepts the scaffolded tree.
            r = subprocess.run([sys.executable, "-m", "unittest",
                                "tests.test_demo_widget"],
                               cwd=tmp, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(check_tree(Path(tmp)), [])

    def test_scaffold_rejects_traversal_and_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make_tree(tmp)
            for bad in ("../evil", "Demo", "a/b", "-x", "x_y"):
                self.assertNotEqual(scaffold(tmp, bad, "99").returncode, 0)
            self.assertNotEqual(scaffold(tmp, "ok-slug", "x").returncode, 0)
            self.assertEqual(scaffold(tmp, "ok-slug", "99").returncode, 0)
            self.assertNotEqual(scaffold(tmp, "ok-slug", "98").returncode, 0)

    def test_gate_fails_plugin_without_spec_or_test(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.make_tree(tmp)
            p = Path(tmp, "wp-content/plugins/orphan")
            p.mkdir(parents=True)
            (p / "orphan.php").write_text("<?php // orphan\n")
            errors = check_tree(Path(tmp))
            self.assertTrue(any("orphan" in e and "spec" in e
                                for e in errors), errors)
            self.assertTrue(any("orphan" in e and "test" in e
                                for e in errors), errors)

    def test_gate_passes_current_repo(self):
        self.assertEqual(check_tree(ROOT), [])

    def test_ci_and_local_ci_run_gate(self):
        self.assertIn("check_plugin_contract.py",
                      (ROOT / ".github/workflows/dev-ci.yml").read_text())
        self.assertIn("check_plugin_contract.py",
                      (ROOT / "scripts/local_ci.sh").read_text())

    def test_bootstrap_mirrors_scaffold(self):
        boot = (ROOT / "bootstrap_factory.sh").read_text()
        for marker in ("EOF_SCAFFOLD", "EOF_PLUGIN_GATE", "EOF_TPL_PHP",
                       "EOF_TPL_SPEC", "EOF_TPL_TEST"):
            self.assertIn(marker, boot)


if __name__ == "__main__":
    unittest.main()
