# SPEC-22 Plugin scaffold and contract gate
Risk: high
## Contract
- requires-1: Builder runs scripts/scaffold_plugin.sh with a valid slug and issue number before writing plugin code
- ensures-1: Scaffold creates the contract spec, a test that fails before the plugin exists, and WPCS boilerplate with nonce, capability, and escaping checks, refusing invalid slugs and overwrites
- ensures-2: CI and local CI fail any plugin PHP whose slug has no matching spec and no matching test
- invariants-1: Every plugin under wp-content/plugins carries a spec and a test; scaffolded code passes php lint and WPCS
- forbidden-1: No scaffold output without nonce, capability, or escaping; no path traversal in slug; protected paths change only with policy-approved label and extra security review
- failure-1: Invalid slug, existing files, or missing spec or test fail closed with a named error; rollback: revert the PR to remove scaffold and gate
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_scaffold.py::test_scaffold_creates_spec_test_and_secure_plugin |
| ensures-1 | test:tests/test_scaffold.py::test_scaffold_creates_spec_test_and_secure_plugin |
| ensures-2 | test:tests/test_scaffold.py::test_gate_fails_plugin_without_spec_or_test |
| invariants-1 | ci:php-wpcs-and-unit |
| forbidden-1 | test:tests/test_scaffold.py::test_scaffold_rejects_traversal_and_overwrite |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
