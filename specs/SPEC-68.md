# SPEC-68 PHPStan synchronous gate and 3-PR stress
Risk: high
OWASP: ASVS L1 baseline, L2 relevant clauses only
Traceability: issue #68 -> spec -> PR -> deploy test2 -> smoke -> 3-PR stress
Declared areas: composer.json, phpstan.neon.dist, scripts/local_ci.sh, .github/workflows/dev-ci.yml, bootstrap_factory.sh, wp-content, tests, specs, docs
Hook surface: none new; existing plugin hooks unchanged
## Contract
- requires-1: WHEN local CI or GitHub Actions php job runs, system SHALL run PHPStan level 6 or higher on wp-content and SHALL fail the job on any finding
- ensures-1: WHEN PHPStan reports a finding in existing plugin code, builder SHALL fix the code; no baseline, ignoreErrors, or level reduction SHALL be used to reach green
- invariants-1: WHEN bootstrap regenerates the factory, generated composer, local CI, dev CI and PHPStan config SHALL carry the same synchronous gate
- forbidden-1: system SHALL NOT touch V1, live, payments, provisioning, supplier calls, or print secret values; auto-approve stays OFF
- failure-1: WHEN PHPStan is missing or errors, gate SHALL FAIL closed; rollback: revert this PR and redeploy prior main to test2, smoke again
## STRIDE
Boundaries: trust boundaries GitHub CI/staging deploy; actors builder/reviewer/security/human, processes local CI/Actions/FTPS/WordPress, data stores repo/wp_options, flows PR->CI->test2.
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | forged verdict | ASVS V2 | exact-head verdict | probe:reviewer-exact-head | low |
| T Tampering | gate weakened for green | ASVS V5 | no baseline/ignore test, policy-approved, security review | test:tests/test_phpstan_gate.py | low |
| R Repudiation | denied gate change | ASVS V7 | PR and run ids recorded | ci:php-wpcs-and-unit | low |
| I Information | secret in logs | ASVS V4 | no secret values, names only | ci:fast-security | low |
| D Denial | slow gate blocks flow | ASVS V11 | level 6 scoped wp-content, memory limit, timeout unchanged | test:tests/test_phpstan_gate.py | low |
| E Elevation | workflow permission creep | ASVS V4 | permissions unchanged read-only | ci:fast-security | low |
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_phpstan_gate.py |
| ensures-1 | ci:php-wpcs-and-unit |
| invariants-1 | test:tests/test_phpstan_gate.py |
| forbidden-1 | ci:fast-security |
| failure-1 | ci:playwright-e2e |
## Metrics
tokens: unknown
human_minutes: unknown
cycle_time: unknown
first_pass: fail (policy label added after CI start; sabotage step)
rework_rounds: unknown
escaped_defects: unknown
gate_roi: unknown
lead_time: unknown
