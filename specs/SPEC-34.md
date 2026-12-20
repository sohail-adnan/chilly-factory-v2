# SPEC-34 Risk-tiered lean governance
Risk: high
Traceability: issue #34 -> this spec -> PR -> deploy -> smoke
## Contract
- requires-1: WHEN a slice is created, the issue SHALL state risk tier, contract clauses, EARS acceptance, and Paths
- ensures-1: WHEN risk is low, the system SHALL require only short contract, generator, local CI, CI, and one reviewer
- ensures-2: WHEN risk is medium, the system SHALL add property tests; WHEN high, only then hidden or mutation tests, security reviewer, and policy-approved label
- invariants-1: Every gate is deterministic, automatic, under about two minutes, and names the measured defect it prevents
- forbidden-1: No gate whose queue or rework cost exceeds its defect cost; no builder reinterpretation of the story contract; [NEEDS CLARIFICATION] blocks the ready label
- failure-1: WHEN a gate fails its budget review, it SHALL be cut or automated; rollback: revert the PR to restore prior governance text
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_lean_governance.py::test_issue_template_is_contract |
| ensures-1 | test:tests/test_lean_governance.py::test_risk_tiers_and_gate_budget |
| ensures-2 | test:tests/test_lean_governance.py::test_risk_tiers_and_gate_budget |
| invariants-1 | test:tests/test_lean_governance.py::test_risk_tiers_and_gate_budget |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
