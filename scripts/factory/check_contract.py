#!/usr/bin/env python3
"""Machine-checkable contract proof for specs/SPEC-<issue>.md.

High risk: requires/ensures/invariants/forbidden/failure(+rollback).
Low risk: requires/ensures/forbidden. Every clause maps in the Evidence
table to test:<path> (must exist), ci:<check>, or probe:<name>.
Weakening a clause vs --base needs --policy-approved. Fail closed.
"""
import argparse, pathlib, re, sys
CLAUSE = re.compile(r"^-\s+((?:requires|ensures|invariants|forbidden|failure)-\d+):\s*(.+)$", re.M)
EVID = re.compile(r"^\|\s*([a-z]+-\d+)\s*\|\s*(test|ci|probe):([^\s|]+)\s*\|", re.M)
HIGH = {"requires", "ensures", "invariants", "forbidden", "failure"}
LOW = {"requires", "ensures", "forbidden"}
METRICS = ("rework_rounds", "escaped_defects", "lead_time", "tokens")

def clauses(text): return dict(CLAUSE.findall(text))

def check(path, root=None, base_text=None, policy_approved=False):
    text = pathlib.Path(path).read_text(); root = pathlib.Path(root or ".")
    errors = []
    m = re.search(r"^Risk:\s*(high|low)\s*$", text, re.M)
    if not m: return ["missing 'Risk: high|low'"]
    need = HIGH if m.group(1) == "high" else LOW
    found = clauses(text); kinds = {k.rsplit("-", 1)[0] for k in found}
    for k in sorted(need - kinds): errors.append(f"missing {k} clause")
    if m.group(1) == "high" and not any(
            "rollback" in v.lower() for k, v in found.items() if k.startswith("failure")):
        errors.append("failure clause must state rollback")
    evid = dict((c, (t, v)) for c, t, v in EVID.findall(text))
    for cid in found:
        if cid not in evid: errors.append(f"{cid} has no evidence mapping"); continue
        kind, ref = evid[cid]
        if kind == "test" and not (root / ref.split("::")[0]).exists():
            errors.append(f"{cid} evidence test missing: {ref}")
    for metric in METRICS:
        if not re.search(rf"^{metric}:\s*\S+", text, re.M):
            errors.append(f"missing metric {metric} (use unknown, never invent)")
    if base_text and not policy_approved:
        base = clauses(base_text)
        for cid, val in base.items():
            if found.get(cid) != val:
                errors.append(f"{cid} weakened/removed without policy-approved")
    return errors

def main():
    p = argparse.ArgumentParser(); p.add_argument("spec")
    p.add_argument("--base"); p.add_argument("--policy-approved", action="store_true")
    p.add_argument("--root", default=".")
    a = p.parse_args()
    errors = check(a.spec, root=a.root, policy_approved=a.policy_approved,
                   base_text=pathlib.Path(a.base).read_text() if a.base else None)
    for e in errors: print(f"CONTRACT FAIL: {e}")
    print("CONTRACT: PASS" if not errors else f"CONTRACT: FAIL ({len(errors)})")
    return 1 if errors else 0

if __name__ == "__main__": sys.exit(main())
