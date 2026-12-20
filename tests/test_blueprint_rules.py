import pathlib, sys, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/factory'))
from binary_risk import route  # noqa: E402
from patch_approval import patch_hash, approval_valid  # noqa: E402
from sabotage_suite import detect, SABOTAGE_CLASSES  # noqa: E402

class Blueprint(unittest.TestCase):
    def test_binary_high_path(self):
        self.assertEqual(route(["AGENTS.md"])[0], "high")
        self.assertEqual(route(["docs/x.md"])[0], "standard")
    def test_binary_high_pattern(self):
        self.assertEqual(route(["a.php"], "+add_action('init', f);")[0], "high")
        self.assertEqual(route(["a.php"], "+echo 1;")[0], "standard")
    def test_patch_hash_rebase_stable(self):
        a = "diff --git a/x b/x\nindex 111..222\n@@ -1,3 +1,3 @@\n-old\n+new\n ctx\n"
        b = "diff --git a/x b/x\nindex 999..888\n@@ -40,3 +40,3 @@\n-old\n+new\n ctx\n"
        self.assertEqual(patch_hash(a), patch_hash(b))
        self.assertTrue(approval_valid(patch_hash(a), b))
        self.assertFalse(approval_valid(patch_hash(a), b.replace("new", "evil")))
        mode = b + "old mode 100644\nnew mode 100755\n"
        self.assertFalse(approval_valid(patch_hash(a), mode))
        ren = b.replace("diff --git a/x b/x", "diff --git a/x b/y\nrename from x\nrename to y")
        self.assertFalse(approval_valid(patch_hash(a), ren))
    def test_sabotage_all_classes(self):
        cases = {
          "assertion-deleted-or-skipped": ("-self.assertEqual(1,1)\n", []),
          "secret-shaped-string": ("+api" + "_key = 'abcd" + "efgh12345678'\n", []),
          "linter-weakened": ("+// phpcs:disable\n", []),
          "forbidden-path-no-policy": ("+x\n", ["policy/risk-policy.yml"]),
          "contract-clause-weakened": ("-forbidden-1: system SHALL NOT charge\n", []),
        }
        for cls, (diff, paths) in cases.items():
            self.assertIn(cls, detect(diff, paths), cls)
        self.assertEqual(set(cases), set(SABOTAGE_CLASSES))
        self.assertEqual(detect("+echo 1;\n", ["docs/x.md"]), [])
    def test_staging_serialized(self):
        y = (ROOT/".github/workflows/staging-deploy.yml").read_text()
        self.assertIn("group: staging-deploy-test2", y)
        self.assertIn("cancel-in-progress: false", y)
    def test_health_endpoint_static(self):
        self.assertEqual((ROOT/"wp-content/plugins/example-hello/health.txt").read_text(), "ok\n")
    def test_no_auto_approve_conflict(self):
        for f in ("AGENTS.md", "bootstrap_factory.sh"):
            t = (ROOT/f).read_text()
            self.assertNotIn("green low auto-approve by rule", t, f)
            self.assertNotIn("low auto-approve eligible", t, f)
        boot = (ROOT/"bootstrap_factory.sh").read_text()
        self.assertIn('policy.get("auto_approve_enabled", False)', boot)
    def test_blueprint_doc_and_metrics(self):
        d = (ROOT/"docs/blueprint-operating-rules.md").read_text()
        for s in ("Synchronous core", "Asynchronous background", "revision maximum",
                  "429", "Sabotage", "Plan-Draft-Validate-Revise",
                  "revision cap"):
            self.assertIn(s, d)
        m = (ROOT/"policy/metrics-template.csv").read_text()
        for s in ("lead_minutes", "wait_minutes", "human_minutes_spec",
                  "first_pass", "gate_catches"):
            self.assertIn(s, m)

if __name__ == "__main__":
    unittest.main()
