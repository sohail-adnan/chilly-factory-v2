#!/usr/bin/env python3
"""Watchdog: 60-second lease and heartbeat reclaimer.

Leases live in runtime/leases.json as a list of records with agent,
issue, heartbeat_at (ISO 8601 UTC), and optional worktree. A lease whose
heartbeat is older than the TTL is reclaimed and reported so the
coordinator can reassign the work. Nothing is deleted outside runtime/.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

LEASE_TTL_SEC = 180
ACK_TTL_SEC = 60
STATE_PATH = Path("runtime/watchdog_state.json")
LEASES_PATH = Path("runtime/leases.json")
MAX_ATTEMPTS = 3  # K: dead-letter after K attempts


def _parse(ts):
    dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def reclaim_expired(leases, now, ttl_sec=LEASE_TTL_SEC):
    """Return (kept, reclaimed). Pure logic, unit-tested."""
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    kept, reclaimed = [], []
    for lease in leases:
        try:
            age = (now - _parse(lease["heartbeat_at"])).total_seconds()
        except (KeyError, ValueError):
            reclaimed.append({**lease, "reason": "invalid_heartbeat"})
            continue
        if age > ttl_sec:
            reason = "dead_letter" if int(lease.get("attempt", 1)) \
                >= MAX_ATTEMPTS else "heartbeat_expired"
            reclaimed.append({**lease, "reason": reason,
                              "age_sec": round(age)})
            continue
        if not lease.get("ack_at"):
            try:
                claimed_age = (now - _parse(
                    lease.get("claimed_at")
                    or lease["heartbeat_at"])).total_seconds()
            except (KeyError, ValueError):
                claimed_age = ACK_TTL_SEC + 1
            if claimed_age > ACK_TTL_SEC:
                reclaimed.append({**lease, "reason": "ack_timeout",
                                  "age_sec": round(claimed_age)})
                continue
        kept.append(lease)
    return kept, reclaimed


def claim_lease(leases, issue, agent, now, prior_attempt=0):
    """Pull-based claim. Refuses if a live lease for issue exists.
    Fencing attempt increments past any prior attempt."""
    for lease in leases:
        if lease.get("issue") == issue and not lease.get("completed"):
            try:
                age = (now - _parse(lease["heartbeat_at"])).total_seconds()
            except (KeyError, ValueError):
                age = LEASE_TTL_SEC + 1
            if age <= LEASE_TTL_SEC:
                return leases, None
    attempt = max(prior_attempt,
                  max((int(l.get("attempt", 0)) for l in leases
                       if l.get("issue") == issue), default=0)) + 1
    lease = {"issue": issue, "agent": agent, "attempt": attempt,
             "claimed_at": now.isoformat(), "ack_at": now.isoformat(),
             "heartbeat_at": now.isoformat()}
    return [*leases, lease], lease


def complete_lease(leases, issue, attempt):
    """Idempotent completion; stale fencing attempt rejected."""
    out, ok = [], False
    for lease in leases:
        if lease.get("issue") == issue:
            if int(lease.get("attempt", 0)) != attempt:
                return leases, False
            ok = True
            lease = {**lease, "completed": True}
        out.append(lease)
    return (out, True) if ok else (leases, False)


def circuit_breaker(failures, threshold=5):
    """Open (halt spawning) at threshold consecutive failures."""
    return "open" if failures >= threshold else "closed"


def watchdog_report(kept, reclaimed, state_path=STATE_PATH):
    """Exception-only: report on change/reclaim, None when unchanged."""
    signature = json.dumps(
        {"kept": sorted(str(k.get("agent")) for k in kept),
         "reclaimed": sorted(
             f"{r.get('agent')}:{r.get('reason')}" for r in reclaimed)},
        sort_keys=True)
    state_path = Path(state_path)
    previous = None
    if state_path.exists():
        try:
            previous = json.loads(
                state_path.read_text(encoding="utf-8")).get("signature")
        except ValueError:
            previous = None
    if previous == signature:
        return None
    state_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = state_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps({"signature": signature}), encoding="utf-8")
    tmp.replace(state_path)
    if not reclaimed and previous is None:
        return None  # first sight, nothing wrong: stay silent
    return {"kept": len(kept), "reclaimed": reclaimed, "changed": True}


def main():
    leases = []
    if LEASES_PATH.exists():
        leases = json.loads(LEASES_PATH.read_text(encoding="utf-8"))
    kept, reclaimed = reclaim_expired(leases, datetime.now(timezone.utc))
    LEASES_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = LEASES_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(kept, indent=2), encoding="utf-8")
    tmp.replace(LEASES_PATH)
    report = watchdog_report(kept, reclaimed)
    if report is not None:
        print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
