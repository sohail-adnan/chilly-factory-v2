import pathlib, sys, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/factory"))
from risk_score import load_policy, score_diff  # noqa
from check_stride import check_spec  # noqa

class Cuts(unittest.TestCase):
    def policy(self): return load_policy(ROOT / "policy/risk-policy.yml")
    def test_auto_approve_off_shadow_allowlist(self):
        p = self.policy()
        self.assertFalse(p["auto_approve_enabled"])
        self.assertEqual(p["mode"], "shadow")
        r = score_diff(p, files=["docs/guide.md"], additions=5, tests_changed=True)
        self.assertFalse(r["auto_approve_eligible"])  # OFF even if allowlisted
        self.assertTrue(r["shadow_eligible"])
        r2 = score_diff(p, files=["wp-content/plugins/x/x.php"], additions=5, tests_changed=True)
        self.assertFalse(r2["shadow_eligible"])  # not allowlisted
    def test_hook_surface_disqualifies(self):
        p = self.policy()
        for diff in ["add_action('woocommerce_checkout', f)", "$wpdb->query($sql)",
                     "update_option('x',1)", "update_user_meta(1,'x',1)",
                     "current_user_can('manage')", "wp_verify_nonce($n)",
                     "register_rest_route('x','/y')", "wp_ajax_foo"]:
            r = score_diff(p, files=["docs/guide.md"], additions=5,
                           tests_changed=True, diff_text=diff)
            self.assertFalse(r["shadow_eligible"], diff)
            self.assertTrue(r["disqualifiers"], diff)
    def test_stride_medium_checklist_high_full(self):
        with tempfile.TemporaryDirectory() as d:
            m = pathlib.Path(d)/"m.md"; m.write_text("# S\nRisk: medium\nSTRIDE checklist: S/T/R/I/D/E reviewed\n")
            self.assertEqual(check_spec(m), [])
            h = pathlib.Path(d)/"h.md"; h.write_text("# S\nRisk: high\nSTRIDE checklist: x\n")
            self.assertTrue(check_spec(h))
            b = pathlib.Path(d)/"b.md"; b.write_text("# S\nRisk: medium\nnew trust boundary: webhook\nSTRIDE checklist: x\n")
            self.assertTrue(check_spec(b))
    def test_docs_freeze_and_metering(self):
        agents = (ROOT/"AGENTS.md").read_text()
        for token in ["coordinator expansion frozen", "low-concurrency FIFO",
                      "auto-approve OFF", "shadow", "allowlist",
                      "human contract sign-off", "material ambiguity",
                      "declared areas", "hook surface",
                      "Playwright matrix UI-change only",
                      "mutation nightly", "ASVS baseline in scaffold"]:
            self.assertIn(token, agents)
        schema = (ROOT/"policy/metering-schema.json").read_text()
        for token in ["tokens_total","human_minutes","cycle_time_minutes",
                      "first_pass","rework_rounds","escaped_defects","gate_roi"]:
            self.assertIn(token, schema)
if __name__ == "__main__": unittest.main()

class Equilibrium(unittest.TestCase):
    def test_equilibrium_rules(self):
        doc = (ROOT/"docs/second-opinion-cuts.md").read_text()
        for token in ["catastrophic guards unconditional",
                      "ROI review applies only", "Freeze primitives, do not rip out",
                      "15-25 red-team trap", "Any trap scoring <0.30",
                      "Stateful rollback proof", "schema change",
                      "wp_options", "atomic conditional debit",
                      "unique idempotency", "minimal append-only ledger",
                      "Full outbox"]:
            self.assertIn(token, doc)
