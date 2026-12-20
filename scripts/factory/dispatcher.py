#!/usr/bin/env python3
"""Factory dispatcher: one GraphQL query, writes a spawn plan.

Cadence is every 5 minutes with a hard finish box. The dispatcher never
spawns agents itself and has no spawn-hook variable: it atomically
writes runtime/next_spawn.json and prints it, and the Muse coordinator
reads that plan and spawns subagents natively.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HARD_FINISH_SEC = 120
HEARTBEAT_TTL_SEC = 180
ACK_TTL_SEC = 60
QUOTA_HALT_BELOW = 500
COORDINATOR_FROZEN = True  # expansion frozen 2026-12-20 (#49):
# low-concurrency FIFO only until measured contention on real backlog.
CAPS = {
    "active": 9,
    "build": 3,
    "validation": 3,
    "ready_queue": 6,
    "design": 2,
    "staging": 2,
}

GRAPHQL_QUERY = """
query($owner: String!, $name: String!) {
  rateLimit { remaining resetAt }
  repository(owner: $owner, name: $name) {
    readyIssues: issues(first: 20, states: OPEN, labels: ["ready"],
      orderBy: {field: CREATED_AT, direction: ASC}) {
      nodes { number title body labels(first: 10) { nodes { name } } }
    }
    inProgressIssues: issues(first: 20, states: OPEN,
      labels: ["in-progress"]) {
      nodes { number title body labels(first: 10) { nodes { name } } }
    }
    openPRs: pullRequests(first: 20, states: OPEN,
      orderBy: {field: UPDATED_AT, direction: DESC}) {
      nodes {
        number title headRefName headRefOid
        labels(first: 10) { nodes { name } }
        commits(last: 1) {
          nodes { commit { statusCheckRollup { state } } }
        }
        comments(last: 20) { nodes { body } }
      }
    }
  }
}
"""


def declared_paths(body):
    """Parse a 'Paths: a, b' line from an issue body into prefixes."""
    for line in (body or "").splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("paths:"):
            raw = stripped.split(":", 1)[1]
            return [p.strip().strip("/") for p in raw.split(",") if p.strip()]
    return []


def paths_overlap(left, right):
    for a in left:
        for b in right:
            if a == b or a.startswith(b + "/") or b.startswith(a + "/"):
                return True
    return False


def _labels(node):
    return {item["name"] for item in node.get("labels", {}).get("nodes", [])}


def _latest_verdict(pr_node):
    head = pr_node["headRefOid"]
    verdict = None
    for c in pr_node.get("comments", {}).get("nodes", []):
        lines = (c.get("body") or "").splitlines()
        if lines and lines[0].strip() in (
                f"VERDICT PASS reviewer head={head}",
                f"VERDICT FAIL reviewer head={head}"):
            verdict = lines[0].strip().split()[1]
    return verdict


def _spawn(**kw):
    return {**kw, "ack_required": True,
            "heartbeat_ttl_sec": HEARTBEAT_TTL_SEC}


def _lease_stale(lease, now):
    if lease is None:
        return True
    try:
        hb = datetime.fromisoformat(
            str(lease["heartbeat_at"]).replace("Z", "+00:00"))
        if hb.tzinfo is None:
            hb = hb.replace(tzinfo=timezone.utc)
        if (now - hb).total_seconds() > HEARTBEAT_TTL_SEC:
            return True
        if not lease.get("ack_at"):
            claimed = lease.get("claimed_at") or lease["heartbeat_at"]
            ct = datetime.fromisoformat(str(claimed).replace("Z", "+00:00"))
            if ct.tzinfo is None:
                ct = ct.replace(tzinfo=timezone.utc)
            return (now - ct).total_seconds() > ACK_TTL_SEC
    except (KeyError, ValueError):
        return True
    return False


def build_plan(data, leases=None, now=None):
    """Pure planning logic, unit-tested without any network access."""
    remaining = data["rateLimit"]["remaining"]
    if remaining < QUOTA_HALT_BELOW:
        return {"action": "halt_quota_low", "quota_remaining": remaining,
                "caps": CAPS, "spawns": []}
    repo = data["repository"]
    open_prs = repo["openPRs"]["nodes"]
    ready = repo["readyIssues"]["nodes"]
    in_progress = repo["inProgressIssues"]["nodes"]
    spawns, reviewers = [], 0
    builders = len(in_progress)
    counts = {"design": 0, "staging": 0}
    for issue in in_progress:
        for lane in counts:
            if lane in _labels(issue):
                counts[lane] += 1

    for pr_node in open_prs:
        if "needs-human" in _labels(pr_node):
            continue
        verdict = _latest_verdict(pr_node)
        if verdict == "PASS":
            continue
        if verdict == "FAIL":
            if builders < CAPS["build"]:
                spawns.append(_spawn(lane="builder", mode="fix_review",
                                     pr=pr_node["number"],
                                     head=pr_node["headRefOid"]))
                builders += 1
            continue
        commits = pr_node.get("commits", {}).get("nodes", [])
        rollup = None
        if commits:
            rollup = (commits[0]["commit"].get("statusCheckRollup")
                      or {}).get("state")
        if rollup == "SUCCESS" and reviewers < CAPS["validation"]:
            spawns.append(_spawn(lane="reviewer", pr=pr_node["number"],
                                 head=pr_node["headRefOid"]))
            reviewers += 1

    claimed = []
    for issue in in_progress:
        claimed.extend(declared_paths(issue.get("body")))
    if leases is not None and now is not None:
        by_issue = {lease.get("issue"): lease for lease in leases}
        for issue in in_progress:
            if _lease_stale(by_issue.get(issue["number"]), now):
                spawns.append(_spawn(lane="builder", mode="reclaim",
                                     issue=issue["number"],
                                     title=issue["title"],
                                     paths=declared_paths(
                                         issue.get("body"))))

    active = len(in_progress) + len(open_prs)
    refill = []
    for issue in ready:
        if "needs-human" in _labels(issue):
            continue
        paths = declared_paths(issue.get("body"))
        if paths and paths_overlap(paths, claimed):
            continue
        lanes = [lane for lane in counts if lane in _labels(issue)]
        if any(counts[lane] >= CAPS[lane] for lane in lanes):
            continue
        if builders >= CAPS["build"] or active >= CAPS["active"]:
            if len(refill) < CAPS["ready_queue"]:
                refill.append(issue["number"])
            continue
        spawns.append(_spawn(lane="builder", mode="new_issue",
                             issue=issue["number"], title=issue["title"],
                             paths=paths))
        claimed.extend(paths)
        builders += 1
        active += 1
        for lane in lanes:
            counts[lane] += 1

    if not spawns and not open_prs and not ready and not in_progress:
        spawns.append(_spawn(lane="proactive-hunter",
                             mode="audit_or_promote_backlog"))
    counts.update({"build": builders, "validation": reviewers,
                   "active": active})
    return {"action": "spawn", "quota_remaining": remaining,
            "caps": CAPS, "counts": counts, "ready_refill": refill,
            "spawns": spawns}


def write_plan_atomically(plan, path=Path("runtime/next_spawn.json")):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    tmp.replace(path)
    return path


def report_plan(plan, path=Path("runtime/next_spawn.json")):
    """Exception-only: True (report) on change or halt, else silent."""
    old = None
    if Path(path).exists():
        try:
            old = json.loads(Path(path).read_text(encoding="utf-8"))
        except ValueError:
            old = None
    write_plan_atomically(plan, Path(path))
    strip = lambda d: {k: v for k, v in (d or {}).items()  # noqa: E731
                       if k != "elapsed_sec"}
    return str(plan.get("action", "")).startswith("halt") or \
        strip(old) != strip(plan)


def detect_repo():
    repo = os.environ.get("FACTORY_REPO", "").strip()
    if not repo:
        repo = subprocess.check_output(
            ["gh", "repo", "view", "--json", "nameWithOwner",
             "-q", ".nameWithOwner"],
            text=True, timeout=10).strip()
    owner, name = repo.split("/", 1)
    return owner, name


def main():
    start = time.monotonic()
    owner, name = detect_repo()
    out = subprocess.check_output(
        ["gh", "api", "graphql", "-f", f"query={GRAPHQL_QUERY}",
         "-f", f"owner={owner}", "-f", f"name={name}"],
        text=True, timeout=30)
    plan = build_plan(json.loads(out)["data"])
    plan["elapsed_sec"] = round(time.monotonic() - start, 2)
    if plan["elapsed_sec"] > HARD_FINISH_SEC:
        plan = {"action": "halt_finish_box_exceeded",
                "elapsed_sec": plan["elapsed_sec"], "spawns": []}
    if report_plan(plan):
        print(json.dumps(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
