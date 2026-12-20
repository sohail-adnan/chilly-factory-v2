# SPEC-73 Frontend design contract and design tokens
Risk: low
Traceability: issue #73 -> spec -> PR -> deploy -> smoke
Declared areas: docs/design, specs, tests, wp-content/plugins/example-hello-v2
Hook surface: wp_enqueue_scripts style enqueue only; existing shortcode and footer marker gain v2-card class
## Contract
- requires-1: WHEN a frontend slice starts, builder SHALL use named tokens from docs/design/frontend-contract.md and no ad-hoc values in components
- requires-2: WHEN a Stitch concept is approved, it SHALL be rebuilt as named Figma components and variables before code handoff
- ensures-1: WHEN example-hello-v2 renders, it SHALL enqueue design-tokens.css and the marker SHALL carry the v2-card token class
- ensures-2: WHEN viewport is mobile or desktop and scheme is light or dark, tokens SHALL define responsive, dark, focus, reduced-motion, empty, loading and error states
- invariants-1: Token names SHALL stay stable semantic names; renaming a token requires a contract, CSS and test change in the same PR
- forbidden-1: System SHALL NOT hardcode product data in contract, CSS or marker, and SHALL NOT add state-changing handlers or network calls here
- failure-1: WHEN a token or state is missing, tests SHALL fail and merge is blocked; rollback: revert PR, no stored state exists
STRIDE checklist: no new boundary, no input, no state change, escaped existing marker, style file only.
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_frontend_contract.py |
| requires-2 | test:tests/test_frontend_contract.py |
| ensures-1 | test:tests/test_frontend_contract.py |
| ensures-2 | ci:playwright-e2e |
| invariants-1 | test:tests/test_frontend_contract.py |
| forbidden-1 | test:tests/test_frontend_contract.py |
| failure-1 | ci:php-wpcs-and-unit |
## Metrics
rework_rounds: 0
escaped_defects: unknown
lead_time: unknown
tokens: unknown
human_minutes: unknown
first_pass: unknown
