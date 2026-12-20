# Constitution (lean)
- Story = contract: EARS acceptance, declared areas, forbidden, failure behaviour. Material ambiguity blocks ready.
- Builder: FIFO, concurrency 1-2, red test first, atomic PR, local CI green before PR (scripts/local_ci.sh identical to CI).
- CI deterministic only: contract weakening, test weakening, secret scan, unit tests, PHP lint. Slow/noisy checks async nightly, never block ordinary story.
- Review bounded: standard = 1 reviewer pass + 1 revision, then human. High (money/auth/supplier/workflow) = security review + Sohail policy approval. Approval bound to exact head; new head = fresh verdict.
- Staging serialized single lock, test2 only, smoke asserts version marker, mismatch FAIL. Stateful rollback = downgrade-on-load.
- Async: blockers/dead-letter -> remediation agent: classify, one bounded fix, local re-check, re-enter sync pipeline or escalate human. Never auto-merge.
- Metrics per story: lead ready->smoke, first-pass, rework rounds, tokens, human minutes. Unknown recorded unknown.
- CLI first, MCP only recorded approval, browser last. No secrets in code/chat/logs. V1 paused, live parked, dry-run, auto-approve OFF.
