import sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/factory"))
from check_stride import check_spec  # noqa: E402


class TestStride(unittest.TestCase):
    def test_template_and_spec_stride(self):
        tpl = (ROOT / "templates/contract/spec.md.tmpl").read_text()
        for token in ("STRIDE", "trust boundaries", "actors",
                      "data stores", "spoofed webhook",
                      "tampered price", "repudiated provisioning",
                      "QR/secret disclosure", "DoS",
                      "reseller elevation", "Residual"):
            self.assertIn(token, tpl)
        self.assertEqual(check_spec(ROOT / "specs/SPEC-43.md"), [])

    def test_validator_fails_missing_stride(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "SPEC-99.md"
            p.write_text("# S\nRisk: high\n## Contract\n- requires-1: x\n")
            self.assertTrue(check_spec(p))
            p.write_text("# S\nRisk: low\nSTRIDE checklist: S/T/R/I/D/E "
                         "reviewed, N/A: no auth surface\n")
            self.assertEqual(check_spec(p), [])
            p.write_text("# S\nRisk: high\n## STRIDE\n"
                         "| S Spoofing | t | ASVS | m |  | low |\n")
            self.assertTrue(check_spec(p))  # missing rows/evidence


if __name__ == "__main__":
    unittest.main()
