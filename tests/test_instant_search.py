"""Benchmark 2: instant search AJAX handler security contract."""

import pathlib
import unittest

JS = (
    pathlib.Path(__file__).resolve().parent.parent
    / "wp-content/plugins/example-search/search.js"
).read_text(encoding="utf-8")
PHP = (
    pathlib.Path(__file__).resolve().parent.parent
    / "wp-content/plugins/example-search/example-search.php"
).read_text(encoding="utf-8")


class TestInstantSearch(unittest.TestCase):
    def test_ajax_handler_registered_for_logged_in_users(self):
        self.assertIn("add_action( 'wp_ajax_example_search'", PHP)
        self.assertNotIn("wp_ajax_nopriv", PHP)

    def test_ajax_requires_nonce_and_sanitizes_query(self):
        self.assertIn("check_ajax_referer( 'example_search_nonce' )", PHP)
        self.assertIn("wp_create_nonce( 'example_search_nonce' )", PHP)
        self.assertIn("current_user_can( 'read' )", PHP)
        self.assertIn("sanitize_text_field( wp_unslash(", PHP)

    def test_results_escaped_and_post_type_restricted(self):
        self.assertIn("'post_type'      => 'post'", PHP)
        self.assertIn("'post_status'    => 'publish'", PHP)
        self.assertIn("esc_html( get_the_title(", PHP)
        self.assertIn("esc_url( get_permalink(", PHP)

    def test_js_sends_nonce_and_action(self):
        self.assertIn("example_search", JS)
        self.assertIn("_ajax_nonce", JS)
        self.assertIn("ajaxUrl", JS)
        self.assertIn("admin_url( 'admin-ajax.php' )", PHP)

    def test_js_debounced_with_fallback(self):
        self.assertIn("setTimeout", JS)
        self.assertIn("250", JS)
        self.assertIn("catch", JS)

    def test_js_stale_response_guard(self):
        self.assertIn("sequence", JS)

    def test_js_no_innerhtml(self):
        self.assertNotIn("innerHTML", JS)
        self.assertIn("textContent", JS)


if __name__ == "__main__":
    unittest.main()
