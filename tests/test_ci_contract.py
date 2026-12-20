import pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
class TestCiContract(unittest.TestCase):
    def test_dev_ci_runs_contract_validator_with_base_and_labels(self):
        wf = (ROOT / ".github/workflows/dev-ci.yml").read_text()
        self.assertIn("check_contract.py", wf)
        self.assertIn("--base", wf)
        self.assertIn("pull_request.base.sha", wf)
        self.assertIn("policy-approved", wf)
        self.assertIn("labels", wf)
    def test_rename_cannot_evade_base_check(self):
        # rename+weaken: --no-renames lists the source, deletion check fails closed
        for f in (".github/workflows/dev-ci.yml", "bootstrap_factory.sh"):
            self.assertIn("--no-renames", (ROOT / f).read_text(), f)
    def test_bootstrap_mirrors_ci_contract_step(self):
        boot = (ROOT / "bootstrap_factory.sh").read_text()
        self.assertIn("check_contract.py", boot)
        self.assertIn("Contract evidence goals", boot)
if __name__ == "__main__":
    unittest.main()
