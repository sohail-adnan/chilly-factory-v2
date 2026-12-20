# SPEC-46 Example Hello (example-hello)
Risk: high
OWASP: ASVS L1 baseline (L2 auth/payment/wallet/supplier/reseller, selected L3 payment/provisioning); cite ASVS/Top10 ID per clause, policy/owasp.json
Traceability: issue #46 -> this spec -> PR -> deploy -> smoke
## Contract
- requires-1: WHEN an administrator with manage_options opens example-hello, the system SHALL require capability before output
- ensures-1: WHEN the form is saved with a valid nonce, the system SHALL write only the sanitized label and SHALL escape all output
- invariants-1: WHEN nonce or capability fails, the system SHALL NOT change state
- forbidden-1: No unauthenticated writes, unescaped output, or secrets; ambiguity marked [NEEDS CLARIFICATION: question] blocks merge
- failure-1: WHEN validation fails, the system SHALL die without writing; rollback: deactivate and delete the example-hello plugin

## STRIDE (full high/medium; low: one STRIDE checklist line)
Boundaries: trust boundaries between browser, WordPress, supplier/
payment webhooks, staging; actors, processes, data stores, flows:
list them here. N/A needs reason (N/A: why).
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | spoofed webhook | ASVS V2 | signature+nonce | test: | low |
| T Tampering | tampered price/wallet | ASVS V5 | server price, prepared SQL | test: | low |
| R Repudiation | repudiated provisioning | ASVS V7 | audit+idempotency | probe: | medium |
| I Information | QR/secret disclosure | ASVS V9 | HTTPS, secrets by name | ci: | low |
| D Denial | login/provisioning DoS | ASVS V11 | rate-limit, caps | probe: | medium |
| E Elevation | reseller elevation to admin/supplier | ASVS V4 | capability, isolation | test: | low |

## Plan
- Smallest slice: scaffolded settings plugin plus hello marker shortcode and footer, deployed by staging-deploy FTPS to test2 only.
- Constitution check: AGENTS.md boundaries, caps, gates, CLI-first.
## Tasks
- [ ] Red test, [ ] implementation, [ ] local_ci, [ ] PR + verdict,
  [ ] deploy to test2 only, [ ] smoke, [ ] rollback path named
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_example_hello.py::test_plugin_has_security_boilerplate |
| ensures-1 | test:tests/test_example_hello.py::test_plugin_has_security_boilerplate |
| invariants-1 | probe:reviewer-contract-correctness |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
