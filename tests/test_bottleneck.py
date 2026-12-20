import sys, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/factory"))
from watchdog import (circuit_breaker, claim_lease, complete_lease,  # noqa
                      reclaim_expired)

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)


class TestBottleneck(unittest.TestCase):
    def test_claim_fencing_and_idempotent_completion(self):
        leases, lease = claim_lease([], 7, "builder-a", NOW)
        self.assertEqual(lease["attempt"], 1)
        # Duplicate claim while lease fresh is refused (pull-based).
        leases2, dup = claim_lease(leases, 7, "builder-b", NOW)
        self.assertIsNone(dup)
        done, ok = complete_lease(leases, 7, attempt=1)
        self.assertTrue(ok)
        again, ok2 = complete_lease(done, 7, attempt=1)  # duplicate cb
        self.assertTrue(ok2)
        self.assertEqual(again, done)
        _, stale = complete_lease(done, 7, attempt=99)
        self.assertFalse(stale)

    def test_dead_letter_and_circuit_breaker(self):
        stale = (NOW - timedelta(seconds=600)).isoformat()
        leases = [{"issue": 1, "agent": "a", "attempt": 3,
                   "ack_at": stale, "heartbeat_at": stale},
                  {"issue": 2, "agent": "b", "attempt": 1,
                   "ack_at": stale, "heartbeat_at": stale}]
        kept, reclaimed = reclaim_expired(leases, NOW)
        reasons = {r["issue"]: r["reason"] for r in reclaimed}
        self.assertEqual(reasons[1], "dead_letter")
        self.assertEqual(reasons[2], "heartbeat_expired")
        self.assertEqual(circuit_breaker(failures=5, threshold=5), "open")
        self.assertEqual(circuit_breaker(failures=1, threshold=5), "closed")

    def test_stress_kill_pause_duplicate(self):
        # Kill: worker dies (no heartbeat) -> reclaim -> new attempt 2.
        leases, lease = claim_lease([], 9, "w1", NOW)
        later = NOW + timedelta(seconds=600)
        kept, reclaimed = reclaim_expired(leases, later)
        self.assertEqual(reclaimed[0]["issue"], 9)
        leases, lease2 = claim_lease(kept, 9, "w2", later,
                                     prior_attempt=reclaimed[0]["attempt"])
        self.assertEqual(lease2["attempt"], 2)
        # Pause: fresh heartbeat keeps lease; duplicate completion ok.
        kept, reclaimed = reclaim_expired(
            leases, later + timedelta(seconds=30))
        self.assertEqual(len(kept), 1)
        done, ok = complete_lease(kept, 9, attempt=2)
        done2, ok2 = complete_lease(done, 9, attempt=2)
        self.assertTrue(ok and ok2 and done == done2)
        # Stale killed worker cannot complete over fencing attempt 2.
        _, stale_ok = complete_lease(done, 9, attempt=1)
        self.assertFalse(stale_ok)

    def test_agents_codifies_routing(self):
        agents = (ROOT / "AGENTS.md").read_text()
        for phrase in ("merge queue", "dead-letter", "circuit breaker",
                       "fencing", "no agent mesh", "stateless",
                       "reviewer pool", "100-300"):
            self.assertIn(phrase, agents)


if __name__ == "__main__":
    unittest.main()
