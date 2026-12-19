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
from pathlib import Path

HARD_FINISH_SEC = 120
QUOTA_HALT_BELOW = 500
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


def build_plan(data):
    """Pure planning logic, unit-tested without any network access."""
    remaining = data["rateLimit"]["remaining"]
    if remaining < QUOTA_HALT_BELOW:
        return {"action": "halt_quota_low", "quota_remaining": remaining,
                "caps": CAPS, "spawns": []}
    repo = data["repository"]
    open_prs = repo["openPRs"]["nodes"]
    ready = repo["readyIssues"]["nodes"][:CAPS["ready_queue"]]
    in_progress = repo["inProgressIssues"]["nodes"]
    spawns = []

    reviewers = 0
    for pr in open_prs:
        if reviewers >= CAPS["validation"]:
            break
        if "needs-human" in _labels(pr):
            continue
        commits = pr.get("commits", {}).get("nodes", [])
        rollup = None
        if commits:
            rollup = (commits[0]["commit"].get("statusCheckRollup")
                      or {}).get("state")
        head = pr["headRefOid"]
        has_pass = any(
            (c.get("body") or "").splitlines()
            and c["body"].splitlines()[0].strip()
            == f"VERDICT PASS reviewer head={head}"
            for c in pr.get("comments", {}).get("nodes", [])
        )
        if rollup == "SUCCESS" and not has_pass:
            spawns.append({"lane": "reviewer", "pr": pr["number"],
                           "head": head})
            reviewers += 1

    claimed = []
    for issue in in_progress:
        claimed.extend(declared_paths(issue.get("body")))
    builders = len(in_progress)
    active = len(in_progress) + len(open_prs)
    for issue in ready:
        if builders >= CAPS["build"] or active >= CAPS["active"]:
            break
        if "needs-human" in _labels(issue):
            continue
        paths = declared_paths(issue.get("body"))
        if paths and paths_overlap(paths, claimed):
            continue
        spawns.append({"lane": "builder", "mode": "new_issue",
                       "issue": issue["number"], "title": issue["title"],
                       "paths": paths})
        claimed.extend(paths)
        builders += 1
        active += 1

    if not spawns and not open_prs and not ready and not in_progress:
        spawns.append({"lane": "proactive-hunter",
                       "mode": "audit_or_promote_backlog"})
    return {"action": "spawn", "quota_remaining": remaining,
            "caps": CAPS, "spawns": spawns}


def write_plan_atomically(plan, path=Path("runtime/next_spawn.json")):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    tmp.replace(path)
    return path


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
    write_plan_atomically(plan)
    print(json.dumps(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
