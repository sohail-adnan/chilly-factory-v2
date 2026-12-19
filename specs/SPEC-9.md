# SPEC-9 Contract-proof
Risk: high
## Contract
- requires-1: issue declares risk tier and paths before build
- ensures-1: check_contract.py validates clauses and evidence mapping
- invariants-1: dry-run only, no secrets, isolated pilot
- forbidden-1: weakening a clause to pass without policy-approved
- failure-1: validator fails closed; rollback: revert this PR
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | probe:reviewer-contract-correctness |
| ensures-1 | test:tests/test_check_contract.py |
| invariants-1 | ci:fast-security |
| forbidden-1 | test:tests/test_check_contract.py |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: 1 (CI playwright timeout rerun)
escaped_defects: unknown
lead_time: unknown
tokens: unknown
