# SPEC-40 Bottleneck routing and coordinator leases
Risk: high
Traceability: issue #40 -> this spec -> PR -> deploy -> smoke
## Contract
- requires-1: WHEN work is ready, the coordinator SHALL pull-claim it with a lease, fencing attempt, ack, and heartbeat
- ensures-1: WHEN a lease expires, watchdog SHALL reclaim it; after K attempts it SHALL dead-letter; completion SHALL be idempotent and stale fencing tokens rejected
- invariants-1: Dispatcher is stateless and replaceable; GitHub issues, labels, and state file are queue source of truth; no agent mesh; exception-only reporting
- forbidden-1: No duplicate completion, no stale worker overwriting newer attempt, no reviewer editing gates in same PR
- failure-1: WHEN failures spike, circuit breaker SHALL open and halt spawning; rollback: revert the PR
## STRIDE
Boundaries: trust boundaries coordinator | GitHub | workers. actors: builder, reviewer, security, coordinator. processes: claim, review, merge. data stores: leases, state file. flows: heartbeat, verdict.
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | spoofed webhook | ASVS V2 | verify against GitHub API | test:tests/test_bottleneck.py | low |
| T Tampering | tampered price/wallet state | ASVS V5 | fencing attempt | test:tests/test_bottleneck.py | low |
| R Repudiation | repudiated provisioning | ASVS V7 | audit, idempotent completion | test:tests/test_bottleneck.py | medium |
| I Information | QR/secret disclosure | ASVS V9 | secrets by name | ci:fast-security | low |
| D Denial | login/provisioning DoS, queue flood | ASVS V11 | caps, circuit breaker | test:tests/test_bottleneck.py | medium |
| E Elevation | reseller elevation to admin/supplier | ASVS V4 | capability, policy label | ci:fast-security | low |
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_bottleneck.py::test_claim_fencing_and_idempotent_completion |
| ensures-1 | test:tests/test_bottleneck.py::test_dead_letter_and_circuit_breaker |
| invariants-1 | test:tests/test_bottleneck.py::test_stress_kill_pause_duplicate |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
