"""Fail-closed parser for reviewer verdicts bound to an exact head SHA."""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone

VERDICT_RE = re.compile(r"^VERDICT (PASS|FAIL) reviewer head=([0-9a-f]{40})$")


@dataclass(frozen=True)
class VerdictResult:
    countable: bool
    reason: str | None = None
    verdict: str | None = None
    head: str | None = None


def _to_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def parse_verdict(body, *, current_head, author, trusted_authors,
                  on_pull_request):
    if not on_pull_request:
        return VerdictResult(False, reason="on_issue_not_pr")
    if author not in trusted_authors:
        return VerdictResult(False, reason="untrusted_author")
    first_line = (body or "").split("\n", 1)[0].rstrip("\r").strip(" \t")
    if not first_line or first_line[0] in ">#`":
        return VerdictResult(False, reason="wrong_format")
    match = VERDICT_RE.match(first_line)
    if not match:
        return VerdictResult(False, reason="wrong_format")
    verdict, head = match.groups()
    if head != current_head:
        return VerdictResult(False, reason="stale_head",
                             verdict=verdict, head=head)
    return VerdictResult(True, verdict=verdict, head=head)


def verdict_supersedes(stored, *, comment_id, comment_created_at):
    if stored is None:
        return True
    if stored["verdict_comment_id"] == comment_id:
        return False
    return (_to_utc(comment_created_at), comment_id) > (
        _to_utc(stored["verdict_created_at"]),
        stored["verdict_comment_id"],
    )
