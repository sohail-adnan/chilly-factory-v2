# SPEC-36 OWASP ASVS baseline machine enforcement
Risk: high
Traceability: issue #36 -> this spec -> PR -> deploy -> smoke
## Contract
- requires-1: WHEN a story is created, it SHALL declare OWASP ASVS level L1, L2, or selected L3 by sensitivity
- ensures-1: WHEN CI runs, policy/owasp.json SHALL map ASVS and Top 10 to contract clauses, scaffold defaults, CI tools, and behavioural tests with PASS, FAIL, or UNKNOWN evidence
- invariants-1: UNKNOWN evidence blocks merge; exceptions require policy-approved label and an expiry date
- forbidden-1: No spreadsheet policy, no L2 or L3 test burden on low-risk stories, no unmapped sensitive surface
- failure-1: WHEN policy or template citation is missing, the validator SHALL fail closed; rollback: revert the PR
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_owasp_policy.py::test_policy_levels_and_mappings |
| ensures-1 | test:tests/test_owasp_policy.py::test_policy_levels_and_mappings |
| invariants-1 | test:tests/test_owasp_policy.py::test_unknown_blocks_and_exceptions_expire |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
