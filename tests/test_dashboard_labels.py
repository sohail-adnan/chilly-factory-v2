"""Issue 11: dashboard count labels must say what is counted."""
import pathlib
import unittest

HTML = (pathlib.Path(__file__).resolve().parents[1]
        / "docs" / "dashboard" / "index.html").read_text()


class DashboardLabelsTest(unittest.TestCase):
    def test_count_labels_are_spelled_out(self):
        for label in (
            "Delivery counts",
            "Issues ready to build (count)",
            "Open pull requests (count)",
            "Issues needing a human decision (count)",
            "Counts are numbers of issues or pull requests",
            "Telemetry updated:",
        ):
            self.assertIn(label, HTML)
        for vague in ('"Ready queue"', '"Open PRs"', '"Needs human"',
                      "DOC - Delivery", "SOC - Security", '"Prod gate"'):
            self.assertNotIn(vague, HTML)

    def test_telemetry_wiring_unchanged(self):
        for token in ('id="meta"', 'id="doc"', 'id="soc"',
                      "d.doc.ready_queue", "d.doc.open_prs",
                      "d.doc.needs_human", "d.soc.gates_enforced",
                      "d.soc.prod_human_approval", "d.generated_at_utc",
                      "d.environment", 'fetch("./telemetry.json?t="'):
            self.assertIn(token, HTML)

    def test_no_markup_string_insertion(self):
        self.assertNotIn("innerHTML", HTML)
        self.assertIn("textContent", HTML)


if __name__ == "__main__":
    unittest.main()
