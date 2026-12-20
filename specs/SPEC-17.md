# SPEC-17 Wire example-search AJAX end-to-end
Risk: high
## Contract
- requires-1: Logged-in user, valid nonce from wp_localize_script, ajaxUrl present before any AJAX call is attempted
- ensures-1: Typing 2+ chars debounces 250ms then POSTs action=example_search with q and nonce, renders returned titles as text links
- ensures-2: Empty query restores the full client list with no AJAX request
- invariants-1: Only the latest request may render; stale responses are discarded by sequence guard
- forbidden-1: No nopriv handler, no innerHTML rendering of server data, no secrets or credentials in JS or fixture
- forbidden-2: AJAX failure must never blank the list; client-side filter fallback always applies
- failure-1: On network or HTTP error fall back to client filter; rollback: revert PR, shortcode returns to client-only behaviour
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_instant_search.py::test_js_sends_nonce_and_action |
| ensures-1 | ci:playwright-e2e |
| ensures-2 | ci:playwright-e2e |
| invariants-1 | test:tests/test_instant_search.py::test_js_stale_response_guard |
| forbidden-1 | test:tests/test_instant_search.py::test_js_no_innerhtml |
| forbidden-2 | ci:playwright-e2e |
| failure-1 | probe:reviewer |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
