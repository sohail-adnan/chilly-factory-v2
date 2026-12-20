#!/usr/bin/env python3
"""Binary risk routing, primary. Numeric scorer is shadow only.

High: protected paths or sensitive patterns in diff. Standard: rest.
Auto-approve is OFF regardless of route (policy/risk-policy.yml).
"""
from __future__ import annotations
import re, sys

HIGH_PATHS = (".github/workflows/", "AGENTS.md", "scripts/factory/",
              "policy/", "bootstrap_factory.sh")
HIGH_PATTERNS = [r"add_(action|filter)\s*\(", r"register_rest_route",
                 r"wp_ajax_", r"\$wpdb->", r"update_option|add_option|delete_option",
                 r"update_user_meta|update_post_meta", r"current_user_can",
                 r"wp_verify_nonce|check_admin_referer",
                 r"payment|checkout|wallet|provisioning|credential|secret"]

def route(paths, diff=""):
    reasons = []
    for p in paths:
        if any(p == h or p.startswith(h) for h in HIGH_PATHS):
            reasons.append(f"high-path:{p}")
    for pat in HIGH_PATTERNS:
        if re.search(pat, diff, re.I):
            reasons.append(f"high-pattern:{pat}")
    return ("high" if reasons else "standard"), reasons

if __name__ == "__main__":
    paths = sys.argv[1:]
    diff = sys.stdin.read() if not sys.stdin.isatty() else ""
    r, reasons = route(paths, diff)
    print(r); [print(x) for x in reasons]
