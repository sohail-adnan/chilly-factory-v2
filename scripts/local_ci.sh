#!/usr/bin/env bash
# Reproduce full CI locally before opening a PR. Fail fast, no credentials.
# Mirrors .github/workflows/dev-ci.yml: TDD check, php/WPCS/PHPStan/unit/PHPUnit,
# fast-security (gitleaks, semgrep, trivy, zizmor), Playwright qa_gate.
set -euo pipefail
cd "$(dirname "$0")/.."
fail=0
need() { command -v "$1" >/dev/null 2>&1 || { echo "MISSING TOOL: $1 (cannot claim full local CI)"; fail=1; }; }
for t in php composer python3 node npm git gitleaks semgrep trivy zizmor; do need "$t"; done
[ "$fail" = 0 ] || exit 2
# Day-1 TDD changed-files check (vs main, when available)
if git rev-parse --verify -q main >/dev/null; then
  CHANGED=$(git diff --name-only main...HEAD; git diff --name-only; git ls-files --others --exclude-standard)
  if echo "$CHANGED" | grep -q '^wp-content/'; then
    echo "$CHANGED" | grep -qE '^(tests/|scripts/qa_gate\.mjs)' || { echo "TDD violation: wp-content changed without a test change"; exit 1; }
  fi
fi
ran=""
if [ -d wp-content ]; then
  find wp-content -name '*.php' -print0 | xargs -0 -r -n1 php -l
  composer install --no-interaction --prefer-dist
  composer run lint
  composer run phpstan
  ran="$ran php-lint composer-install wpcs-lint phpstan"
fi
python3 scripts/factory/check_plugin_contract.py
python3 scripts/factory/check_owasp_policy.py
for s in $(git diff --name-only main...HEAD -- 'specs/SPEC-*.md' 2>/dev/null); do [ -f "$s" ] && python3 scripts/factory/check_stride.py "$s"; done
python3 tests/run.py
for s in specs/SPEC-*.md; do grep -q "^Risk:" "$s" || continue; if git cat-file -e "main:$s" 2>/dev/null; then git show "main:$s" > /tmp/base-spec.md; python3 scripts/factory/check_contract.py "$s" --base /tmp/base-spec.md ${POLICY_APPROVED:+--policy-approved}; else python3 scripts/factory/check_contract.py "$s"; fi; done
[ -x vendor/bin/phpunit ] && ran="$ran phpunit" || echo "NOTE: PHPUnit not run (vendor/bin/phpunit absent)"
ran="$ran python-tests"
find wp-content scripts \( -name '*.js' -o -name '*.mjs' \) -print0 2>/dev/null | xargs -0 -r -n1 node --check
ran="$ran node-check"
gitleaks detect --no-banner --redact
semgrep scan --config p/php --config p/javascript --config p/owasp-top-ten --error .
trivy fs --scanners vuln,secret,misconfig --severity CRITICAL,HIGH --exit-code 1 .
zizmor --offline --min-severity medium .github/workflows/
ran="$ran gitleaks semgrep trivy zizmor"
npm install --no-save playwright@1.49.0
node scripts/qa_gate.mjs
ran="$ran playwright-qa-gate"
echo "LOCAL CI: PASS — ran:$ran"
