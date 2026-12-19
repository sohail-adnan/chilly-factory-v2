"""Benchmark 2: instant search AJAX handler security contract."""

import pathlib
import unittest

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


if __name__ == "__main__":
    unittest.main()
