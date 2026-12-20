import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class CveTrialTest(unittest.TestCase):
    def test_pyyaml_patched(self):
        req = (ROOT / "trial/requirements.txt").read_text()
        m = re.search(r"PyYAML==([0-9.]+)", req)
        self.assertIsNotNone(m)
        version = tuple(int(x) for x in m.group(1).split("."))
        self.assertGreaterEqual(version, (6, 0, 2))

    def test_no_unsafe_loader_or_secret(self):
        src = (ROOT / "trial/cve_trial.py").read_text()
        self.assertNotIn("yaml.load(", src.replace("yaml.safe_load(", ""))
        self.assertNotIn("api_key", src)


if __name__ == "__main__":
    unittest.main()
