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
LEASES_PATH = Path("runtime/leases.json")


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
            reclaimed.append({**lease, "reason": "heartbeat_expired",
                              "age_sec": round(age)})
        else:
            kept.append(lease)
    return kept, reclaimed


def main():
    leases = []
    if LEASES_PATH.exists():
        leases = json.loads(LEASES_PATH.read_text(encoding="utf-8"))
    kept, reclaimed = reclaim_expired(leases, datetime.now(timezone.utc))
    LEASES_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = LEASES_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(kept, indent=2), encoding="utf-8")
    tmp.replace(LEASES_PATH)
    print(json.dumps({"kept": len(kept), "reclaimed": reclaimed}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
