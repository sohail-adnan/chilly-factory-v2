#!/usr/bin/env bash
# Reproduce full CI locally before opening a PR. Fail fast, no credentials.
set -euo pipefail
cd "$(dirname "$0")/.."
fail=0
need() { command -v "$1" >/dev/null 2>&1 || { echo "MISSING TOOL: $1 (cannot claim full local CI)"; fail=1; }; }
need php; need composer; need python3; need node
[ "$fail" = 0 ] || exit 2
if [ -d wp-content ]; then
  find wp-content -name '*.php' -print0 | xargs -0 -r -n1 php -l
  composer install --no-interaction --prefer-dist
  composer run lint
fi
python3 tests/run.py
node --check scripts/qa_gate.mjs
for js in $(find wp-content scripts -name '*.js' 2>/dev/null); do node --check "$js"; done
node scripts/qa_gate.mjs
echo "LOCAL CI: PASS (php -l, composer install, lint, tests/run.py incl PHPUnit, node --check, qa_gate)"
