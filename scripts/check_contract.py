#!/usr/bin/env python3
"""Fail if a SPEC contract weakens SHALL/MUST clauses vs base (anti-gaming, deterministic)."""
import subprocess,sys,re
base=sys.argv[1] if len(sys.argv)>1 else "origin/main"
diff=subprocess.run(["git","diff",base,"--","specs/"],capture_output=True,text=True).stdout
removed=[l[1:] for l in diff.splitlines() if l.startswith("-") and not l.startswith("---") and re.search(r"\b(SHALL|MUST)\b",l)]
added=[l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
weak=[r for r in removed if r.strip() not in [a.strip() for a in added]]
if weak:
    print("CONTRACT WEAKENED:",*weak,sep="\n"); sys.exit(1)
print("contract ok")
