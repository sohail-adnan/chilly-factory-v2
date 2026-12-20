# SPEC-53 Gemini mapping
Risk: high
OWASP: ASVS L2 relevant clauses only
Traceability: issue #53 -> spec -> PR -> deploy -> smoke
Declared areas: docs, scripts/factory, .github/workflows/dev-ci.yml, templates/contract, policy, tests, specs
Hook surface: none
## Contract
- requires-1: WHEN mapping Gemini, system SHALL cover sections 1-48 with status and evidence and no additions
- ensures-1: WHEN diff has sabotage class, CI SHALL block and policy override SHALL NOT override secret-shaped class
- invariants-1: WHEN auto-approve conditions unproven, auto-approve SHALL stay OFF
- forbidden-1: system SHALL NOT touch V1, live, secrets, or spend
- failure-1: WHEN gate fails, merge SHALL block; rollback: revert PR and redeploy prior test2 set
## STRIDE
Boundaries: trust boundaries GitHub CI/human approval; actors builder/reviewer/human, processes CI, data stores repo, flows PR->CI.
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | forged verdict | ASVS V2 | exact-head verdict | probe:reviewer-exact-head | low |
| T Tampering | gate weakening | ASVS V5 | sabotage CI gate | test:tests/test_gemini_mapping.py | low |
| R Repudiation | denied approval | ASVS V7 | verdict comment | probe:reviewer-exact-head | low |
| I Information | secret diff | ASVS V4 | secret class no override | test:tests/test_gemini_mapping.py | low |
| D Denial | rate limit | ASVS V11 | rate guard warn | ci:php-wpcs-and-unit | medium |
| E Elevation | policy override abuse | ASVS V4 | secret never overridden | test:tests/test_gemini_mapping.py | low |
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_gemini_mapping.py |
| ensures-1 | test:tests/test_gemini_mapping.py |
| invariants-1 | ci:php-wpcs-and-unit |
| forbidden-1 | ci:fast-security |
| failure-1 | ci:php-wpcs-and-unit |
## Metrics
tokens: unknown
human_minutes: unknown
cycle_time: unknown
first_pass: unknown
rework_rounds: unknown
escaped_defects: unknown
gate_roi: unknown
lead_time: unknown
