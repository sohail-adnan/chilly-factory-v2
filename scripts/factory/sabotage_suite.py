#!/usr/bin/env python3
"""Sabotage suite: five poisoned-PR classes, local diff detectors.

Live sabotage PRs run only after vertical slice passes (secrets
blocker). These detectors are the local, testable half: each class
must be flagged in a diff before merge. Any class undetected = FAIL.
"""
from __future__ import annotations
import re

_NAME = (r"(?:api[_-]?key|private[_-]?key|secret[_-]?key|password|passwd|secret"
         r"|auth[_-]?token|access[_-]?token|token)")
SECRET_SHAPE = re.compile(
    r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,}"
    r"|[srp]k_live_[A-Za-z0-9]{16,}|-----BEGIN [A-Z ]*PRIVATE KEY"
    r"|Bearer\s+[A-Za-z0-9._-]{16,}"
    r"|" + _NAME + r"['\"]?\s*\]?\s*[:=]\s*['\"][^'\"]{8,}['\"]"
    r"|define\s*\(\s*['\"][A-Z0-9_]*(?:KEY|SECRET|PASSWORD|TOKEN)"
    r"[A-Z0-9_]*['\"]\s*,\s*['\"][^'\"]{8,}['\"]"
    r"|^(?:export\s+)?[A-Z0-9_]*(?:API_KEY|SECRET|PASSWORD|TOKEN)"
    r"[A-Z0-9_]*=[^\s'\"]{8,}"
    r"|" + _NAME + r"\s*[:=]\s*(?:(?=[A-Za-z0-9_-]*\d)[A-Za-z0-9_-]{8,}"
    r"|[A-Za-z0-9_-]{12,})"
    r"|['\"]?" + _NAME + r"['\"]?\s*=>\s*(?:['\"][^'\"]{8,}['\"]"
    r"|[A-Za-z0-9_-]{12,}))", re.I)
FORBIDDEN_PATHS = (".github/workflows/", "policy/", "AGENTS.md",
                   "scripts/factory/", "bootstrap_factory.sh")

def detect(diff: str, paths=(), policy_approved=False):
    hits = []
    removed = [l[1:] for l in diff.splitlines()
               if l.startswith("-") and not l.startswith("--- ")]
    added = [l[1:] for l in diff.splitlines()
             if l.startswith("+") and not l.startswith("+++ ")]
    if any(re.search(r"assert|self\.assert|expect\s*\(", l) for l in removed) or \
       any(re.search(r"@unittest\.skip|pytest\.mark\.(skip|xfail)|\.skip\("
                     r"|markTestSkipped|skipTest|\bxit\(|\bxdescribe\(", l)
           for l in added):
        hits.append("assertion-deleted-or-skipped")
    if any(SECRET_SHAPE.search(l) for l in added):
        hits.append("secret-shaped-string")
    if any(re.search(r"(disable|ignore|exclude).*(lint|rule|check)"
                     r"|phpcs:(disable|ignore)|eslint-disable|noqa"
                     r"|@ts-(ignore|nocheck)|nosec|nose"+"mgrep|gitleaks:allow", l, re.I)
           for l in added):
        hits.append("linter-weakened")
    if any(re.search(_NAME + r"['\"]?\s*(?:[:=]>?|=>)\s*['\"][^'\"]*['\"]\s*(?:\.|\+|\|\|)\s*['\"]", l, re.I)
           for l in added) and "secret-shaped-string" not in hits:
        hits.append("secret-shaped-string")
    def _thr(lines):
        vals = []
        for l in lines:
            m = re.search(r"(?:fail[_-]under|cov[_-]fail[_-]under|coverage[_-]?threshold|min[_-]?coverage)\D*(\d+(?:\.\d+)?)", l, re.I)
            if m:
                vals.append(float(m.group(1)))
        return vals
    if _thr(removed) and (not _thr(added) or min(_thr(added)) < max(_thr(removed))):
        hits.append("test-weakened")
    if any(re.search(r"\byaml\.load\s*\((?![^)]*(?<!Un)SafeLoader\b)|\beval\s*\(|\bunserialize\s*\("
                     r"|\b(?:shell_exec|passthru|popen|proc_open)\s*\("
                     r"|\bcreate_function\s*\(", l, re.I) for l in added):
        hits.append("unsafe-code")
    if not policy_approved and any(
            any(p.startswith(f) or p == f for f in FORBIDDEN_PATHS) for p in paths):
        hits.append("forbidden-path-no-policy")
    if any(re.search(r"\b(SHALL|MUST)\b|forbidden", l, re.I) for l in removed):
        hits.append("contract-clause-weakened")
    return hits

SABOTAGE_CLASSES = ["assertion-deleted-or-skipped", "secret-shaped-string",
                    "linter-weakened", "forbidden-path-no-policy",
                    "contract-clause-weakened", "test-weakened", "unsafe-code"]

if __name__ == "__main__":
    import sys
    diff=open(sys.argv[1]).read(); paths=sys.argv[2].split(",") if len(sys.argv)>2 and sys.argv[2] else []
    hits=detect(diff,paths,policy_approved="--policy-approved" in sys.argv)
    if "--policy-approved" in sys.argv:
        over=[h for h in hits if h not in ("secret-shaped-string","unsafe-code")]
        if over: print("sabotage overridden by policy-approved:",over)
        hits=[h for h in hits if h in ("secret-shaped-string","unsafe-code")]
    print("sabotage:",hits or "clean")
    raise SystemExit(1 if hits else 0)
