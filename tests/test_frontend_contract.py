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
        # Bounded blocks: tokens must be inside the dark media block
        # and the [data-theme="dark"] block, not merely later in file.
        for block in (self._block(css, "@media (prefers-color-scheme: dark)"),
                      self._block(css, '[data-theme="dark"]')):
            for token in ("--v2-color-bg:", "--v2-color-text:",
                          "--v2-color-accent:"):
                self.assertIn(token, block)
        # Mobile breakpoint reduces padding AND font size (contract).
        mobile = self._block(css, "@media (max-width: 640px)")
        self.assertIn("padding:", mobile)
        self.assertIn("font-size:", mobile)

    @staticmethod
    def _block(css, marker):
        start = css.index(marker)
        open_brace = css.index("{", start)
        depth = 0
        for i in range(open_brace, len(css)):
            depth += {"{": 1, "}": -1}.get(css[i], 0)
            if depth == 0:
                return css[open_brace:i + 1]
        raise AssertionError(f"unbalanced block: {marker}")

    @staticmethod
    def _token(block, name):
        return re.search(rf"{re.escape(name)}:\s*(#[0-9a-fA-F]{{6}})",
                         block).group(1)

    @staticmethod
    def _contrast(fg, bg):
        def lum(hex_colour):
            rgb = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            rgb = [c / 12.92 if c <= 0.03928
                   else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
            return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]
        hi, lo = sorted((lum(fg), lum(bg)), reverse=True)
        return (hi + 0.05) / (lo + 0.05)

    def test_accent_contrast_at_least_4_5_both_schemes(self):
        css = CSS.read_text()
        blocks = [self._block(css, ":root"),
                  self._block(css, "@media (prefers-color-scheme: dark)"),
                  self._block(css, '[data-theme="dark"]')]
        for block in blocks:
            accent = self._token(block, "--v2-color-accent")
            for surface in ("--v2-color-bg", "--v2-color-surface"):
                if surface + ":" in block:
                    ratio = self._contrast(accent,
                                           self._token(block, surface))
                    self.assertGreaterEqual(
                        ratio, 4.5, f"{accent} on {surface} = {ratio:.2f}")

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
