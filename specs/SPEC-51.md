# SPEC-51 Blueprint operating rules
Risk: high
OWASP: ASVS L2 relevant clauses only; baseline in scaffold/static policy/owasp.json
Traceability: issue #51 -> this spec -> PR -> deploy -> smoke
Declared areas: AGENTS.md, bootstrap_factory.sh, docs, policy, scripts/factory, tests, specs, .github/workflows/staging-deploy.yml, wp-content/plugins/example-hello
Hook surface: none added; binary routing disqualifies WP/Woo hooks to high
## Contract
- requires-1: WHEN a diff touches high path or pattern, the system SHALL route binary high, otherwise standard, and numeric score SHALL stay shadow only with auto-approve OFF
- ensures-1: WHEN review fails after one revision, the system SHALL escalate to human and SHALL NOT loop
- ensures-2: WHEN approval binds patch hash, identical patch after rebase SHALL keep approval and changed patch SHALL invalidate it
- invariants-1: WHEN staging deploy runs, it SHALL be serialized with cancel-in-progress false
- forbidden-1: The system SHALL NOT enable auto-approve, touch V1 or live, or make real charges/provisioning
- failure-1: WHEN health probe returns single 429, state SHALL be unknown, never PASS; rollback: revert PR, redeploy prior test2 plugin set
## STRIDE
Boundaries: trust boundaries GitHub CI/staging/human approval; actors builder/reviewer/human, processes CI/deploy, data stores repo/test2, flows PR->CI->deploy->smoke. N/A needs reason.
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | forged verdict | ASVS V2 | exact-head + patch hash binding | test:tests/test_blueprint_rules.py::test_patch_hash_rebase_stable | low |
| T Tampering | gate weakening | ASVS V5 | sabotage detectors, anti-gaming | test:tests/test_blueprint_rules.py::test_sabotage_all_classes | low |
| R Repudiation | denied approval | ASVS V7 | verdict comment exact head | probe:reviewer-exact-head | low |
| I Information | secret in diff | ASVS V4 | secret-shape detector, gitleaks | test:tests/test_blueprint_rules.py::test_sabotage_all_classes | low |
| D Denial | staging contention | ASVS V11 | serialized deploy lock | test:tests/test_blueprint_rules.py::test_staging_serialized | medium |
| E Elevation | low route for hook code | ASVS V4 | binary high pattern routing | test:tests/test_blueprint_rules.py::test_binary_high_pattern | low |
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_blueprint_rules.py::test_binary_high_path |
| ensures-1 | test:tests/test_blueprint_rules.py::test_blueprint_doc_and_metrics |
| ensures-2 | test:tests/test_blueprint_rules.py::test_patch_hash_rebase_stable |
| invariants-1 | test:tests/test_blueprint_rules.py::test_staging_serialized |
| forbidden-1 | ci:fast-security |
| failure-1 | test:tests/test_blueprint_rules.py::test_health_endpoint_static |
## Metrics
tokens: unknown
human_minutes: unknown
cycle_time: unknown
first_pass: unknown
rework_rounds: unknown
escaped_defects: unknown
gate_roi: unknown
lead_time: unknown
