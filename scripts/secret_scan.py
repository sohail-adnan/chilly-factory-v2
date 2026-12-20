#!/usr/bin/env python3
import pathlib,re,sys
pat=re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(?i)(password|secret|api_key)\s*[:=]\s*['\"][^'\"]{8,}['\"])")
bad=[]
for p in pathlib.Path(".").rglob("*"):
    if p.is_file() and ".git/" not in str(p) and p.suffix not in {".png",".jpg"}:
        t=p.read_text(errors="ignore")
        if pat.search(t) and "secret_scan" not in p.name: bad.append(str(p))
print("secret scan FAIL",bad) if bad else print("secret scan ok")
sys.exit(1 if bad else 0)
