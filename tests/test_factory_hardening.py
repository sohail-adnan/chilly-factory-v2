import sys, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/factory"))
from dispatcher import build_plan, report_plan  # noqa: E402
from watchdog import reclaim_expired, watchdog_report  # noqa: E402

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)
HEAD = "a" * 40


def issue(n, paths="", labels=None):
    return {"number": n, "title": f"I{n}",
            "body": f"Paths: {paths}" if paths else "",
            "labels": {"nodes": [{"name": x} for x in (labels or [])]}}


def pr(n, verdict=None, rollup="SUCCESS"):
    comments = [{"body": f"VERDICT {verdict} reviewer head={HEAD}"}] \
        if verdict else []
    return {"number": n, "title": f"PR{n}", "headRefName": "agent/x",
            "headRefOid": HEAD, "labels": {"nodes": []},
            "commits": {"nodes": [{"commit": {
                "statusCheckRollup": {"state": rollup}}}]},
            "comments": {"nodes": comments}}


def data(ready=None, in_progress=None, prs=None, remaining=4000):
    repo = {"readyIssues": {"nodes": ready or []},
            "inProgressIssues": {"nodes": in_progress or []},
            "openPRs": {"nodes": prs or []}}
    return {"rateLimit": {"remaining": remaining}, "repository": repo}


class TestHardening(unittest.TestCase):
    def test_caps_design_staging_and_ready_refill(self):
        ready = [issue(i, f"p/{i}", ["design"]) for i in range(1, 5)]
        ready += [issue(i, f"p/{i}", ["staging"]) for i in range(5, 9)]
        ready += [issue(i, f"p/{i}") for i in range(9, 14)]
        plan = build_plan(data(ready=ready))
        builders = [s for s in plan["spawns"] if s["lane"] == "builder"]
        self.assertEqual(len(builders), 3)  # build cap
        self.assertLessEqual(plan["counts"]["design"], 2)
        self.assertLessEqual(plan["counts"]["staging"], 2)
        self.assertTrue(plan["ready_refill"])  # next eligible listed
        self.assertLessEqual(len(plan["ready_refill"]), 6)
        spawned = {s["issue"] for s in builders}
        self.assertFalse(spawned & set(plan["ready_refill"]))
        self.assertTrue(all(s["ack_required"] and
                            s["heartbeat_ttl_sec"] == 180
                            for s in plan["spawns"]))

    def test_verdict_pass_fail_and_reviewer_spawns(self):
        plan = build_plan(data(prs=[pr(1, "PASS"), pr(2, "FAIL"), pr(3)]))
        by_pr = {s["pr"]: s for s in plan["spawns"]}
        self.assertNotIn(1, by_pr)
        self.assertEqual(by_pr[2]["mode"], "fix_review")
        self.assertEqual(by_pr[2]["lane"], "builder")
        self.assertEqual(by_pr[3]["lane"], "reviewer")
        # Validation cap: at most 3 reviewers.
        plan = build_plan(data(prs=[pr(i) for i in range(1, 8)]))
        self.assertEqual(len([s for s in plan["spawns"]
                              if s["lane"] == "reviewer"]), 3)

    def test_ack_heartbeat_reclaim_and_watchdog(self):
        fresh = (NOW - timedelta(seconds=30)).isoformat()
        stale = (NOW - timedelta(seconds=600)).isoformat()
        leases = [{"issue": 1, "agent": "a", "ack_at": fresh,
                   "heartbeat_at": fresh},
                  {"issue": 2, "agent": "b", "heartbeat_at": stale}]
        plan = build_plan(data(in_progress=[issue(i, f"p/{i}")
                                            for i in (1, 2, 3)]),
                          leases=leases, now=NOW)
        reclaim = {s["issue"] for s in plan["spawns"]
                   if s.get("mode") == "reclaim"}
        self.assertEqual(reclaim, {2, 3})  # stale heartbeat, missing lease
        kept, reclaimed = reclaim_expired(
            [{"agent": "x", "claimed_at": stale, "heartbeat_at": fresh},
             {"agent": "y", "claimed_at": fresh, "ack_at": fresh,
              "heartbeat_at": fresh}], NOW)
        self.assertEqual([k["agent"] for k in kept], ["y"])
        self.assertEqual(reclaimed[0]["reason"], "ack_timeout")

    def test_exception_only_silent_when_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "next_spawn.json"
            plan = {"action": "spawn", "spawns": [], "elapsed_sec": 1}
            self.assertTrue(report_plan(plan, path))
            self.assertFalse(report_plan({**plan, "elapsed_sec": 9}, path))
            self.assertTrue(report_plan(
                {"action": "halt_quota_low", "spawns": []}, path))
            state = Path(tmp) / "watchdog_state.json"
            self.assertIsNone(watchdog_report([], [], state))
            report = watchdog_report(
                [], [{"agent": "x", "reason": "ack_timeout"}], state)
            self.assertEqual(report["reclaimed"][0]["agent"], "x")
            self.assertIsNone(watchdog_report(
                [], [{"agent": "x", "reason": "ack_timeout"}], state))


if __name__ == "__main__":
    unittest.main()
