#!/usr/bin/env python3
"""STRIDE validator: high/new-boundary specs need full STRIDE-per-element
rows (S/T/R/I/D/E threat, OWASP/ASVS, mitigation, evidence,
residual; N/A needs reason). Low risk: short checklist line.
Applied in CI to changed specs; existing specs grandfathered.
"""
import pathlib
import re
import sys

ELEMENTS = ("S Spoofing", "T Tampering", "R Repudiation",
            "I Information", "D Denial", "E Elevation")


def check_spec(path):
    text = pathlib.Path(path).read_text()
    m = re.search(r"^Risk:\s*(high|medium|low)", text, re.M)
    if not m:
        return ["missing Risk tier"]
    if m.group(1) in ("low", "medium") and \
            "new trust boundary" not in text.lower():
        return [] if "STRIDE checklist" in text else \
            [f"{m.group(1)} risk needs STRIDE checklist"]
    errors = []
    for token in ("trust boundaries", "actors", "data stores"):
        if token.lower() not in text.lower():
            errors.append(f"STRIDE missing {token}")
    for element in ELEMENTS:
        row = next((ln for ln in text.splitlines()
                    if element in ln and ln.strip().startswith("|")), "")
        if not row:
            errors.append(f"STRIDE row missing: {element}")
            continue
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) < 6 or not all(cells[1:]):
            errors.append(f"STRIDE row incomplete: {element}")
        if "N/A" in row and not re.search(r"N/A:\s*\S+", row):
            errors.append(f"STRIDE N/A needs reason: {element}")
    return errors


def main():
    errors = []
    for arg in sys.argv[1:]:
        errors += [f"{arg}: {e}" for e in check_spec(arg)]
    for e in errors:
        print(f"STRIDE FAIL: {e}")
    print("STRIDE: PASS" if not errors else f"STRIDE: FAIL ({len(errors)})")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
