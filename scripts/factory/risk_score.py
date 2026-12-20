#!/usr/bin/env python3
"""Deterministic diff risk score 0-1 (policy/risk-policy.yml).

Signals: critical paths (hard high), size, spread, history
fixes/reverts, missing/deleted tests, complexity, public API,
data/money/auth surface, OWASP ASVS tier. Unknown blocks auto.
"""
import argparse
import hashlib
import json
import pathlib
import re
import sys


def load_policy(path):
    text = pathlib.Path(path).read_text()
    def num(key, default):
        m = re.search(rf"^\s*{key}:\s*([0-9.]+)", text, re.M)
        return float(m.group(1)) if m else default
    def lst(key):
        m = re.search(rf"^{key}:\s*\[(.*)\]", text, re.M)
        return [x.strip() for x in m.group(1).split(",")] if m else []
    weights = {}
    in_weights = False
    for line in text.splitlines():
        if line.startswith("weights:"):
            in_weights = True
            continue
        if in_weights:
            m = re.match(r"\s+(\w+):\s*([0-9.]+)", line)
            if m:
                weights[m.group(1)] = float(m.group(2))
            elif line and not line.startswith(" "):
                in_weights = False
    return {"auto_approve_enabled": bool(re.search(
                r"^auto_approve_enabled:\s*true", text, re.M)),
            "mode": (re.search(r"^mode:\s*(\w+)", text, re.M) or
                     [None, "shadow"])[1],
            "green_below": num("green_below", 0.30),
            "red_at": num("red_at", 0.80),
            "sample_low_percent": num("sample_low_percent", 10),
            "weights": weights, "critical_paths": lst("critical_paths"),
            "sensitive_keywords": lst("sensitive_keywords")}


DISQUALIFIERS = {
    "hook": r"add_(action|filter)\s*\(|woocommerce_|pre_get_posts|rest_api_init",
    "sql": r"\$wpdb|SELECT\s|INSERT\s|UPDATE\s|DELETE\s",
    "options": r"(get|update|add|delete)_option\s*\(",
    "meta": r"(get|update|add|delete)_(user|post|order)_meta\s*\(",
    "capability": r"current_user_can\s*\(",
    "nonce": r"wp_verify_nonce|check_ajax_referer|wp_create_nonce",
    "rest": r"register_rest_route",
    "ajax": r"wp_ajax_",
}

def _allowlisted(path):
    return (path.startswith(("docs/", "tests/")) or
            path.endswith((".md", ".css", ".txt")))

def score_diff(policy, *, files, additions=0, deletions=0,
               history_fixes=0, history_reverts=0, tests_changed=False,
               tests_deleted=False, complexity_delta=0,
               public_api=False, owasp_tier="L1",
               unknown_signals=None, sample_key="", diff_text=""):
    w = policy["weights"]
    reasons = []
    hard = any(f.startswith(tuple(policy["critical_paths"]))
               for f in files)
    if hard:
        reasons.append("critical path hard high")
    sensitive = any(k in f.lower() for f in files
                    for k in policy["sensitive_keywords"])
    code = [f for f in files if not f.startswith(("docs/", "specs/"))
            and not f.endswith(".md")]
    score = 0.0
    score += min((additions + deletions) / 600, 1) * w.get("size", .25)
    score += min(len(files) / 20, 1) * w.get("spread", .10)
    score += min((history_fixes + 2 * history_reverts) / 5, 1) \
        * w.get("history", .15)
    if code and not tests_changed:
        score += w.get("missing_tests", .20); reasons.append("missing tests")
    if tests_deleted:
        score += w.get("deleted_tests", .20); reasons.append("deleted tests")
    score += min(abs(complexity_delta) / 50, 1) * w.get("complexity", .10)
    if public_api:
        score += w.get("public_api", .10); reasons.append("public API")
    if sensitive:
        score += w.get("sensitive_surface", .25)
        reasons.append("data/money/auth surface")
    if owasp_tier == "L2":
        score += w.get("owasp_l2", .15)
    elif owasp_tier == "L3":
        score += w.get("owasp_l3", .30)
    score = round(min(score, 1.0), 4)
    if hard:
        score = max(score, policy["red_at"])
    band = "green" if score < policy["green_below"] else \
        "red" if score >= policy["red_at"] else "yellow"
    unknown = list(unknown_signals or [])
    sample = band == "green" and bool(sample_key) and \
        int(hashlib.sha256(sample_key.encode()).hexdigest(), 16) % 100 \
        < policy["sample_low_percent"]
    disqualifiers = [name for name, pat in DISQUALIFIERS.items()
                     if re.search(pat, diff_text or "", re.I)]
    if disqualifiers:
        reasons.append("disqualifier: " + ",".join(disqualifiers))
    allowlisted = bool(files) and all(_allowlisted(f) for f in files)
    shadow = band == "green" and not unknown and not sample \
        and allowlisted and not disqualifiers and not hard
    return {"score": score, "band": band, "hard_high": hard,
            "allowlisted": allowlisted, "disqualifiers": disqualifiers,
            "shadow_eligible": shadow,
            "auto_approve_enabled": policy.get("auto_approve_enabled", False),
            "mode": policy.get("mode", "shadow"),
            "reasons": reasons, "unknown_signals": unknown,
            "sample_review": sample,
            "auto_approve_eligible": shadow and
            policy.get("auto_approve_enabled", False),
            "route": {"green": "low", "yellow": "medium",
                      "red": "high"}[band]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--policy", default="policy/risk-policy.yml")
    p.add_argument("--files", default="")
    p.add_argument("--additions", type=int, default=0)
    p.add_argument("--deletions", type=int, default=0)
    p.add_argument("--tests-changed", action="store_true")
    p.add_argument("--owasp-tier", default="L1")
    p.add_argument("--sample-key", default="")
    p.add_argument("--unknown", default="")
    p.add_argument("--diff-file", default="")
    a = p.parse_args()
    result = score_diff(load_policy(a.policy),
                        files=[f for f in a.files.split(",") if f],
                        additions=a.additions, deletions=a.deletions,
                        tests_changed=a.tests_changed,
                        owasp_tier=a.owasp_tier, sample_key=a.sample_key,
                        unknown_signals=[u for u in a.unknown.split(",") if u],
                        diff_text=pathlib.Path(a.diff_file).read_text(errors="ignore") if a.diff_file else "")
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
