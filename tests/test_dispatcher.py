import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scripts" / "factory"))
from dispatcher import (CAPS, build_plan, declared_paths,  # noqa: E402
                        paths_overlap, write_plan_atomically)


def issue(number, paths="", labels=None):
    body = f"Paths: {paths}" if paths else ""
    return {"number": number, "title": f"Issue {number}", "body": body,
            "labels": {"nodes": [{"name": n} for n in (labels or [])]}}


def data(ready=None, in_progress=None, prs=None, remaining=4000):
    return {"rateLimit": {"remaining": remaining},
            "repository": {
                "readyIssues": {"nodes": ready or []},
                "inProgressIssues": {"nodes": in_progress or []},
                "openPRs": {"nodes": prs or []}}}


class TestDispatcher(unittest.TestCase):
    def test_caps_match_approved_values(self):
        self.assertEqual(CAPS, {"active": 9, "build": 3, "validation": 3,
                                "ready_queue": 6, "design": 2, "staging": 2})

    def test_quota_boundary_499_halts(self):
        plan = build_plan(data(ready=[issue(1)], remaining=499))
        self.assertEqual(plan["action"], "halt_quota_low")
        self.assertEqual(plan["quota_remaining"], 499)
        self.assertEqual(plan["spawns"], [])

    def test_quota_boundary_500_spawns(self):
        # Guard halts *below* 500 (AGENTS.md), so exactly 500 proceeds.
        plan = build_plan(data(ready=[issue(1)], remaining=500))
        self.assertEqual(plan["action"], "spawn")
        self.assertEqual(plan["quota_remaining"], 500)
        self.assertEqual([s["issue"] for s in plan["spawns"]], [1])

    def test_quota_boundary_501_spawns(self):
        plan = build_plan(data(ready=[issue(1)], remaining=501))
        self.assertEqual(plan["action"], "spawn")
        self.assertEqual(plan["quota_remaining"], 501)
        self.assertEqual([s["issue"] for s in plan["spawns"]], [1])

    def test_build_cap_and_overlap_guard(self):
        ready = [issue(1, "wp-content/plugins/a"),
                 issue(2, "wp-content/plugins/a/sub"),
                 issue(3, "wp-content/plugins/b"),
                 issue(4, "wp-content/plugins/c"),
                 issue(5, "wp-content/plugins/d")]
        plan = build_plan(data(ready=ready))
        builders = [s for s in plan["spawns"] if s["lane"] == "builder"]
        self.assertEqual([b["issue"] for b in builders], [1, 3, 4])

    def test_in_progress_paths_block_overlap(self):
        plan = build_plan(data(
            ready=[issue(2, "wp-content/themes/x")],
            in_progress=[issue(1, "wp-content/themes/x")]))
        self.assertEqual(plan["spawns"], [])

    def test_paths_parsing_and_overlap(self):
        self.assertEqual(declared_paths("Paths: a/b, c/d"), ["a/b", "c/d"])
        self.assertTrue(paths_overlap(["a/b"], ["a"]))
        self.assertFalse(paths_overlap(["a/b"], ["a/c"]))

    def test_atomic_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runtime" / "next_spawn.json"
            write_plan_atomically({"spawns": []}, path)
            self.assertEqual(json.loads(path.read_text()), {"spawns": []})
            self.assertFalse(path.with_suffix(".json.tmp").exists())


if __name__ == "__main__":
    unittest.main()
