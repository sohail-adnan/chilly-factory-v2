# SPEC-12 Contract-proof
Risk: high
Paths: scripts/factory/, tests/, specs/SPEC-12.md
Note: issue #12 declared low risk, escalated to high/full because
scripts/factory/ is a protected path under AGENTS.md.
## Contract
- requires-1: rateLimit.remaining is the integer GitHub API quota count
- ensures-1: remaining 499 halts with halt_quota_low and zero spawns
- ensures-2: remaining exactly 500 proceeds to spawn (halt is below 500)
- ensures-3: remaining 501 proceeds to spawn with quota_remaining echoed
- invariants-1: dry-run isolated pilot, caps unchanged, no secrets committed
- forbidden-1: spawning below 500 or weakening clauses without policy-approved
- failure-1: low quota fails closed with empty spawns; rollback: revert this PR
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | probe:reviewer-contract-correctness |
| ensures-1 | test:tests/test_dispatcher.py::test_quota_boundary_499_halts |
| ensures-2 | test:tests/test_dispatcher.py::test_quota_boundary_500_spawns |
| ensures-3 | test:tests/test_dispatcher.py::test_quota_boundary_501_spawns |
| invariants-1 | ci:fast-security |
| forbidden-1 | test:tests/test_dispatcher.py::test_quota_boundary_499_halts |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: 0
escaped_defects: unknown
lead_time: unknown
tokens: unknown
