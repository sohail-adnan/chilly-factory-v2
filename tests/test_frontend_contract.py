"""Red-first tests for SPEC-73 frontend design contract + tokens."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/design/frontend-contract.md"
CSS = ROOT / "wp-content/plugins/example-hello-v2/assets/design-tokens.css"
PHP = ROOT / "wp-content/plugins/example-hello-v2/example-hello-v2.php"
TOKENS = ["--v2-color-bg", "--v2-color-surface", "--v2-color-text",
          "--v2-color-muted", "--v2-color-accent", "--v2-color-border",
          "--v2-color-focus", "--v2-color-error", "--v2-space-1",
          "--v2-space-2", "--v2-space-3", "--v2-radius-1",
          "--v2-font-body", "--v2-font-size-body"]
STATES = [".v2-card", ".v2-card--empty", ".v2-card--loading",
          ".v2-card--error", ":focus-visible", "prefers-color-scheme: dark",
          '[data-theme="dark"]', "prefers-reduced-motion", "@media"]


class TestFrontendContract(unittest.TestCase):
    def test_contract_doc_covers_handoff_and_states(self):
        text = DOC.read_text()
        for needle in ("Stitch", "Figma", "design token", "responsive",
                       "light", "dark", "accessibility", "focus-visible",
                       "reduced-motion", "empty", "loading", "error",
                       "visual acceptance", "Playwright"):
            self.assertIn(needle.lower(), text.lower(), needle)

    def test_tokens_and_states_present(self):
        css = CSS.read_text()
        for token in TOKENS:
            self.assertIn(token + ":", css, token)
        for state in STATES:
            self.assertIn(state, css, state)
        # Dark block redefines core colours, not just a class name.
        dark = css.split("prefers-color-scheme: dark", 1)[1]
        for token in ("--v2-color-bg:", "--v2-color-text:"):
            self.assertIn(token, dark)

    def test_plugin_enqueues_tokens_no_hardcoded_product_data(self):
        php, css = PHP.read_text(), CSS.read_text()
        self.assertIn("wp_enqueue_style", php)
        self.assertIn("design-tokens.css", php)
        self.assertIn("v2-card", php)
        for banned in ("$", "USD", "AED", "price", "destination"):
            self.assertNotIn(banned, css)
        self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}", css.split(".v2-card")[1]),
                          "component rules must use tokens, not raw hex")


if __name__ == "__main__":
    unittest.main()
