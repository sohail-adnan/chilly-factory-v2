#!/usr/bin/env python3
"""File deduplicated ready,bug issues, capped per UTC day (not per run)."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

TITLE_PREFIX = "[BugSweep:"
SECURITY_MARKERS = ("security", "owasp", "xss", "sqli", "injection",
                    "csrf", "auth", "secret", "vulnerab", "crypto")


def is_publicly_fileable(finding):
    """Only generic quality findings may become public issues.

    Security findings are never filed publicly: that would disclose a
    vulnerability before a fix exists. They are counted and suppressed;
    report them privately per SECURITY.md.
    """
    check_id = str(finding.get("check_id", "")).lower()
    return not any(marker in check_id for marker in SECURITY_MARKERS)


def finding_title(finding):
    check_id = finding.get("check_id", "semgrep-rule")
    path = finding.get("path", "unknown")
    line = finding.get("start", {}).get("line", 0)
    sig = hashlib.sha256(f"{check_id}:{path}:{line}".encode()).hexdigest()[:8]
    return f"{TITLE_PREFIX}{sig}] {check_id} in {path}:{line}"


def count_filed_today(existing_issues, today):
    """Count BugSweep issues already created on this UTC date."""
    count = 0
    for issue in existing_issues:
        if not issue.get("title", "").startswith(TITLE_PREFIX):
            continue
        created = issue.get("createdAt", "")
        try:
            created_date = datetime.fromisoformat(
                created.replace("Z", "+00:00")).astimezone(
                    timezone.utc).date()
        except ValueError:
            continue
        if created_date == today:
            count += 1
    return count


def plan_filings(findings, existing_issues, today, max_daily=2):
    """Return findings to file now. Pure logic, unit-tested."""
    budget = max_daily - count_filed_today(existing_issues, today)
    if budget <= 0:
        return []
    existing_titles = {i.get("title") for i in existing_issues}
    planned = []
    for finding in findings:
        if len(planned) >= budget:
            break
        if not is_publicly_fileable(finding):
            continue
        if finding_title(finding) in existing_titles:
            continue
        planned.append(finding)
    return planned


def gh_json(args):
    out = subprocess.check_output(["gh", *args], text=True, timeout=30)
    return json.loads(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--semgrep", required=True)
    parser.add_argument("--max-daily", type=int, default=2)
    args = parser.parse_args()
    report = Path(args.semgrep)
    if not report.exists():
        print("No Semgrep report; nothing to file.")
        return 0
    findings = json.loads(report.read_text(encoding="utf-8")).get(
        "results", [])
    existing = gh_json(["issue", "list", "--state", "all", "--limit",
                        "200", "--json", "title,createdAt"])
    today = datetime.now(timezone.utc).date()
    planned = plan_filings(findings, existing, today, args.max_daily)
    for finding in planned:
        title = finding_title(finding)
        message = finding.get("extra", {}).get(
            "message", "Generic quality finding")
        body = (
            "Automated generic quality sweep finding.\n\n"
            f"- Rule: {finding.get('check_id')}\n"
            f"- Location: {finding.get('path')}:"
            f"{finding.get('start', {}).get('line', 0)}\n"
            f"- Details: {message}\n\n"
            "Acceptance: failing test first, fix per AGENTS.md, "
            "python3 tests/run.py and dev CI green.\n")
        subprocess.check_call(
            ["gh", "issue", "create", "--title", title, "--body", body,
             "--label", "ready,bug"])
    print(f"Filed {len(planned)} new bug issue(s); "
          f"daily cap is {args.max_daily} per UTC day.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
