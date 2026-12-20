# SPEC-30 Constitution, skills routing, templates, new_slice
Risk: high
## Contract
- requires-1: Agent starts any slice in this repo and reads AGENTS.md first
- ensures-1: AGENTS.md is a constitution under 150 lines, commands first, with always, ask, and never boundaries, routing detail to on-demand skills and path-specific instructions
- ensures-2: templates hold plugin, contract, test, and typed domain starters; scripts/new_slice generates contract plus tests plus scaffold and refuses code without contract and red test
- invariants-1: CI-enforced contract exceeds markdown honour: contract, TDD changed-files, WPCS, security, Playwright, and deploy smoke gates stay in CI and local_ci
- forbidden-1: No ambiguity left unmarked in a spec: use [NEEDS CLARIFICATION: question] and block merge until resolved; protected paths change only with policy-approved label and extra security review
- failure-1: Constitution check failure, missing contract, or non-red test blocks the slice; rollback: revert the PR to restore prior AGENTS and scaffold entry points
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_constitution.py::test_agents_constitution_shape |
| ensures-1 | test:tests/test_constitution.py::test_agents_constitution_shape |
| ensures-2 | test:tests/test_constitution.py::test_new_slice_refuses_without_contract |
| invariants-1 | ci:php-wpcs-and-unit |
| forbidden-1 | test:tests/test_constitution.py::test_ambiguity_marker_in_templates |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
