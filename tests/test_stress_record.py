import pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class TestStressRecord(unittest.TestCase):
    def test_record_covers_patch_and_staging(self):
        doc=(ROOT/"docs/factory-stress-68.md").read_text()
        for token in ("Patch approval","Staging lock","cancel-in-progress false","unknown"):
            self.assertIn(token, doc)
if __name__=="__main__": unittest.main()
