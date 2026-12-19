"""Benchmark 1: example settings screen security contract."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "wp-content/plugins/example-settings/example-settings.php"


class ExampleSettingsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.php = PLUGIN.read_text() if PLUGIN.exists() else ""

    def test_plugin_file_exists_with_header(self):
        self.assertTrue(PLUGIN.exists(), "plugin file missing")
        self.assertIn("Plugin Name:", self.php)
        self.assertIn("ABSPATH", self.php)

    def test_capability_checked_before_render_and_save(self):
        self.assertGreaterEqual(self.php.count("current_user_can("), 2)
        self.assertIn("manage_options", self.php)

    def test_nonce_verified_on_save_and_field_rendered(self):
        self.assertIn("wp_verify_nonce(", self.php)
        self.assertIn("wp_nonce_field(", self.php)
        self.assertIn("sanitize_text_field", self.php)
        self.assertIn("wp_unslash", self.php)

    def test_output_escaped(self):
        self.assertIn("esc_html(", self.php)
        self.assertIn("esc_attr(", self.php)

    def test_no_forbidden_patterns(self):
        for bad in ("var_dump", "WP_DEBUG", "$_REQUEST", "eval("):
            self.assertNotIn(bad, self.php)


if __name__ == "__main__":
    unittest.main()
