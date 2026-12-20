#!/usr/bin/env python3
"""Validate policy/owasp.json + contract template OWASP citation.

Fail closed: missing policy, unmapped level, UNKNOWN not blocking,
exception without policy approval/expiry, or template without OWASP
IDs is an error. Lean: L1 deterministic, L2/L3 sensitive only.
"""
import json
import pathlib
import re
import sys


def check_policy(root):
    root = pathlib.Path(root)
    path = root / "policy" / "owasp.json"
    if not path.is_file():
        return ["policy/owasp.json missing"]
    try:
        policy = json.loads(path.read_text())
    except ValueError as exc:
        return [f"policy/owasp.json invalid JSON: {exc}"]
    errors = []
    if policy.get("evidence", {}).get("UNKNOWN") != "blocks":
        errors.append("UNKNOWN evidence must block")
    for level in ("L1", "L2", "L3"):
        if level not in policy.get("levels", {}):
            errors.append(f"level {level} missing")
    for mapping in policy.get("mappings", []):
        for key in ("owasp", "clause", "scaffold", "tests", "level"):
            if not mapping.get(key):
                errors.append(f"mapping missing {key}: {mapping}")
    if not policy.get("mappings"):
        errors.append("no OWASP mappings")
    for exc in policy.get("exceptions", []):
        if not exc.get("policy_approved"):
            errors.append("exception without policy-approved")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(exc.get("expiry", ""))):
            errors.append("exception without expiry date")
    tpl = root / "templates" / "contract" / "spec.md.tmpl"
    if not tpl.is_file() or "OWASP" not in tpl.read_text() \
            or "ASVS" not in tpl.read_text():
        errors.append("contract template must cite OWASP/ASVS IDs")
    return errors


def main():
    errors = check_policy(pathlib.Path(sys.argv[1] if len(sys.argv) > 1
                                       else "."))
    for e in errors:
        print(f"OWASP POLICY FAIL: {e}")
    print("OWASP POLICY: PASS" if not errors
          else f"OWASP POLICY: FAIL ({len(errors)})")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
