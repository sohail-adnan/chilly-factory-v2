# SPEC-13 Checkout guardrail canonical-shape regression
Risk: high
## Contract
- requires-1: issue 13 declares high risk, the two allowed paths, and policy approval before build
- requires-2: failing canonical-shape regression is written and observed red before any pattern change
- ensures-1: each canonical provider resource call shape is flagged individually by the guardrail
- ensures-2: documentation prose about checkout and provisioning topics stays unflagged
- ensures-3: pre-existing guardrail patterns and naming variants keep flagging with no regression
- invariants-1: dry-run only throughout; no live calls, no credentials, isolated pilot only
- invariants-2: whole-tree scan of the repository stays clean outside excluded generated output
- forbidden-1: weakening or removing an existing pattern or clause to force a green result
- forbidden-2: changes outside the guardrail test and this spec, or over 300 changed lines
- failure-1: guardrail fails closed on any flagged shape; rollback: revert this pull request
## Bypass checklist
- Scan scope whole tree, extensionless and odd suffixes, NUL prefix,
  symlinked directories with cycle guard, and credential syntax forms:
  covered by pre-existing tests, unchanged here.
- Naming variants: canonical provider resource shapes added here,
  covering resource creation, capture, confirm, authorize and void
  call forms, verb-first forms, and PHP static resource forms.
- Per-pattern assertions: every canonical shape asserted individually,
  never as an aggregate count over a combined fixture.
- Prose false positives: call-like scoping kept; prose cases extended.
- Documented limits: generic catalogue and bare session nouns, and
  obfuscated, dynamic or encoded calls, stay outside this tripwire;
  it is not proof of safety and complements CI scanners and review.
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | probe:reviewer-contract-correctness |
| requires-2 | probe:reviewer-exact-head |
| ensures-1 | test:tests/test_checkout_guardrail.py::test_canonical_provider_shapes_flagged_individually |
| ensures-2 | test:tests/test_checkout_guardrail.py::test_checkout_prose_not_flagged |
| ensures-3 | test:tests/test_checkout_guardrail.py::test_naming_variants_flagged_individually |
| invariants-1 | ci:fast-security |
| invariants-2 | test:tests/test_checkout_guardrail.py::test_repo_has_no_live_payment_or_provisioning |
| forbidden-1 | probe:secret-scan |
| forbidden-2 | probe:reviewer-exact-head |
| failure-1 | ci:fast-security |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
