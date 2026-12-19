# Specs

One file per issue that introduces a new feature or contract:
`SPEC-<issue>.md`, added or updated in the same pull request as the
failing test and the implementation.

## Template (copy to SPEC-<issue>.md)
    # SPEC-<issue> <title>
    Risk: high|low
    ## Contract
    - requires-1: <precondition>
    - ensures-1: <guaranteed result>
    - invariants-1: <always true; high risk only>
    - forbidden-1: <must never happen>
    - failure-1: <fail behaviour>; rollback: <undo>; high risk only
    ## Evidence
    | Clause | Evidence |
    |---|---|
    | requires-1 | test:tests/test_<name>.py |
    | ensures-1 | ci:<check-name> |
    | forbidden-1 | probe:<reviewer-probe> |
    ## Metrics
    rework_rounds: unknown
    escaped_defects: unknown
    lead_time: unknown
    tokens: unknown
Validate: python3 scripts/factory/check_contract.py specs/SPEC-<issue>.md
