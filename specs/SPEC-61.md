# SPEC-61 Safety cycles 16-20 known limits and dead-letter remediation
Risk: high
OWASP: ASVS L2 relevant clauses only
Traceability: issue #61 -> spec -> PR -> deploy -> smoke
Declared areas: scripts/factory, tests, specs
Hook surface: none
## Contract
- requires-1: WHEN secret split with parentheses, detector SHALL block secret-shaped-string with no policy override
- ensures-1: WHEN unsafe loader appears with conditional safe-loader mention or bare alias, detector SHALL block unsafe-code and route high
- invariants-1: WHEN coverage requirement lowered or deleted per key, detector SHALL block test-weakened even if unrelated threshold rises
- forbidden-1: system SHALL NOT touch V1, live, secrets, spend, or silently auto-merge dead-letter work
- failure-1: WHEN dead-letter critical or second failure, remediation SHALL escalate; rollback: revert PR and redeploy prior test2 set
## STRIDE
Boundaries: trust boundaries GitHub CI/human approval; actors builder/reviewer/human, processes CI, data stores repo, flows PR->CI.
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | forged verdict | ASVS V2 | exact-head verdict | probe:reviewer-exact-head | low |
| T Tampering | detector evasion | ASVS V5 | sabotage detector cycles | test:tests/test_safety_cycles2.py | low |
| R Repudiation | denied escalation | ASVS V7 | remediation record | test:tests/test_safety_cycles2.py | low |
| I Information | secret diff | ASVS V4 | secret class no override | test:tests/test_safety_cycles2.py | low |
| D Denial | retry loop | ASVS V11 | bounded remediation backoff | test:tests/test_safety_cycles2.py | low |
| E Elevation | silent auto-merge | ASVS V4 | auto_merge always false | test:tests/test_safety_cycles2.py | low |
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_safety_cycles2.py |
| ensures-1 | test:tests/test_safety_cycles2.py |
| invariants-1 | test:tests/test_safety_cycles2.py |
| forbidden-1 | ci:fast-security |
| failure-1 | test:tests/test_safety_cycles2.py |
## Metrics
tokens: unknown
human_minutes: unknown
cycle_time: unknown
first_pass: unknown
rework_rounds: unknown
escaped_defects: unknown
gate_roi: unknown
lead_time: unknown
