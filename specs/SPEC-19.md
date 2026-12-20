# SPEC-19 Contract validator in GitHub CI
Risk: high
## Contract
- requires-1: Pull request changes a specs/SPEC file and checkout has full history so the base version is readable
- ensures-1: CI runs check_contract.py on every changed spec and fails on unmapped or malformed clauses
- ensures-2: Changed spec is compared with its base version through --base so weakening fails CI
- invariants-1: policy-approved label is the only route that permits contract weakening, passed from PR labels
- forbidden-1: No spec deletion, no template injection from labels, no secrets or credentials in the workflow step
- failure-1: Validator failure blocks merge through the required php-wpcs-and-unit check; rollback: revert the PR to restore local-only enforcement
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_ci_contract.py::test_dev_ci_runs_contract_validator_with_base_and_labels |
| ensures-1 | ci:php-wpcs-and-unit |
| ensures-2 | test:tests/test_ci_contract.py::test_dev_ci_runs_contract_validator_with_base_and_labels |
| invariants-1 | probe:reviewer-contract-correctness |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
