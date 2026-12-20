# Blueprint operating rules (#51)

Gemini blueprint adopted as operating rules on current Version 2.
No rebuild; inherited primitives frozen in background.

## Synchronous core (blocks merge/Done), five stages
1. Contract: short issue, EARS, declared areas + hook surface,
   forbidden, failure behaviour, evidence per clause, binary risk
   standard/high, material ambiguity blocks ready.
2. Build + local verify: FIFO, concurrency 1-2, red test first,
   secure scaffold defaults, one local command identical to CI.
3. Deterministic CI + anti-gaming: contract/test/linter weakening
   guards, secret/SAST/dependency/workflow scans, invariants,
   catastrophic guards unconditional.
4. Bounded review: binary routing; standard one AI pass + one
   revision maximum, then human escalation. High: security + human
   policy. Approval binds patch hash + exact head
   (scripts/factory/patch_approval.py); identical patch after rebase
   keeps approval, changed patch re-reviews.
5. Serialized staging: single deploy lock, workflow concurrency
   group staging-deploy-test2 cancel-in-progress false, API smoke,
   UI matrix only on interface change, stateful rollback proof.

## Asynchronous background (never blocks ordinary story)
Dispatcher exception-only, nightly mutation pure financial,
synthetic red-team shadow scoring, invariant refresh from escapes,
metrics aggregation, deep scans, defect hunting quiet queue,
dashboard generation, slow staging heartbeat.

## Risk routing
Binary primary (scripts/factory/binary_risk.py): high path/pattern
routes high, else standard. Numeric scorer shadow only.
Auto-approve OFF until anti-gaming proven, rollback verified,
30-50 shadow stories clean, synthetic traps 100% detected,
any trap <0.30 blocks.

## Health and heartbeat
Static endpoint wp-content/plugins/example-hello/health.txt,
deployed with plugin set, no PHP, no secret values. Routine heartbeat
30-60 minutes, not five-minute homepage PHP. Single HTTP 429 =
unknown, delayed recheck next cycle, no exception noise, no retry
loop. Full Playwright smoke only on deploy.

## Sabotage suite
Five poisoned-PR classes (scripts/factory/sabotage_suite.py):
assertion deleted/skipped, secret-shaped string, linter weakened,
forbidden path without policy, contract clause weakened. Local
detectors tested now; live sabotage PRs after vertical slice
(secrets blocker), none merged, blocking check named.

## Metrics five core (policy/metrics-template.csv)
Lead time ready->smoke split active/wait; all-in cost per Done;
human minutes pre/review/post; first-pass merge rate; gate
catches/false positives + severity escapes. Unknown stays unknown.

## Deferred until evidence
Coordinator expansion, numeric auto-approve, amendment
bureaucracy, medium STRIDE/ASVS mapping, mutation per PR, backend
visual matrix, parallelism beyond two, second staging.

## Smaller-model checkpoint: Plan-Draft-Validate-Revise
Structured issue is checkpoint record: Plan (contract, declared
areas, evidence per clause) -> Draft (builder, red test first) ->
Validate (local CI identical remote, bounded reviewer exact-head +
patch hash) -> Revise (one revision maximum, then human escalation;
revision cap is hard, no loop). Each checkpoint writes structured
fields in issue/PR: stage, head, patch hash, checks, verdict,
metrics row. Smaller model may run Plan/Draft; Validate stays
deterministic gates + reviewer; unknown never PASS.
