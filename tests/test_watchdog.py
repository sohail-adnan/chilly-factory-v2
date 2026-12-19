import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scripts" / "factory"))
from watchdog import reclaim_expired  # noqa: E402

NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)


def lease(agent, age_sec):
    ts = (NOW - timedelta(seconds=age_sec)).isoformat()
    return {"agent": agent, "issue": 1, "heartbeat_at": ts}


class TestWatchdog(unittest.TestCase):
    def test_fresh_kept_expired_reclaimed(self):
        kept, reclaimed = reclaim_expired(
            [lease("a", 30), lease("b", 600)], NOW, ttl_sec=180)
        self.assertEqual([k["agent"] for k in kept], ["a"])
        self.assertEqual(reclaimed[0]["agent"], "b")
        self.assertEqual(reclaimed[0]["reason"], "heartbeat_expired")

    def test_invalid_heartbeat_reclaimed(self):
        kept, reclaimed = reclaim_expired(
            [{"agent": "x", "heartbeat_at": "not-a-date"}], NOW)
        self.assertEqual(kept, [])
        self.assertEqual(reclaimed[0]["reason"], "invalid_heartbeat")


if __name__ == "__main__":
    unittest.main()
