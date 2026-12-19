# Product and Engineering Backlog
<!-- The proactive hunter promotes the top unchecked item into a ready
     issue only when the ready queue is below its cap of 6. -->

- [ ] Benchmark 1: example plugin settings screen with nonce, capability
  check, escaping, and a failing-first test.
  Paths: wp-content/plugins/example-settings, tests/test_example_settings.py
- [ ] Benchmark 2: destination-style instant search filter with
  Playwright coverage on a local fixture page.
  Paths: wp-content/plugins/example-search, scripts/qa_gate.mjs
- [ ] Benchmark 3: checkout dry-run guardrail test proving no live
  provisioning or payment call is made in dry-run mode.
  Paths: tests/test_checkout_guardrail.py
