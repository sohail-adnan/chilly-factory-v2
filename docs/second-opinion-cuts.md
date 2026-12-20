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

## Gemini equilibrium (accepted)
- Cheap catastrophic guards unconditional, never ROI-cut: secret scan,
  contract weakening guard, dry-run/egress guard, tenant isolation,
  atomic debit + unique idempotency, webhook signature/replay,
  branch protection, exact-head verdict. ROI review applies only to
  slow/noisy heuristic gates (mutation, broad SAST rules, visual matrix).
- Freeze primitives, do not rip out: lease/fencing/heartbeat/dead-letter
  code stays dormant/low-concurrency; no expansion, no removal churn.
- First real slice must include atomic conditional debit or row lock,
  DB unique idempotency key, minimal append-only ledger. Full outbox,
  compensation and orphan reconciliation deferred until supplier slice.
- Synthetic shadow calibration: 15-25 red-team trap PRs (hook injection,
  SQL, options/meta, capability/nonce removal, REST/AJAX, tenant leak,
  double-spend, webhook replay). Any trap scoring <0.30 blocks
  auto-approve enablement, regardless of real-PR calibration.
- Stateful rollback proof before CI auto-deploy unblock: schema change +
  wp_options mutation deploy, rollback, verify data/options restored or
  forward-fix documented, smoke green. Code-only rollback insufficient.
- Sequence: 1 CI secrets + stateful rollback proof, 2 metering live,
  3 first slice atomic/idempotent/minimal ledger, 4 synthetic shadow
  traps, 5 real backlog load. No step skipped by governance additions.
