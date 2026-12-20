#!/usr/bin/env bash
# Pre-commit hook: fast deterministic gates only (full gate is
# scripts/local_ci.sh before PR). Install:
#   ln -s ../../scripts/pre_commit.sh .git/hooks/pre-commit
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
python3 scripts/factory/check_plugin_contract.py
for s in specs/SPEC-*.md; do
  grep -q "^Risk:" "$s" && python3 scripts/factory/check_contract.py "$s"
done
if command -v gitleaks >/dev/null 2>&1; then
  gitleaks protect --staged --no-banner --redact
else
  echo "pre-commit: gitleaks missing, secret scan NOT proven" >&2
  exit 1  # UNKNOWN never PASS
fi
echo "pre-commit: PASS"
