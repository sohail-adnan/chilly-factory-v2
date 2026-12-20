# SPEC-43 STRIDE threat profiling
Risk: high
Traceability: issue #43 -> this spec -> PR -> deploy -> smoke
## Contract
- requires-1: WHEN a high or medium slice is specified, it SHALL list trust boundaries, actors, processes, data stores, and flows
- ensures-1: WHEN STRIDE rows are written, each S T R I D E element SHALL name threat, OWASP/ASVS, mitigation, evidence, and residual risk, or N/A with reason
- invariants-1: Validator fails high-risk changed specs missing STRIDE rows or evidence; low risk uses short checklist
- forbidden-1: No N/A without reason, no threat without mitigation or residual owner
- failure-1: WHEN STRIDE is incomplete, CI SHALL fail closed; rollback: revert the PR
## STRIDE
Boundaries: browser | WordPress | supplier/payment webhooks | staging test2
Actors: customer, reseller, admin, supplier, attacker. Processes: login, checkout, provisioning. Stores: wallet, orders, QR material. Flows: webhook, QR delivery.
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | spoofed webhook | ASVS V2 A07 | signature + nonce + capability | test:tests/test_stride.py | low |
| T Tampering | tampered price/wallet | ASVS V5 A03 | server-side price, prepared SQL | ci:fast-security | low |
| R Repudiation | repudiated provisioning | ASVS V7 A09 | audit log, idempotency key | probe:reviewer | medium |
| I Information | QR/secret disclosure | ASVS V9 A02 | secrets by name, HTTPS, noindex | ci:fast-security | low |
| D Denial | login/provisioning DoS | ASVS V11 A04 | rate-limit, caps, circuit breaker | probe:reviewer | medium |
| E Elevation | reseller elevation to admin/supplier | ASVS V4 A01 | capability, supplier isolation | test:tests/test_stride.py | low |
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_stride.py::test_template_and_spec_stride |
| ensures-1 | test:tests/test_stride.py::test_template_and_spec_stride |
| invariants-1 | test:tests/test_stride.py::test_validator_fails_missing_stride |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
