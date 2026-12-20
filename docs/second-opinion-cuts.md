# Second-opinion cuts (issue #49)

## Second-opinion cuts (2026-12-20, issue #49)
- coordinator expansion frozen: low-concurrency FIFO queue, GitHub
  merge queue/auto-merge serialises; no new lease/fencing/heartbeat/
  watchdog/dead-letter/circuit-breaker features until measured
  contention on real backlog. Existing code stays, expansion stops.
- Risk auto-approve OFF in shadow mode; allowlist-only design
  (docs, isolated tests, pure CSS/copy, non-PII read-only UI);
  hook surface disqualifiers in policy/risk-policy.yml.
- STRIDE full rows high/new trust boundary only; medium/low checklist.
- ASVS baseline in scaffold/static, not per-story mapping tax.
- Playwright matrix UI-change only (templates/CSS/frontend JS);
  backend/webhook/cron/API PRs use fast API/integration smoke.
- mutation nightly or pure financial packages only, never per-PR glue.
- Contract: declared areas + hook surface, not exact paths; builder
  may adjust inside area with evidence. material ambiguity only
  (money/data/security/external behaviour) blocks ready; implementation
  detail ambiguity builder resolves and records.
- human contract sign-off medium/high batch before build; human
  leverage is contract/architecture, not line-by-line diff reading.
- Persistent financial invariant suite: tests/test_financial_invariants.py
  + docs/financial-invariants.md; every escape becomes a permanent test.
- Metering: policy/metering-schema.json per story; unknown stays unknown.
- Gate ROI: cut gate with zero real catches over 30-50 stories.
