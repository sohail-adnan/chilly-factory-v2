#!/usr/bin/env python3
"""Benchmark 3 (issue #4): checkout dry-run guardrail.

Fails if live provisioning/payment calls, live endpoints, hard-coded
credentials, or a disabled dry-run flag appear in repo code/config,
or if the DRY_RUN rule disappears from the governing documents.
"""
from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SELF = Path(__file__).resolve()

# Patterns that must never appear in executable code or workflow config.
FORBIDDEN = [
    (r"dry[_-]?run\s*[:=]\s*(false|0|off)\b", "dry-run disabled"),
    (r"\b(charge|payment|provision|order)[_-]?(create|submit|execute)\s*\(",
     "live charge/provision call"),
    (r"\b(stripe|paypal|nowpayments)\b[^\n]{0,60}\b(charge|payment|order)\b",
     "payment provider call"),
    (r"https?://[^\s\"']+/(charge|payments?|provision|orders?)\b",
     "live payment/provisioning endpoint"),
    (r"(api[_-]?key|secret|password)\s*[:=]\s*[\"'][^\"'${}]{8,}[\"']",
     "hard-coded credential"),
    # Only the default token and the (unset, secret-held) staging URL are
    # allowed; any payment/provider credential secret is a violation.
    (r"secrets\.(?!(GITHUB_TOKEN|STAGING_URL)\b)[A-Z_]+",
     "non-allowlisted workflow secret"),
]
COMPILED = [(re.compile(p, re.I), why) for p, why in FORBIDDEN]
SCAN_SUFFIXES = {".py", ".php", ".js", ".mjs", ".yml", ".yaml", ".json", ".sh"}
SCAN_DIRS = ["scripts", ".github/workflows", "wp-content"]


def find_violations(text: str) -> list[str]:
    return [why for pattern, why in COMPILED if pattern.search(text)]


def scan_tree(root: Path) -> list[str]:
    hits = []
    for name in SCAN_DIRS:
        base = root / name
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if path.suffix not in SCAN_SUFFIXES or path.resolve() == SELF:
                continue
            if "__pycache__" in path.parts:
                continue
            for why in find_violations(path.read_text(errors="ignore")):
                hits.append(f"{path.relative_to(root)}: {why}")
    return hits


UNSAFE_FIXTURE = """
DRY_RUN = False
import requests
requests.post("https://api.example.com/charge", json={"amount": 10})
provision_create(order_id=1)
""" + "api_" + 'key = "' + "x" * 16 + '"\n'


class CheckoutGuardrailTest(unittest.TestCase):
    def test_scanner_flags_unsafe_fixture(self):
        found = find_violations(UNSAFE_FIXTURE)
        self.assertGreaterEqual(len(found), 4, found)

    def test_scanner_flags_unsafe_file_in_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / "scripts" / "checkout.py").write_text(UNSAFE_FIXTURE)
            self.assertTrue(scan_tree(root))

    def test_repo_has_no_live_payment_or_provisioning(self):
        self.assertEqual(scan_tree(ROOT), [])

    def test_dry_run_rule_present_in_governing_docs(self):
        for doc in ("AGENTS.md", "README.md", "SECURITY.md"):
            text = (ROOT / doc).read_text()
            self.assertIn("DRY_RUN", text, doc)
            self.assertRegex(text, r"(?i)no real (orders|charges)", doc)

    def test_bootstrap_keeps_dry_run_rule(self):
        text = (ROOT / "bootstrap_factory.sh").read_text()
        self.assertIn("Provisioning and payments stay in DRY_RUN", text)


if __name__ == "__main__":
    unittest.main()
