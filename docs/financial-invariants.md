# Persistent financial invariant suite (dry-run)
Design: out-of-band invariant/adversarial regression suite, updated only
for new financial/auth boundary or escaped defect (escape becomes
permanent test). Builder-visible reference implementation in
scripts/factory/financial_invariants.py proves semantics dry-run;
production suite should live unreadable by builder.
Invariants: wallet conservation + atomic conditional debit (no
double-spend under concurrency), append-only ledger reconciliation
SUM(ledger)=balance, tenant isolation, idempotency key single effect,
webhook HMAC raw-body + timestamp window + event-ID dedupe (replay
rejected), egress block (staging cannot route to live payment/supplier;
allowlist staging only), provisioning state machine
RESERVED->PROVISIONING->FULFILLED|COMPENSATING->REFUNDED with supplier
idempotency + orphan reconciliation (documented, not yet implemented
in WordPress), tamper-evident audit actor/time/reason/before/after.
WordPress implementation requirements: DB transaction SELECT..FOR UPDATE
or conditional UPDATE balance=balance-? WHERE balance>=?, unique
idempotency index, ledger table (never mutable usermeta balance alone),
DISALLOW_FILE_EDIT/MODS, no PHP in uploads, pinned Composer versions.
Unproven: real WooCommerce concurrency, supplier timeout-after-success,
network egress enforcement on shared hosting (needs host/Cloudflare rule).
