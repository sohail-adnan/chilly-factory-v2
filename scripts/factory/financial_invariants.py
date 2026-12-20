#!/usr/bin/env python3
"""Dry-run reference semantics for persistent financial invariants.

Models atomic conditional debit, append-only ledger, tenant isolation,
idempotency, webhook HMAC/replay, egress allowlist. Not WordPress code;
WP implementation must use DB transactions/unique keys (see docs).
"""
import hashlib, hmac, threading
from urllib.parse import urlparse

class Wallet:
    def __init__(self):
        self._lock = threading.Lock(); self._ledger = []; self._seen = {}
    def _apply(self, tenant, delta, key):
        with self._lock:
            if key in self._seen: return self._seen[key]
            bal = sum(d for t, d, _ in self._ledger if t == tenant)
            ok = bal + delta >= 0
            if ok: self._ledger.append((tenant, delta, key))
            self._seen[key] = ok; return ok
    def credit(self, tenant, amount, key):
        assert amount > 0; return self._apply(tenant, amount, key)
    def debit(self, tenant, amount, key):
        assert amount > 0; return self._apply(tenant, -amount, key)
    def balance(self, tenant):
        return sum(d for t, d, _ in self._ledger if t == tenant)
    def reconcile(self, tenant):
        return self.balance(tenant) == sum(
            d for t, d, _ in self._ledger if t == tenant) and self.balance(tenant) >= 0
    @staticmethod
    def orders_for(tenant, orders):
        return [o for o in orders if o.get("tenant") == tenant]

class WebhookGuard:
    def __init__(self, secret, tolerance=300):
        self.secret = secret.encode(); self.tolerance = tolerance; self._events = set()
    def sign(self, body, ts):
        return hmac.new(self.secret, str(ts).encode()+b"."+body, hashlib.sha256).hexdigest()
    def verify(self, body, signature, ts, now):
        if abs(now - ts) > self.tolerance: return False
        if not hmac.compare_digest(signature, self.sign(body, ts)): return False
        event = hashlib.sha256(body).hexdigest()
        if event in self._events: return False
        self._events.add(event); return True

def egress_allowed(url, allow_hosts=("test2.example",)):
    host = urlparse(url).hostname or ""
    return host in allow_hosts
