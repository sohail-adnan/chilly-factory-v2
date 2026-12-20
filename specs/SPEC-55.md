# SPEC-55 PR52 post-merge FAIL guardrail fixes
Risk: high
OWASP: ASVS L2 relevant clauses only; baseline in scaffold/static policy/owasp.json
Traceability: issue #55 -> this spec -> PR -> deploy -> smoke
Declared areas: scripts/factory, tests, specs
Hook surface: none added; binary routing disqualifies WP/Woo hooks to high
## Contract
- requires-1: WHEN patch approval is checked, the system SHALL bind patch hash and exact head, and a binary content change SHALL invalidate approval
- ensures-1: WHEN a diff touches payment, supplier, pricing, checkout, provisioning or provider paths or canonical provider, provisioning, eval or raw-SQL forms, binary routing SHALL route high
- ensures-2: WHEN a diff contains canonical sabotage forms, the sabotage detector SHALL flag secret, contract-weakening, linter-weakening, test-skip and protected-path classes
- invariants-1: WHEN routing or detection runs, auto-approve SHALL stay OFF in shadow mode
- forbidden-1: The system SHALL NOT enable auto-approve, touch V1 or live, or make real charges or provisioning
- failure-1: WHEN a canonical form is missed, tests SHALL fail closed; rollback: revert PR, redeploy prior test2 plugin set
## STRIDE
Boundaries: trust boundaries GitHub CI/staging/human approval; actors builder/reviewer/human, processes CI/deploy, data stores repo/test2, flows PR->CI->deploy->smoke. N/A needs reason.
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | forged or replayed approval | ASVS V2 | patch hash plus exact-head binding, binary included | test:tests/test_blueprint_rules.py::test_patch_binary_and_head_binding | low |
| T Tampering | gate weakening | ASVS V5 | sabotage canonical-form detectors | test:tests/test_blueprint_rules.py::test_sabotage_canonical_forms | low |
| R Repudiation | denied approval | ASVS V7 | verdict comment exact head | probe:reviewer-exact-head | low |
| I Information | secret in diff | ASVS V4 | secret canonical-form detector, gitleaks | test:tests/test_blueprint_rules.py::test_sabotage_canonical_forms | low |
| D Denial | staging contention | ASVS V11 | serialized deploy lock unchanged | test:tests/test_blueprint_rules.py::test_staging_serialized | medium |
| E Elevation | low route for sensitive code | ASVS V4 | binary high path and pattern routing | test:tests/test_blueprint_rules.py::test_binary_high_sensitive_paths_forms | low |
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_blueprint_rules.py::test_patch_binary_and_head_binding |
| ensures-1 | test:tests/test_blueprint_rules.py::test_binary_high_sensitive_paths_forms |
| ensures-2 | test:tests/test_blueprint_rules.py::test_sabotage_canonical_forms |
| invariants-1 | test:tests/test_blueprint_rules.py::test_no_auto_approve_conflict |
| forbidden-1 | ci:fast-security |
| failure-1 | test:tests/test_blueprint_rules.py::test_sabotage_canonical_forms |
## Metrics
tokens: unknown
human_minutes: unknown
cycle_time: unknown
first_pass: unknown
rework_rounds: 1
escaped_defects: 0
gate_roi: unknown
lead_time: unknown
