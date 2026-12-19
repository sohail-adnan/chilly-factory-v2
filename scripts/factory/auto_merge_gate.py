#!/usr/bin/env python3
"""Squash-merge agent/* PRs only when every gate passes (fail-closed)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verdict_parser import parse_verdict, verdict_supersedes  # noqa: E402

TRUSTED_AUTHORS = frozenset(
    a.strip() for a in
    os.environ.get("TRUSTED_VERDICT_AUTHORS", "sohail-adnan").split(",")
    if a.strip())
PROTECTED_PREFIXES = (".github/workflows/", "AGENTS.md", "scripts/factory/")
HIGH_RISK_MARKERS = ("payment", "checkout", "provisioning", "provider",
                     "supplier", "pricing")


def evaluate_pr(pr, trusted_authors=TRUSTED_AUTHORS):
    """Return (mergeable, reason). Pure logic, unit-tested."""
    if pr.get("isCrossRepository"):
        return False, "fork_pull_request_never_auto_merges"
    if not pr.get("headRefName", "").startswith("agent/"):
        return False, "not_agent_branch"
    labels = {item["name"] for item in pr.get("labels", [])}
    if "needs-human" in labels:
        return False, "needs_human"
    touched = [f["path"] for f in pr.get("files", [])]
    if (any(p.startswith(PROTECTED_PREFIXES) for p in touched)
            and "policy-approved" not in labels):
        return False, "protected_path_without_policy_approved"
    if (any(marker in p.lower() for p in touched
            for marker in HIGH_RISK_MARKERS)
            and "policy-approved" not in labels):
        return False, "high_risk_path_without_policy_approved"
    checks = pr.get("statusCheckRollup") or []
    if not checks:
        return False, "no_checks"
    for check in checks:
        conclusion = check.get("conclusion") or check.get("state")
        if conclusion != "SUCCESS":
            return False, "checks_not_all_success"
    head = pr["headRefOid"]
    latest = None
    for idx, comment in enumerate(pr.get("comments", [])):
        result = parse_verdict(
            comment.get("body", ""), current_head=head,
            author=(comment.get("author") or {}).get("login", ""),
            trusted_authors=trusted_authors, on_pull_request=True)
        if not result.countable:
            continue
        created = datetime.fromisoformat(
            comment["createdAt"].replace("Z", "+00:00"))
        cid = int(comment.get("databaseId") or idx + 1)
        if verdict_supersedes(latest, comment_id=cid,
                              comment_created_at=created):
            latest = {"verdict_comment_id": cid,
                      "verdict_created_at": created,
                      "verdict": result.verdict}
    if latest is None:
        return False, "no_countable_verdict"
    if latest["verdict"] != "PASS":
        return False, "latest_verdict_fail"
    return True, "ci_green_and_verdict_pass"


def gh_json(args):
    out = subprocess.check_output(["gh", *args], text=True, timeout=30)
    return json.loads(out)


def main():
    prs = gh_json(["pr", "list", "--state", "open", "--json",
                   "number,headRefName,headRefOid,isCrossRepository,"
                   "labels,files,statusCheckRollup,comments"])
    for pr in prs:
        mergeable, reason = evaluate_pr(pr)
        print(f"PR #{pr['number']}: mergeable={mergeable} reason={reason}")
        if mergeable:
            subprocess.check_call(
                ["gh", "pr", "merge", str(pr["number"]),
                 "--squash", "--delete-branch"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
