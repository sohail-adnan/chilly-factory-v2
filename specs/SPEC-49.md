# SPEC-49 Second-opinion cuts (freeze, shadow risk, invariants)
Risk: high
OWASP: ASVS L2 relevant clauses only; baseline in scaffold/static policy/owasp.json
Traceability: issue #49 -> this spec -> PR -> deploy -> smoke
Declared areas: AGENTS.md, policy, scripts/factory, tests, specs, .github, templates
Hook surface: none added; disqualifiers cover WP/Woo hooks
## Contract
- requires-1: WHEN risk scoring runs, the system SHALL keep auto-approve OFF in shadow mode and SHALL require allowlisted category plus no disqualifier for eligibility
- ensures-1: WHEN a diff touches hooks, SQL, options, meta, capability, nonce, REST or AJAX, the system SHALL disqualify low-risk eligibility
- ensures-2: WHEN a medium spec has no new trust boundary, the system SHALL accept a STRIDE checklist; high or new-boundary SHALL require full STRIDE rows
- invariants-1: WHEN wallet operations run concurrently in dry-run tests, the system SHALL conserve funds, reject double-spend, and reconcile ledger to balance
- forbidden-1: The system SHALL NOT enable auto-approve, expand coordinator, touch V1 or live, or make real charges/provisioning
- failure-1: WHEN evidence is unknown, the system SHALL report UNKNOWN and block Done; rollback: revert PR, redeploy prior test2 plugin set
## STRIDE
Boundaries: trust boundaries browser/WordPress/webhook/staging; actors, processes, data stores, flows listed in docs/financial-invariants.md. N/A needs reason.
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | forged webhook | ASVS V2 | HMAC+timestamp+event dedupe | test:tests/test_financial_invariants.py::test_webhook_replay_rejected | low |
| T Tampering | wallet/price tamper | ASVS V5 | atomic conditional debit, ledger | test:tests/test_financial_invariants.py::test_concurrent_double_spend_rejected | low |
| R Repudiation | denied provisioning | ASVS V7 | append-only audit, idempotency | test:tests/test_financial_invariants.py::test_idempotency_key_single_effect | low |
| I Information | tenant data leak | ASVS V4 | tenant isolation | test:tests/test_financial_invariants.py::test_tenant_isolation | low |
| D Denial | queue stall | ASVS V11 | low-concurrency FIFO, caps | probe:reviewer-contract-correctness | medium |
| E Elevation | reseller to admin | ASVS V4 | capability disqualifier, isolation | test:tests/test_financial_invariants.py::test_tenant_isolation | low |
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_second_opinion_cuts.py::test_auto_approve_off_shadow_allowlist |
| ensures-1 | test:tests/test_second_opinion_cuts.py::test_hook_surface_disqualifies |
| ensures-2 | test:tests/test_second_opinion_cuts.py::test_stride_medium_checklist_high_full |
| invariants-1 | test:tests/test_financial_invariants.py::test_ledger_reconciles |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
tokens: unknown
human_minutes: unknown
cycle_time: unknown
first_pass: unknown
rework_rounds: unknown
escaped_defects: unknown
gate_roi: unknown
lead_time: unknown
