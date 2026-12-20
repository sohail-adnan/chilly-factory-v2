# SPEC-63 Vertical slice stateful rollback proof test2
Risk: high
OWASP: ASVS L2 relevant clauses only
Traceability: issue #63 -> spec -> PR -> deploy -> smoke -> rollback -> redeploy
Declared areas: wp-content/plugins/example-hello-v2, scripts/staging_smoke.mjs, tests, specs
Hook surface: plugins_loaded, wp_footer, shortcode v2_hello, send_headers, options example_hello_v2_schema_version/example_hello_v2_marker
## Contract
- requires-1: WHEN plugin loads with stored schema below code schema, system SHALL run forward migration idempotently and set marker at schema 2
- ensures-1: WHEN schema 1 code loads with stored schema 2, system SHALL delete marker and restore stored schema 1 (downgrade-on-load rollback)
- invariants-1: WHEN hello marker renders, system SHALL show escaped code version, stored version and marker state with no secret or personal data
- forbidden-1: system SHALL NOT touch V1, live, payments, provisioning, supplier calls, or print secret values
- failure-1: WHEN smoke schema is unknown or mismatched, smoke SHALL FAIL and story is not Done; rollback: redeploy prior schema code and smoke again
## STRIDE
Boundaries: trust boundaries GitHub CI/staging deploy; actors builder/reviewer/human, processes CI/FTPS/WordPress, data stores wp_options, flows PR->CI->test2.
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | forged verdict | ASVS V2 | exact-head verdict | probe:reviewer-exact-head | low |
| T Tampering | wrong deploy destination | ASVS V5 | scoped FTP account, smoke schema assert | test:tests/test_vertical_slice.py | low |
| R Repudiation | denied rollback | ASVS V7 | deploy run ids recorded | ci:playwright-e2e | low |
| I Information | secret in marker/log | ASVS V4 | marker versions only, secrets by name | test:tests/test_vertical_slice.py | low |
| D Denial | smoke retry loop | ASVS V11 | unknown FAIL, no retry loop | ci:playwright-e2e | low |
| E Elevation | options write abuse | ASVS V4 | fixed option names, no user input | test:tests/test_vertical_slice.py | low |
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_vertical_slice.py |
| ensures-1 | test:tests/test_vertical_slice.py |
| invariants-1 | test:tests/test_vertical_slice.py |
| forbidden-1 | ci:fast-security |
| failure-1 | ci:playwright-e2e |
## Metrics
tokens: unknown
human_minutes: unknown
cycle_time: unknown
first_pass: unknown
rework_rounds: unknown
escaped_defects: unknown
gate_roi: unknown
lead_time: unknown
