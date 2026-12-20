# SPEC-23 Dispatcher and watchdog hardening
Risk: high
## Contract
- requires-1: Dispatcher receives ready, in-progress, and open PR data with labels, paths, verdict comments, and optionally leases with ack and heartbeat times
- ensures-1: Caps hold for active, build, validation, ready queue, design, and staging; ready refill lists the next eligible issues beyond spawned builders
- ensures-2: Latest exact-head verdict drives action: PASS spawns nothing, FAIL spawns a builder fix, green without verdict spawns a reviewer; every spawn requires ack within the heartbeat TTL
- ensures-3: In-progress work with missing ack or expired heartbeat is reclaimed for respawn; watchdog reclaims ack timeouts and expired heartbeats
- invariants-1: Reporting is exception-only and silent when unchanged; halts always report
- forbidden-1: No spawn beyond caps, no reviewer respawn after a verdict, no silent reclaim; protected scripts/factory paths change only with policy-approved label and extra security review
- failure-1: Quota or finish-box halt spawns nothing and reports; rollback: revert the PR to restore prior dispatcher and watchdog
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_factory_hardening.py::test_caps_design_staging_and_ready_refill |
| ensures-1 | test:tests/test_factory_hardening.py::test_caps_design_staging_and_ready_refill |
| ensures-2 | test:tests/test_factory_hardening.py::test_verdict_pass_fail_and_reviewer_spawns |
| ensures-3 | test:tests/test_factory_hardening.py::test_ack_heartbeat_reclaim_and_watchdog |
| invariants-1 | test:tests/test_factory_hardening.py::test_exception_only_silent_when_unchanged |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
