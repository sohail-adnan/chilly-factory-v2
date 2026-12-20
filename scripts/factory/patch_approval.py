#!/usr/bin/env python3
"""Patch-bound approval beside exact-head verdict.

Approval binds normalized patch hash + exact head. Rebase with
identical patch keeps approval; changed patch invalidates it.
Normalization drops index lines, hunk offsets and context counts so
a pure rebase hashes identically.
"""
from __future__ import annotations
import hashlib, re, sys

def patch_hash(diff: str) -> str:
    lines = []
    for ln in diff.splitlines():
        if ln.startswith(("index ", "--- ", "+++ ")):
            continue
        if ln.startswith("@@"):
            ln = "@@"
        if ln.startswith(("diff --git", "+", "-", " ", "old mode",
                              "new mode", "rename from", "rename to",
                              "similarity index", "new file mode",
                              "deleted file mode")):
            lines.append(ln.rstrip())
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()

def approval_valid(approved_hash, current_diff):
    return bool(approved_hash) and approved_hash == patch_hash(current_diff)

if __name__ == "__main__":
    print(patch_hash(sys.stdin.read()))
