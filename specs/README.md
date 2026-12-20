# Specs

One file per issue that introduces a new feature or contract:
`SPEC-<issue>.md`, added or updated in the same pull request as the
failing test and the implementation.

## Template (copy to SPEC-<issue>.md)
    # SPEC-<issue> <title>
    Risk: high|low
    ## Contract
    - requires-1: <caller/issue must prove before build; not a runtime check>
    - ensures-1: <holds on return / when the PR merges>
    - invariants-1: <ghost/model fact kept true throughout; high risk only>
    - forbidden-1: <must never happen; factory addition, cf. never_panics>
    - failure-1: <fail behaviour>; rollback: <undo>; high risk only
    Clauses are evidence goals (adapted from Rattle proof goals,
    https://rattlehandbook.com/guides/contracts): the PR blocks
    unless every clause is proved by its mapped evidence. This is
    evidence, not formal proof.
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
