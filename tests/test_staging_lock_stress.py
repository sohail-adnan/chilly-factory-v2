import pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class TestStagingLockStress(unittest.TestCase):
    def test_single_serialized_staging_lock(self):
        wf=(ROOT/".github/workflows/staging-deploy.yml").read_text()
        self.assertIn("group: staging-deploy-test2", wf)
        self.assertIn("cancel-in-progress: false", wf)
        self.assertEqual(wf.count("group: staging-deploy-test2"),1)
    def test_staging_permissions_read_only(self):
        wf=(ROOT/".github/workflows/staging-deploy.yml").read_text()
        self.assertIn("permissions:\n  contents: read", wf)
        self.assertNotIn("contents: write", wf)
if __name__=="__main__": unittest.main()
