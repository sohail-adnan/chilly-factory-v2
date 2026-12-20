# SPEC-41 Risk scoring policy as code
Risk: high
Traceability: issue #41 -> this spec -> PR -> deploy -> smoke
## Contract
- requires-1: WHEN a PR is opened, CI SHALL score it deterministically 0 to 1 from paths, size, spread, history, tests, complexity, public API, and OWASP tier
- ensures-1: WHEN score is under 0.30, route is low auto-approve eligible; 0.30 to 0.79 medium reviewer pool; 0.80 or critical path is high security plus Sohail
- invariants-1: Unknown signal blocks auto-approve; policy is read from the base branch; changing policy in the PR needs policy-approved label
- forbidden-1: No PR changing its own score policy unlabelled; no random sampling except deterministic hash sample of 10 percent of low
- failure-1: WHEN signals are missing, route SHALL NOT auto-approve; rollback: revert the PR
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_risk_score.py::test_bands_and_critical_hard_high |
| ensures-1 | test:tests/test_risk_score.py::test_bands_and_critical_hard_high |
| invariants-1 | test:tests/test_risk_score.py::test_unknown_blocks_and_sample_deterministic |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
