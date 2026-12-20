"""Failing-first test for example-hello (SPEC-46).

Written before the plugin: it fails while the plugin file is absent
or lacks nonce, capability, or escaping boilerplate.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "wp-content/plugins/example-hello/example-hello.php"


class TestPlugin(unittest.TestCase):
    def test_plugin_has_security_boilerplate(self):
        text = PLUGIN.read_text()
        for token in ("wp_verify_nonce", "current_user_can",
                      "esc_html", "esc_attr", "ABSPATH"):
            self.assertIn(token, text)
        self.assertIn("Hello from example-hello", text)
        self.assertIn("data-example-hello", text)


if __name__ == "__main__":
    unittest.main()
