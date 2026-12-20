# SPEC-21 Staging deploy to test2 only
Risk: high
## Contract
- requires-1: Push to main (or manual dispatch) with secret names TEST2_FTP_HOST, TEST2_FTP_USERNAME, TEST2_FTP_PASSWORD, TEST2_FTP_SERVER_DIR, TEST2_URL configured by the owner
- ensures-1: FTPS uploads only wp-content/plugins/example-* files to the test2 server directory, then Playwright smoke passes mobile and desktop, light and dark, hard-refreshed, asserting noindex and a hello marker
- ensures-2: Absent secrets skip deploy and smoke with a notice and a green workflow, and that state is documented as not Done and unproven
- invariants-1: The only staging target is test2.blackbyte.net; Done means merged plus deployed plus smoke passed
- forbidden-1: No deploy to live, chilly.red, test.blackbyte.net, or tandav; no secret values in code, logs, or argv; no unpinned actions; no persisted checkout credentials; protected paths change only with policy-approved label and extra security review
- failure-1: Wrong TEST2_URL host, FTPS error, or smoke failure fails the workflow visibly; rollback: revert the PR, which removes the workflow and stops all staging deploys
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_staging_deploy.py::test_secret_names_only_and_skip_when_absent |
| ensures-1 | test:tests/test_staging_deploy.py::test_ftps_scope_and_smoke_assertions |
| ensures-2 | test:tests/test_staging_deploy.py::test_secret_names_only_and_skip_when_absent |
| invariants-1 | test:tests/test_staging_deploy.py::test_agents_allows_only_test2_and_defines_done |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
