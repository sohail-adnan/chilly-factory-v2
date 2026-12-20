#!/usr/bin/env bash
# Lean factory v2 bootstrap (isolated public pilot).
# Run in an empty directory: bash bootstrap_factory.sh
# It generates files and runs unit tests. It does NOT create a GitHub
# repository, push, change schedules, or use credentials.
set -euo pipefail

echo "==> Bootstrapping lean factory v2 pilot..."
mkdir -p .github/workflows .github/instructions .github/ISSUE_TEMPLATE scripts/factory scripts/templates/plugin skills/contract-proof skills/security-review templates/plugin templates/contract templates/test templates/domain policy tests specs docs/dashboard runtime

cat <<'EOF_AGENTS' > AGENTS.md
# Factory v2 Constitution (isolated pilot)

## Commands
- New slice: `bash scripts/new_slice <slug> <issue>` (contract+test+scaffold)
- Full local CI: `bash scripts/local_ci.sh` before opening a pull request
- Contract check: `python3 scripts/factory/check_contract.py specs/SPEC-<issue>.md`
- Plugin gate: `python3 scripts/factory/check_plugin_contract.py`
- Tests: `python3 tests/run.py` · QA: Playwright CLI (mobile/desktop, light/dark)
- Detail on demand: skills/ (contract-proof, security-review),
  .github/instructions/ (path-specific), docs/, specs/README.md

## Boundaries
### Always
- Contract first: specs/SPEC-<issue>.md, red test, then code. Mark
  ambiguity `[NEEDS CLARIFICATION: question]`; unresolved blocks merge.
- Constitution check in every PR: this file, contract, caps, gates.
- ALL tool calls CLI first; build a CLI wrapper (scripts/cli/, no
  secrets) if none exists. Applies DirectAdmin, Cloudflare, GitHub,
  WordPress. Existing: custom GitHub CLI, /opt/hatch/bin/cloudflare,
  /opt/hatch/bin/github, Playwright CLI.
- Atomic scope: one issue per PR, at most 300 lines or justify.
- Secret scan before push; evidence for every claim; unknown=unknown
  and UNKNOWN never PASS: unknown evidence fails the gate.
- Traceability: issue -> spec -> PR -> deploy -> smoke, linked in
  the PR body; every deploy has a named rollback path.
- Roles: 3-4 specialised roles (builder, reviewer, security,
  coordinator), not a swarm; reviewer is disagreeable by design.
### Ask first
- MCP requires Sohail or coordinator recorded approval before use.
- Protected paths (.github/workflows/, AGENTS.md, scripts/factory/):
  policy-approved label from owner plus extra security review.
- Anything paid, destructive, live, or credential-touching.
### Never
- Browser except last, for login, visual, or human steps only.
  (Browser is last.)
- Deploy except: Staging allowed ONLY test2.blackbyte.net (Sohail,
  2026-12-20): never live, chilly.red, test.blackbyte.net, or tandav.
  Done = merged plus deployed plus smoke passed; a skipped deploy is not Done
  and stays documented as unproven.
- Secrets, PII, internal hostnames, or findings in this public repo,
  code, issues, logs, or workflows. Report via SECURITY.md.
- Provisioning and payments stay in DRY_RUN mode: no real orders,
  no real charges, no production credentials. End users never wp-admin or
  provider access (owner + coordinator only).
- pull_request_target with untrusted checkout; weaken a gate for green.

## Risk-tiered lean governance (gate budget)
The story is the contract: issue template carries clauses, EARS
acceptance, Paths, and risk tier; builder executes, cannot reinterpret.
[NEEDS CLARIFICATION: question] blocks the ready label.
- Low risk: short contract (requires/ensures/forbidden + EARS),
  generator (new_slice) + local CI + CI + one reviewer only.
- Medium risk: low plus property tests.
- High risk: medium plus hidden/mutation tests where feasible,
  security reviewer, and policy-approved label. Nothing else escalates.
- Gate budget: no gate without a measured defect it prevents; gates
  are deterministic, automatic, under about 2 minutes. Review gates
  on evidence: if a gate's queue or rework cost exceeds the defect
  cost it prevents, cut it or automate it. Governance must never slow
  fast agents more than the defects it stops.

## Risk routing
Deterministic score policy/risk-policy.yml (base-branch config):
green <0.30 shadow only auto-approve OFF, yellow medium reviewer
pool, red >=0.80/critical high security + Sohail. Unknown blocks
auto-approve; 10% low sampled by deterministic hash.

STRIDE: high/medium specs carry trust boundaries + S/T/R/I/D/E
rows (threat, OWASP, mitigation, evidence, residual); validator
fails missing rows, N/A needs reason; low short checklist.

## OWASP baseline
ASVS L1 all stories, L2 auth/payment/wallet/supplier/reseller,
selected L3 payment/provisioning only. Policy as code:
policy/owasp.json, validator in CI/local CI, UNKNOWN blocks,
exceptions need policy-approved label + expiry. Lean tiers above.

## Capacity caps
Active 9, build 3, validation 3, ready queue 6, design 2, staging 2.
Builders never claim overlapping paths (dispatcher `Paths:` guard).

## WordPress security (every PHP change)
Nonce (wp_verify_nonce/check_ajax_referer) on state change;
current_user_can() before privileged access; $wpdb->prepare() for SQL;
esc_html/esc_attr/esc_url/wp_kses_post on output; WPCS clean, no
var_dump, no WP_DEBUG overrides. Detail: .github/instructions/php.instructions.md

## Definition of done (builder)
1. Red: failing test first. 2. Green: minimal secure implementation.
3. Spec contract updated. 4. `bash scripts/local_ci.sh` full pass,
pasted in PR (php -l, composer/WPCS, tests/run.py + PHPUnit, node
--check, gitleaks/semgrep/trivy/zizmor, TDD check, Playwright qa_gate;
missing tool = say so, never claim verification). PHPUnit tests are
<ClassName>Test.php. 5. PR body: Closes #<issue>, constitution check.
No Done without mobile+desktop, light+dark, hard-refreshed evidence.

## Contract-proof (CI-enforced, exceeds markdown honour)
Spec Kit shape (constitution/spec/plan/tasks) plus machine proof:
high risk (payment, login, supplier, security, auth, secrets,
checkout, protected): requires/ensures/invariants/forbidden/failure
with rollback. Low: requires/ensures/forbidden. Every clause maps in
Evidence to test:<path>, ci:<check>, or probe:<name>; unmapped = not
done. CI runs check_contract.py with --base on changed specs;
weakening needs policy-approved. Metrics unknown stays unknown.
Detail: skills/contract-proof/SKILL.md

## Bypass-class checklist (security work; detail skills/security-review)
Probe + regression-test each: whole-tree scan scope; extensionless and
odd/case-variant suffixes; NUL/binary prefix; symlinks with cycle
guard; secret syntax forms and allowlist leaks; naming variants and
canonical provider shapes; per-pattern assertions; prose
false positive safety. Convergence bar: rounds 1-3 any genuine bypass;
after round 3 canonical shapes + checklist forms, no regressions;
exotic variants are documented limits, not blocking. State the bar.

## Reviewer contract (fail-closed)
Audit only after CI green. PR comment line 1 exactly:
`VERDICT PASS reviewer head=<40-char-lowercase-sha>` (or FAIL).
Check (a) contract correctness, then (b) exact-head proof; PASS
needs both. Stale/malformed/untrusted/issue verdicts never count.
Auto-merge: same-repo agent/* only, all checks SUCCESS, latest
countable PASS on current head, no needs-human label. One reviewer
is a single point of failure: protected/high-risk escalation mandatory.
Reviewer cannot edit gates in the same PR they review; gate changes
need a separate PR and independent review. Self-tests are blind:
deterministic gates and independent tests decide, not worker claims.

## Coordinator routing (bottleneck rules)
Binary risk routing primary: high path/pattern = security + Sohail
policy; standard = one bounded reviewer, 1 pass + 1 revision max,
then human escalation. Numeric score shadow only, auto-approve OFF.
Approval binds patch hash + exact head (#51).
Reviewer reads contract + diff summary first. PR cap 100-300 lines.
merge queue if GitHub offers it, else auto-merge gate serialises.
Queue source of truth: GitHub issues/labels + state file; pull-based
claim lease with fencing attempt, heartbeat, watchdog reclaim,
dead-letter after 3 attempts, idempotent completion, circuit breaker
on failure spike, no agent mesh, dispatcher stateless/replaceable,
exception-only reporting. Hidden/mutation tests high-risk only.

## Dispatcher and watchdog
Dispatcher 5 min, hard finish box, quota halt below 500 API requests;
writes runtime/next_spawn.json atomically, coordinator spawns natively
(polling, no webhook/spawn-hook; mailbox wake-up hint only, verified
via GitHub API). Watchdog 60s: ack within 60s, heartbeat within 180s,
else reclaim+respawn. Caps include design/staging; ready refill
listed; latest exact-head verdict drives action (PASS none, FAIL fix).
Reporting exception-only: silent when unchanged, halts/reclaims report.
EOF_AGENTS

cat <<'EOF_PHPUNIT' > phpunit.xml.dist
<?xml version="1.0" encoding="UTF-8"?>
<phpunit xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
	xsi:noNamespaceSchemaLocation="https://schema.phpunit.de/11.5/phpunit.xsd"
	colors="false">
	<testsuites>
		<testsuite name="plugins">
			<directory suffix="Test.php">wp-content/plugins</directory>
		</testsuite>
	</testsuites>
</phpunit>
EOF_PHPUNIT

cat <<'EOF_LOCALCI' > scripts/local_ci.sh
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
EOF_LOCALCI
chmod +x scripts/local_ci.sh

cat <<'EOF_BACKLOG' > BACKLOG.md
# Product and Engineering Backlog
<!-- The proactive hunter promotes the top unchecked item into a ready
     issue only when the ready queue is below its cap of 6. -->

- [ ] Benchmark 1: example plugin settings screen with nonce, capability
  check, escaping, and a failing-first test.
  Paths: wp-content/plugins/example-settings, tests/test_example_settings.py
- [ ] Benchmark 2: destination-style instant search filter with
  Playwright coverage on a local fixture page.
  Paths: wp-content/plugins/example-search, scripts/qa_gate.mjs
- [ ] Benchmark 3: checkout dry-run guardrail test proving no live
  provisioning or payment call is made in dry-run mode.
  Paths: tests/test_checkout_guardrail.py
EOF_BACKLOG

cat <<'EOF_COMPOSER' > composer.json
{
  "name": "sohail-adnan/chilly-factory-v2",
  "description": "Isolated lean factory pilot: WordPress/WooCommerce with WPCS gates",
  "require": { "php": ">=8.3" },
  "require-dev": {
    "squizlabs/php_codesniffer": "^3.10",
    "wp-coding-standards/wpcs": "^3.1",
    "dealerdirect/phpcodesniffer-composer-installer": "^1.0",
    "phpunit/phpunit": "^11.0",
    "phpstan/phpstan": "2.4.0",
    "szepeviktor/phpstan-wordpress": "2.0.5"
  },
  "scripts": {
    "lint": "phpcs --standard=WordPress-Extra --extensions=php --ignore=vendor,node_modules wp-content/",
    "phpstan": "phpstan analyse --memory-limit=1G --no-progress"
  },
  "config": {
    "allow-plugins": {
      "dealerdirect/phpcodesniffer-composer-installer": true
    }
  }
}
EOF_COMPOSER

cat <<'EOF_PHPSTAN' > phpstan.neon.dist
includes:
    - vendor/szepeviktor/phpstan-wordpress/extension.neon
parameters:
    level: 6
    paths:
        - wp-content
EOF_PHPSTAN

cat <<'EOF_PACKAGE' > package.json
{
  "name": "factory-v2-e2e-gate",
  "private": true,
  "type": "module",
  "scripts": { "test:e2e": "node scripts/qa_gate.mjs" },
  "devDependencies": { "playwright": "1.49.0" }
}
EOF_PACKAGE

cat <<'EOF_REQ' > requirements.txt
zizmor>=1.0.0
semgrep>=1.95.0
EOF_REQ

cat <<'EOF_GITLEAKS' > .gitleaks.toml
title = "Factory v2 zero-leak secret policy"

[extend]
useDefault = true

# Strict, regex-only allowlist: only the two dummy 40-hex test heads,
# and only inside the verdict-parser test file. No directory-wide pass.
[[allowlists]]
description = "Dummy verdict test heads only"
regexes = ['''a{40}''', '''b{40}''']
paths = ['''tests/test_verdict_parser\.py''']
EOF_GITLEAKS

cat <<'EOF_GITIGNORE' > .gitignore
runtime/
vendor/
node_modules/
__pycache__/
*.pyc
.env
.env.*
!.env.example
semgrep.json
sbom-prod.json
test-results/
playwright-report/
EOF_GITIGNORE

cat <<'EOF_DEVCI' > .github/workflows/dev-ci.yml
name: Dev CI and Security Gate
"on":
  pull_request:
    branches: [main]
  push:
    branches: [main]
concurrency:
  group: dev-ci-${{ github.ref }}
  cancel-in-progress: true
permissions:
  contents: read
  pull-requests: read
jobs:
  php-wpcs-and-unit:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
          fetch-depth: 0
      - uses: shivammathur/setup-php@c91f2a269170e088f7ac26baf75b2ed61772ce8a # v2
        with:
          php-version: "8.3"
          tools: composer, phpcs
      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5
        with:
          python-version: "3.12"
      - name: Enforce Day-1 TDD
        if: github.event_name == 'pull_request'
        env:
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
          HEAD_SHA: ${{ github.event.pull_request.head.sha }}
        run: |
          CHANGED=$(git diff --name-only "$BASE_SHA" "$HEAD_SHA")
          if echo "$CHANGED" | grep -q '^wp-content/'; then
            if ! echo "$CHANGED" | grep -qE '^(tests/|scripts/qa_gate\.mjs)'; then
              echo "TDD violation: wp-content changed without a test change"
              exit 1
            fi
          fi
      - name: Contract evidence goals (check_contract --base)
        if: github.event_name == 'pull_request'
        env:
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
          HEAD_SHA: ${{ github.event.pull_request.head.sha }}
          PR_LABELS: ${{ join(github.event.pull_request.labels.*.name, ',') }}
        run: |
          POLICY=""
          case ",$PR_LABELS," in *,policy-approved,*) POLICY="--policy-approved" ;; esac
          SPECS=$(git diff --name-only --no-renames "$BASE_SHA" "$HEAD_SHA" -- 'specs/SPEC-*.md')
          if [ -z "$SPECS" ]; then echo "No spec changed; contract step skipped"; exit 0; fi
          for s in $SPECS; do
            if [ ! -f "$s" ]; then echo "CONTRACT FAIL: $s deleted"; exit 1; fi
            if git cat-file -e "$BASE_SHA:$s" 2>/dev/null; then
              git show "$BASE_SHA:$s" > /tmp/base-spec.md
              python3 scripts/factory/check_contract.py "$s" --base /tmp/base-spec.md $POLICY
            else
              python3 scripts/factory/check_contract.py "$s" $POLICY
            fi
            python3 scripts/factory/check_stride.py "$s"
          done
      - name: Risk score (policy from base branch)
        if: github.event_name == 'pull_request'
        env:
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
          HEAD_SHA: ${{ github.event.pull_request.head.sha }}
          PR_LABELS: ${{ join(github.event.pull_request.labels.*.name, ',') }}
          PR_NUMBER: ${{ github.event.pull_request.number }}
        run: |
          if git diff --name-only "$BASE_SHA" "$HEAD_SHA" | grep -qx 'policy/risk-policy.yml'; then
            case ",$PR_LABELS," in *,policy-approved,*) ;; *) echo "risk policy change needs policy-approved label"; exit 1 ;; esac
          fi
          git show "$BASE_SHA:policy/risk-policy.yml" > /tmp/base-risk-policy.yml 2>/dev/null || cp policy/risk-policy.yml /tmp/base-risk-policy.yml
          FILES=$(git diff --name-only "$BASE_SHA" "$HEAD_SHA" | paste -sd, -)
          ADD=$(git diff --shortstat "$BASE_SHA" "$HEAD_SHA" | grep -oE '[0-9]+ insertion' | grep -oE '[0-9]+' || echo 0)
          DEL=$(git diff --shortstat "$BASE_SHA" "$HEAD_SHA" | grep -oE '[0-9]+ deletion' | grep -oE '[0-9]+' || echo 0)
          TESTS=""; echo "$FILES" | grep -q 'tests/' && TESTS="--tests-changed"
          git diff "$BASE_SHA" "$HEAD_SHA" > /tmp/pr.diff
          python3 scripts/factory/risk_score.py --policy /tmp/base-risk-policy.yml --files "$FILES" --additions "${ADD:-0}" --deletions "${DEL:-0}" $TESTS --sample-key "$PR_NUMBER" --diff-file /tmp/pr.diff
      - name: Binary routing advisory, sabotage anti-gaming from base
        if: github.event_name == 'pull_request'
        env:
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
          HEAD_SHA: ${{ github.event.pull_request.head.sha }}
          PR_LABELS: ${{ join(github.event.pull_request.labels.*.name, ',') }}
        run: |
          git diff "$BASE_SHA" "$HEAD_SHA" > /tmp/pr.diff
          FILES=$(git diff --name-only "$BASE_SHA" "$HEAD_SHA" | paste -sd, -)
          echo "binary route (advisory, reviewer routing):"; mapfile -d "" -t F < <(git diff --name-only -z "$BASE_SHA" "$HEAD_SHA"); python3 scripts/factory/binary_risk.py "${F[@]}" < /tmp/pr.diff
          POLICY=""; case ",$PR_LABELS," in *,policy-approved,*) POLICY="--policy-approved" ;; esac
          git show "$BASE_SHA:scripts/factory/sabotage_suite.py" > /tmp/base_sabotage.py 2>/dev/null || cp scripts/factory/sabotage_suite.py /tmp/base_sabotage.py; grep -q __main__ /tmp/base_sabotage.py || { echo "base detector has no CLI (first introduction, head detector + policy + security review)"; cp scripts/factory/sabotage_suite.py /tmp/base_sabotage.py; }; python3 /tmp/base_sabotage.py /tmp/pr.diff "$FILES" $POLICY
      - name: PHP lint, WPCS, PHPStan, unit tests
        run: |
          if [ -d wp-content ]; then
            find wp-content -name '*.php' -print0 | xargs -0 -r -n1 php -l
            composer install --no-interaction --prefer-dist
            composer run lint
            composer run phpstan
          fi
          python3 scripts/factory/check_plugin_contract.py
          python3 scripts/factory/check_owasp_policy.py
          python3 tests/run.py
  fast-security:
    runs-on: ubuntu-latest
    timeout-minutes: 8
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
          fetch-depth: 0
      - uses: gitleaks/gitleaks-action@ff98106e4c7b2bc287b24eaf42907196329070c7 # v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      - name: Semgrep fast SAST
        run: |
          pipx install semgrep
          semgrep scan --config p/php --config p/javascript \
            --config p/owasp-top-ten --error .
      - name: Trivy critical and high scan
        run: |
          docker run --rm -v "$PWD:/work" -w /work \
            ghcr.io/aquasecurity/trivy:0.58.2 fs \
            --scanners vuln,secret,misconfig \
            --severity CRITICAL,HIGH --exit-code 1 .
      - name: Zizmor workflow audit
        run: |
          pipx install zizmor
          zizmor --offline --min-severity medium .github/workflows/
  playwright-e2e:
    runs-on: ubuntu-latest
    timeout-minutes: 6
    container:
      image: mcr.microsoft.com/playwright:v1.49.0-noble
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
      - name: Playwright smoke gate (mobile and desktop, light and dark)
        env:
          STAGING_URL: ${{ secrets.STAGING_URL }}
        run: |
          npm install --no-save playwright@1.49.0
          UI_CHANGED=1 node scripts/qa_gate.mjs
  publish-dashboard:
    needs: [php-wpcs-and-unit, fast-security, playwright-e2e]
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    permissions:
      contents: read
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5
        with:
          python-version: "3.12"
      - name: Build dashboard telemetry
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: >-
          python3 scripts/factory/build_dashboard.py --env dev
          --out docs/dashboard/telemetry.json
      - uses: actions/configure-pages@983d7736d9b0ae728b81ab479565c72886d7745b # v5
      - uses: actions/upload-pages-artifact@56afc609e74202658d3ffba0e8f6dda462b719fa # v3
        with:
          path: docs/dashboard
      - id: deployment
        uses: actions/deploy-pages@d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e # v4
EOF_DEVCI

cat <<'EOF_AUTOMERGE' > .github/workflows/dev-auto-merge.yml
name: Dev Auto-Merge Gate
# Runs on default-branch code only; never checks out pull-request head
# code, so fork pull requests cannot execute privileged code here.
"on":
  issue_comment: # zizmor: ignore[dangerous-triggers] default-branch code only, never checks out PR head
    types: [created, edited]
  check_suite:
    types: [completed]
permissions:
  contents: write
  pull-requests: write
jobs:
  evaluate-merge:
    if: >-
      github.event_name == 'check_suite' ||
      github.event.issue.pull_request != null
    runs-on: ubuntu-latest
    timeout-minutes: 3
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
      - uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065 # v5
        with:
          python-version: "3.12"
      - name: Verify CI green and fail-closed reviewer verdict
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: python3 scripts/factory/auto_merge_gate.py
EOF_AUTOMERGE

cat <<'EOF_PROD' > .github/workflows/prod-release.yml
name: Prod Deep Security and Release Gate
"on":
  pull_request:
    branches: [release/prod]
  push:
    branches: [release/prod]
  workflow_dispatch:
permissions:
  contents: read
  pull-requests: read
jobs:
  deep-security-audit:
    permissions:
      contents: read
      pull-requests: read
      security-events: write
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
          fetch-depth: 0
      - name: Full-history Gitleaks scan
        uses: gitleaks/gitleaks-action@ff98106e4c7b2bc287b24eaf42907196329070c7 # v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
      - name: Trivy full scan and CycloneDX SBOM
        run: |
          docker run --rm -v "$PWD:/work" -w /work \
            ghcr.io/aquasecurity/trivy:0.58.2 fs \
            --format cyclonedx --output sbom-prod.json \
            --severity CRITICAL,HIGH,MEDIUM --exit-code 1 .
      - name: Check forbidden debug artifacts
        run: |
          if [ -d wp-content ]; then
            ! grep -RInE 'var_dump\(|WP_DEBUG.{0,4}true' wp-content/
          fi
      # No dynamic scan against any real URL from this public repo:
      # target URLs and findings stay private. Run DAST separately.
      - uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4
        with:
          name: prod-security-sbom
          path: sbom-prod.json
  deploy-production-placeholder:
    needs: deep-security-audit
    if: github.event_name != 'pull_request'
    runs-on: ubuntu-latest
    environment:
      name: production
    steps:
      - name: Placeholder only, does not deploy
        run: |
          echo "PLACEHOLDER: no deployment is performed by this job."
          echo "Production is out of scope for this pilot. A real deploy"
          echo "needs owner approval and a separately reviewed deploy step."
EOF_PROD

cat <<'EOF_BUGHUNTER' > .github/workflows/bug-hunter.yml
name: Generic Quality Sweep (no public security findings)
"on":
  schedule:
    - cron: "0 */6 * * *"
  workflow_dispatch:
permissions:
  contents: read
  issues: write
jobs:
  scan-and-file:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
      - name: Generic quality scan (security findings are never filed)
        run: |
          pipx install semgrep
          semgrep scan --config p/php --config p/javascript \
            --json -o semgrep.json || true
      - name: File generic quality issues only (max 2 per UTC day)
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: >-
          python3 scripts/factory/file_bug_issues.py
          --semgrep semgrep.json --max-daily 2
EOF_BUGHUNTER

cat <<'EOF_VERDICT' > scripts/factory/verdict_parser.py
"""Fail-closed parser for reviewer verdicts bound to an exact head SHA."""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone

VERDICT_RE = re.compile(r"^VERDICT (PASS|FAIL) reviewer head=([0-9a-f]{40})$")


@dataclass(frozen=True)
class VerdictResult:
    countable: bool
    reason: str | None = None
    verdict: str | None = None
    head: str | None = None


def _to_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def parse_verdict(body, *, current_head, author, trusted_authors,
                  on_pull_request):
    if not on_pull_request:
        return VerdictResult(False, reason="on_issue_not_pr")
    if author not in trusted_authors:
        return VerdictResult(False, reason="untrusted_author")
    first_line = (body or "").split("\n", 1)[0].rstrip("\r").strip(" \t")
    if not first_line or first_line[0] in ">#`":
        return VerdictResult(False, reason="wrong_format")
    match = VERDICT_RE.match(first_line)
    if not match:
        return VerdictResult(False, reason="wrong_format")
    verdict, head = match.groups()
    if head != current_head:
        return VerdictResult(False, reason="stale_head",
                             verdict=verdict, head=head)
    return VerdictResult(True, verdict=verdict, head=head)


def verdict_supersedes(stored, *, comment_id, comment_created_at):
    if stored is None:
        return True
    if stored["verdict_comment_id"] == comment_id:
        return False
    return (_to_utc(comment_created_at), comment_id) > (
        _to_utc(stored["verdict_created_at"]),
        stored["verdict_comment_id"],
    )
EOF_VERDICT

cat <<'EOF_DISPATCHER' > scripts/factory/dispatcher.py
#!/usr/bin/env python3
"""Factory dispatcher: one GraphQL query, writes a spawn plan.

Cadence is every 5 minutes with a hard finish box. The dispatcher never
spawns agents itself and has no spawn-hook variable: it atomically
writes runtime/next_spawn.json and prints it, and the Muse coordinator
reads that plan and spawns subagents natively.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HARD_FINISH_SEC = 120
HEARTBEAT_TTL_SEC = 180
ACK_TTL_SEC = 60
QUOTA_HALT_BELOW = 500
CAPS = {
    "active": 9,
    "build": 3,
    "validation": 3,
    "ready_queue": 6,
    "design": 2,
    "staging": 2,
}

GRAPHQL_QUERY = """
query($owner: String!, $name: String!) {
  rateLimit { remaining resetAt }
  repository(owner: $owner, name: $name) {
    readyIssues: issues(first: 20, states: OPEN, labels: ["ready"],
      orderBy: {field: CREATED_AT, direction: ASC}) {
      nodes { number title body labels(first: 10) { nodes { name } } }
    }
    inProgressIssues: issues(first: 20, states: OPEN,
      labels: ["in-progress"]) {
      nodes { number title body labels(first: 10) { nodes { name } } }
    }
    openPRs: pullRequests(first: 20, states: OPEN,
      orderBy: {field: UPDATED_AT, direction: DESC}) {
      nodes {
        number title headRefName headRefOid
        labels(first: 10) { nodes { name } }
        commits(last: 1) {
          nodes { commit { statusCheckRollup { state } } }
        }
        comments(last: 20) { nodes { body } }
      }
    }
  }
}
"""


def declared_paths(body):
    """Parse a 'Paths: a, b' line from an issue body into prefixes."""
    for line in (body or "").splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("paths:"):
            raw = stripped.split(":", 1)[1]
            return [p.strip().strip("/") for p in raw.split(",") if p.strip()]
    return []


def paths_overlap(left, right):
    for a in left:
        for b in right:
            if a == b or a.startswith(b + "/") or b.startswith(a + "/"):
                return True
    return False


def _labels(node):
    return {item["name"] for item in node.get("labels", {}).get("nodes", [])}


def _latest_verdict(pr_node):
    head = pr_node["headRefOid"]
    verdict = None
    for c in pr_node.get("comments", {}).get("nodes", []):
        lines = (c.get("body") or "").splitlines()
        if lines and lines[0].strip() in (
                f"VERDICT PASS reviewer head={head}",
                f"VERDICT FAIL reviewer head={head}"):
            verdict = lines[0].strip().split()[1]
    return verdict


def _spawn(**kw):
    return {**kw, "ack_required": True,
            "heartbeat_ttl_sec": HEARTBEAT_TTL_SEC}


def _lease_stale(lease, now):
    if lease is None:
        return True
    try:
        hb = datetime.fromisoformat(
            str(lease["heartbeat_at"]).replace("Z", "+00:00"))
        if hb.tzinfo is None:
            hb = hb.replace(tzinfo=timezone.utc)
        if (now - hb).total_seconds() > HEARTBEAT_TTL_SEC:
            return True
        if not lease.get("ack_at"):
            claimed = lease.get("claimed_at") or lease["heartbeat_at"]
            ct = datetime.fromisoformat(str(claimed).replace("Z", "+00:00"))
            if ct.tzinfo is None:
                ct = ct.replace(tzinfo=timezone.utc)
            return (now - ct).total_seconds() > ACK_TTL_SEC
    except (KeyError, ValueError):
        return True
    return False


def build_plan(data, leases=None, now=None):
    """Pure planning logic, unit-tested without any network access."""
    remaining = data["rateLimit"]["remaining"]
    if remaining < QUOTA_HALT_BELOW:
        return {"action": "halt_quota_low", "quota_remaining": remaining,
                "caps": CAPS, "spawns": []}
    repo = data["repository"]
    open_prs = repo["openPRs"]["nodes"]
    ready = repo["readyIssues"]["nodes"]
    in_progress = repo["inProgressIssues"]["nodes"]
    spawns, reviewers = [], 0
    builders = len(in_progress)
    counts = {"design": 0, "staging": 0}
    for issue in in_progress:
        for lane in counts:
            if lane in _labels(issue):
                counts[lane] += 1

    for pr_node in open_prs:
        if "needs-human" in _labels(pr_node):
            continue
        verdict = _latest_verdict(pr_node)
        if verdict == "PASS":
            continue
        if verdict == "FAIL":
            if builders < CAPS["build"]:
                spawns.append(_spawn(lane="builder", mode="fix_review",
                                     pr=pr_node["number"],
                                     head=pr_node["headRefOid"]))
                builders += 1
            continue
        commits = pr_node.get("commits", {}).get("nodes", [])
        rollup = None
        if commits:
            rollup = (commits[0]["commit"].get("statusCheckRollup")
                      or {}).get("state")
        if rollup == "SUCCESS" and reviewers < CAPS["validation"]:
            spawns.append(_spawn(lane="reviewer", pr=pr_node["number"],
                                 head=pr_node["headRefOid"]))
            reviewers += 1

    claimed = []
    for issue in in_progress:
        claimed.extend(declared_paths(issue.get("body")))
    if leases is not None and now is not None:
        by_issue = {lease.get("issue"): lease for lease in leases}
        for issue in in_progress:
            if _lease_stale(by_issue.get(issue["number"]), now):
                spawns.append(_spawn(lane="builder", mode="reclaim",
                                     issue=issue["number"],
                                     title=issue["title"],
                                     paths=declared_paths(
                                         issue.get("body"))))

    active = len(in_progress) + len(open_prs)
    refill = []
    for issue in ready:
        if "needs-human" in _labels(issue):
            continue
        paths = declared_paths(issue.get("body"))
        if paths and paths_overlap(paths, claimed):
            continue
        lanes = [lane for lane in counts if lane in _labels(issue)]
        if any(counts[lane] >= CAPS[lane] for lane in lanes):
            continue
        if builders >= CAPS["build"] or active >= CAPS["active"]:
            if len(refill) < CAPS["ready_queue"]:
                refill.append(issue["number"])
            continue
        spawns.append(_spawn(lane="builder", mode="new_issue",
                             issue=issue["number"], title=issue["title"],
                             paths=paths))
        claimed.extend(paths)
        builders += 1
        active += 1
        for lane in lanes:
            counts[lane] += 1

    if not spawns and not open_prs and not ready and not in_progress:
        spawns.append(_spawn(lane="proactive-hunter",
                             mode="audit_or_promote_backlog"))
    counts.update({"build": builders, "validation": reviewers,
                   "active": active})
    return {"action": "spawn", "quota_remaining": remaining,
            "caps": CAPS, "counts": counts, "ready_refill": refill,
            "spawns": spawns}


def write_plan_atomically(plan, path=Path("runtime/next_spawn.json")):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    tmp.replace(path)
    return path


def report_plan(plan, path=Path("runtime/next_spawn.json")):
    """Exception-only: True (report) on change or halt, else silent."""
    old = None
    if Path(path).exists():
        try:
            old = json.loads(Path(path).read_text(encoding="utf-8"))
        except ValueError:
            old = None
    write_plan_atomically(plan, Path(path))
    strip = lambda d: {k: v for k, v in (d or {}).items()  # noqa: E731
                       if k != "elapsed_sec"}
    return str(plan.get("action", "")).startswith("halt") or \
        strip(old) != strip(plan)


def detect_repo():
    repo = os.environ.get("FACTORY_REPO", "").strip()
    if not repo:
        repo = subprocess.check_output(
            ["gh", "repo", "view", "--json", "nameWithOwner",
             "-q", ".nameWithOwner"],
            text=True, timeout=10).strip()
    owner, name = repo.split("/", 1)
    return owner, name


def main():
    start = time.monotonic()
    owner, name = detect_repo()
    out = subprocess.check_output(
        ["gh", "api", "graphql", "-f", f"query={GRAPHQL_QUERY}",
         "-f", f"owner={owner}", "-f", f"name={name}"],
        text=True, timeout=30)
    plan = build_plan(json.loads(out)["data"])
    plan["elapsed_sec"] = round(time.monotonic() - start, 2)
    if plan["elapsed_sec"] > HARD_FINISH_SEC:
        plan = {"action": "halt_finish_box_exceeded",
                "elapsed_sec": plan["elapsed_sec"], "spawns": []}
    if report_plan(plan):
        print(json.dumps(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
EOF_DISPATCHER

cat <<'EOF_WATCHDOG' > scripts/factory/watchdog.py
#!/usr/bin/env python3
"""Watchdog: 60-second lease and heartbeat reclaimer.

Leases live in runtime/leases.json as a list of records with agent,
issue, heartbeat_at (ISO 8601 UTC), and optional worktree. A lease whose
heartbeat is older than the TTL is reclaimed and reported so the
coordinator can reassign the work. Nothing is deleted outside runtime/.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

LEASE_TTL_SEC = 180
ACK_TTL_SEC = 60
STATE_PATH = Path("runtime/watchdog_state.json")
LEASES_PATH = Path("runtime/leases.json")
MAX_ATTEMPTS = 3  # K: dead-letter after K attempts


def _parse(ts):
    dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def reclaim_expired(leases, now, ttl_sec=LEASE_TTL_SEC):
    """Return (kept, reclaimed). Pure logic, unit-tested."""
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    kept, reclaimed = [], []
    for lease in leases:
        try:
            age = (now - _parse(lease["heartbeat_at"])).total_seconds()
        except (KeyError, ValueError):
            reclaimed.append({**lease, "reason": "invalid_heartbeat"})
            continue
        if age > ttl_sec:
            reason = "dead_letter" if int(lease.get("attempt", 1)) \
                >= MAX_ATTEMPTS else "heartbeat_expired"
            reclaimed.append({**lease, "reason": reason,
                              "age_sec": round(age)})
            continue
        if not lease.get("ack_at"):
            try:
                claimed_age = (now - _parse(
                    lease.get("claimed_at")
                    or lease["heartbeat_at"])).total_seconds()
            except (KeyError, ValueError):
                claimed_age = ACK_TTL_SEC + 1
            if claimed_age > ACK_TTL_SEC:
                reclaimed.append({**lease, "reason": "ack_timeout",
                                  "age_sec": round(claimed_age)})
                continue
        kept.append(lease)
    return kept, reclaimed


def claim_lease(leases, issue, agent, now, prior_attempt=0):
    """Pull-based claim. Refuses if a live lease for issue exists.
    Fencing attempt increments past any prior attempt."""
    for lease in leases:
        if lease.get("issue") == issue and not lease.get("completed"):
            try:
                age = (now - _parse(lease["heartbeat_at"])).total_seconds()
            except (KeyError, ValueError):
                age = LEASE_TTL_SEC + 1
            if age <= LEASE_TTL_SEC:
                return leases, None
    attempt = max(prior_attempt,
                  max((int(l.get("attempt", 0)) for l in leases
                       if l.get("issue") == issue), default=0)) + 1
    lease = {"issue": issue, "agent": agent, "attempt": attempt,
             "claimed_at": now.isoformat(), "ack_at": now.isoformat(),
             "heartbeat_at": now.isoformat()}
    return [*leases, lease], lease


def complete_lease(leases, issue, attempt):
    """Idempotent completion; stale fencing attempt rejected."""
    out, ok = [], False
    for lease in leases:
        if lease.get("issue") == issue:
            if int(lease.get("attempt", 0)) != attempt:
                return leases, False
            ok = True
            lease = {**lease, "completed": True}
        out.append(lease)
    return (out, True) if ok else (leases, False)


def circuit_breaker(failures, threshold=5):
    """Open (halt spawning) at threshold consecutive failures."""
    return "open" if failures >= threshold else "closed"


def watchdog_report(kept, reclaimed, state_path=STATE_PATH):
    """Exception-only: report on change/reclaim, None when unchanged."""
    signature = json.dumps(
        {"kept": sorted(str(k.get("agent")) for k in kept),
         "reclaimed": sorted(
             f"{r.get('agent')}:{r.get('reason')}" for r in reclaimed)},
        sort_keys=True)
    state_path = Path(state_path)
    previous = None
    if state_path.exists():
        try:
            previous = json.loads(
                state_path.read_text(encoding="utf-8")).get("signature")
        except ValueError:
            previous = None
    if previous == signature:
        return None
    state_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = state_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps({"signature": signature}), encoding="utf-8")
    tmp.replace(state_path)
    if not reclaimed and previous is None:
        return None  # first sight, nothing wrong: stay silent
    return {"kept": len(kept), "reclaimed": reclaimed, "changed": True}


def main():
    leases = []
    if LEASES_PATH.exists():
        leases = json.loads(LEASES_PATH.read_text(encoding="utf-8"))
    kept, reclaimed = reclaim_expired(leases, datetime.now(timezone.utc))
    LEASES_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = LEASES_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(kept, indent=2), encoding="utf-8")
    tmp.replace(LEASES_PATH)
    report = watchdog_report(kept, reclaimed)
    if report is not None:
        print(json.dumps(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
EOF_WATCHDOG

cat <<'EOF_MERGE' > scripts/factory/auto_merge_gate.py
#!/usr/bin/env python3
"""Squash-merge agent/* PRs only when every gate passes (fail-closed)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verdict_parser import parse_verdict, verdict_supersedes  # noqa: E402

TRUSTED_AUTHORS = frozenset(
    a.strip() for a in
    os.environ.get("TRUSTED_VERDICT_AUTHORS", "sohail-adnan").split(",")
    if a.strip())
PROTECTED_PREFIXES = (".github/workflows/", "AGENTS.md", "scripts/factory/")
HIGH_RISK_MARKERS = ("payment", "checkout", "provisioning", "provider",
                     "supplier", "pricing")


def evaluate_pr(pr, trusted_authors=TRUSTED_AUTHORS):
    """Return (mergeable, reason). Pure logic, unit-tested."""
    if pr.get("isCrossRepository"):
        return False, "fork_pull_request_never_auto_merges"
    if not pr.get("headRefName", "").startswith("agent/"):
        return False, "not_agent_branch"
    labels = {item["name"] for item in pr.get("labels", [])}
    if "needs-human" in labels:
        return False, "needs_human"
    touched = [f["path"] for f in pr.get("files", [])]
    if (any(p.startswith(PROTECTED_PREFIXES) for p in touched)
            and "policy-approved" not in labels):
        return False, "protected_path_without_policy_approved"
    if (any(marker in p.lower() for p in touched
            for marker in HIGH_RISK_MARKERS)
            and "policy-approved" not in labels):
        return False, "high_risk_path_without_policy_approved"
    checks = pr.get("statusCheckRollup") or []
    if not checks:
        return False, "no_checks"
    for check in checks:
        conclusion = check.get("conclusion") or check.get("state")
        if conclusion != "SUCCESS":
            return False, "checks_not_all_success"
    head = pr["headRefOid"]
    latest = None
    for idx, comment in enumerate(pr.get("comments", [])):
        result = parse_verdict(
            comment.get("body", ""), current_head=head,
            author=(comment.get("author") or {}).get("login", ""),
            trusted_authors=trusted_authors, on_pull_request=True)
        if not result.countable:
            continue
        created = datetime.fromisoformat(
            comment["createdAt"].replace("Z", "+00:00"))
        cid = int(comment.get("databaseId") or idx + 1)
        if verdict_supersedes(latest, comment_id=cid,
                              comment_created_at=created):
            latest = {"verdict_comment_id": cid,
                      "verdict_created_at": created,
                      "verdict": result.verdict}
    if latest is None:
        return False, "no_countable_verdict"
    if latest["verdict"] != "PASS":
        return False, "latest_verdict_fail"
    return True, "ci_green_and_verdict_pass"


def gh_json(args):
    out = subprocess.check_output(["gh", *args], text=True, timeout=30)
    return json.loads(out)


def main():
    prs = gh_json(["pr", "list", "--state", "open", "--json",
                   "number,headRefName,headRefOid,isCrossRepository,"
                   "labels,files,statusCheckRollup,comments"])
    for pr in prs:
        mergeable, reason = evaluate_pr(pr)
        print(f"PR #{pr['number']}: mergeable={mergeable} reason={reason}")
        if mergeable:
            subprocess.check_call(
                ["gh", "pr", "merge", str(pr["number"]),
                 "--squash", "--delete-branch"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
EOF_MERGE

cat <<'EOF_BUGS' > scripts/factory/file_bug_issues.py
#!/usr/bin/env python3
"""File deduplicated ready,bug issues, capped per UTC day (not per run)."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

TITLE_PREFIX = "[BugSweep:"
SECURITY_MARKERS = ("security", "owasp", "xss", "sqli", "injection",
                    "csrf", "auth", "secret", "vulnerab", "crypto")


def is_publicly_fileable(finding):
    """Only generic quality findings may become public issues.

    Security findings are never filed publicly: that would disclose a
    vulnerability before a fix exists. They are counted and suppressed;
    report them privately per SECURITY.md.
    """
    check_id = str(finding.get("check_id", "")).lower()
    return not any(marker in check_id for marker in SECURITY_MARKERS)


def finding_title(finding):
    check_id = finding.get("check_id", "semgrep-rule")
    path = finding.get("path", "unknown")
    line = finding.get("start", {}).get("line", 0)
    sig = hashlib.sha256(f"{check_id}:{path}:{line}".encode()).hexdigest()[:8]
    return f"{TITLE_PREFIX}{sig}] {check_id} in {path}:{line}"


def count_filed_today(existing_issues, today):
    """Count BugSweep issues already created on this UTC date."""
    count = 0
    for issue in existing_issues:
        if not issue.get("title", "").startswith(TITLE_PREFIX):
            continue
        created = issue.get("createdAt", "")
        try:
            created_date = datetime.fromisoformat(
                created.replace("Z", "+00:00")).astimezone(
                    timezone.utc).date()
        except ValueError:
            continue
        if created_date == today:
            count += 1
    return count


def plan_filings(findings, existing_issues, today, max_daily=2):
    """Return findings to file now. Pure logic, unit-tested."""
    budget = max_daily - count_filed_today(existing_issues, today)
    if budget <= 0:
        return []
    existing_titles = {i.get("title") for i in existing_issues}
    planned = []
    for finding in findings:
        if len(planned) >= budget:
            break
        if not is_publicly_fileable(finding):
            continue
        if finding_title(finding) in existing_titles:
            continue
        planned.append(finding)
    return planned


def gh_json(args):
    out = subprocess.check_output(["gh", *args], text=True, timeout=30)
    return json.loads(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--semgrep", required=True)
    parser.add_argument("--max-daily", type=int, default=2)
    args = parser.parse_args()
    report = Path(args.semgrep)
    if not report.exists():
        print("No Semgrep report; nothing to file.")
        return 0
    findings = json.loads(report.read_text(encoding="utf-8")).get(
        "results", [])
    existing = gh_json(["issue", "list", "--state", "all", "--limit",
                        "200", "--json", "title,createdAt"])
    today = datetime.now(timezone.utc).date()
    planned = plan_filings(findings, existing, today, args.max_daily)
    for finding in planned:
        title = finding_title(finding)
        message = finding.get("extra", {}).get(
            "message", "Generic quality finding")
        body = (
            "Automated generic quality sweep finding.\n\n"
            f"- Rule: {finding.get('check_id')}\n"
            f"- Location: {finding.get('path')}:"
            f"{finding.get('start', {}).get('line', 0)}\n"
            f"- Details: {message}\n\n"
            "Acceptance: failing test first, fix per AGENTS.md, "
            "python3 tests/run.py and dev CI green.\n")
        subprocess.check_call(
            ["gh", "issue", "create", "--title", title, "--body", body,
             "--label", "ready,bug"])
    print(f"Filed {len(planned)} new bug issue(s); "
          f"daily cap is {args.max_daily} per UTC day.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
EOF_BUGS

cat <<'EOF_DASH_PY' > scripts/factory/build_dashboard.py
#!/usr/bin/env python3
"""Build public-safe dashboard telemetry JSON (counts and gates only).

Never publishes endpoints, URLs, quota, or internal state: this
repository and its Pages dashboard are public.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def gh_json(args):
    try:
        out = subprocess.check_output(["gh", *args], text=True, timeout=15)
        return json.loads(out)
    except Exception:
        return {}


def build_payload(env, open_prs, ready, needs_human):
    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": env,
        "doc": {
            "open_prs": len(open_prs) if isinstance(open_prs, list) else 0,
            "ready_queue": len(ready) if isinstance(ready, list) else 0,
            "needs_human": (len(needs_human)
                            if isinstance(needs_human, list) else 0),
        },
        "soc": {
            "gates_enforced": ["Day-1-TDD", "WPCS", "Gitleaks",
                               "Semgrep", "Trivy", "Zizmor",
                               "Playwright-E2E"],
            "prod_human_approval": "required (repository owner)",
            "last_pipeline_env": env,
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", default="dev")
    parser.add_argument("--out", default="docs/dashboard/telemetry.json")
    args = parser.parse_args()
    payload = build_payload(
        args.env,
        gh_json(["pr", "list", "--state", "open", "--json", "number"]),
        gh_json(["issue", "list", "--label", "ready", "--json", "number"]),
        gh_json(["issue", "list", "--label", "needs-human",
                 "--json", "number"]),
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

EOF_DASH_PY
chmod +x scripts/factory/*.py

cat <<'EOF_RUN' > tests/run.py
#!/usr/bin/env python3
"""Day-1 test runner: 100% pass bar, no quarantined tests."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    rc = subprocess.call(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests",
         "-p", "test_*.py", "-v"], cwd=root)
    if rc != 0:
        return rc
    phpunit = root / "vendor" / "bin" / "phpunit"
    if phpunit.exists():
        return subprocess.call([str(phpunit), "--colors=never"], cwd=root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
EOF_RUN
chmod +x tests/run.py

cat <<'EOF_T_VERDICT' > tests/test_verdict_parser.py
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scripts" / "factory"))
from verdict_parser import parse_verdict, verdict_supersedes  # noqa: E402

HEAD = "a" * 40
OLD = "b" * 40
TRUSTED = frozenset({"sohail-adnan"})


def parse(body, author="sohail-adnan", on_pr=True, head=HEAD):
    return parse_verdict(body, current_head=head, author=author,
                         trusted_authors=TRUSTED, on_pull_request=on_pr)


class TestVerdictParser(unittest.TestCase):
    def test_valid_pass_and_fail(self):
        self.assertTrue(parse(f"VERDICT PASS reviewer head={HEAD}").countable)
        self.assertEqual(
            parse(f"VERDICT FAIL reviewer head={HEAD}\n- Fix nonce").verdict,
            "FAIL")

    def test_fail_closed_cases(self):
        cases = [
            (parse(f"prose\nVERDICT PASS reviewer head={HEAD}"),
             "wrong_format"),
            (parse(f"> VERDICT PASS reviewer head={HEAD}"), "wrong_format"),
            (parse(f"VERDICT PASS reviewer head={OLD}"), "stale_head"),
            (parse(f"VERDICT PASS reviewer head={HEAD}",
                   author="random-bot"), "untrusted_author"),
            (parse(f"VERDICT PASS reviewer head={HEAD}", on_pr=False),
             "on_issue_not_pr"),
            (parse(""), "wrong_format"),
        ]
        for result, reason in cases:
            self.assertFalse(result.countable)
            self.assertEqual(result.reason, reason)

    def test_supersedes_is_utc_safe(self):
        stored = {"verdict_comment_id": 1,
                  "verdict_created_at": datetime(2026, 12, 19, 12, 0)}
        later = datetime(2026, 12, 19, 12, 5, tzinfo=timezone.utc)
        self.assertTrue(verdict_supersedes(
            stored, comment_id=2, comment_created_at=later))
        self.assertFalse(verdict_supersedes(
            stored, comment_id=1,
            comment_created_at=datetime(2026, 12, 19, 12, 0)))


if __name__ == "__main__":
    unittest.main()
EOF_T_VERDICT

cat <<'EOF_T_DISP' > tests/test_dispatcher.py
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scripts" / "factory"))
from dispatcher import (CAPS, build_plan, declared_paths,  # noqa: E402
                        paths_overlap, write_plan_atomically)


def issue(number, paths="", labels=None):
    body = f"Paths: {paths}" if paths else ""
    return {"number": number, "title": f"Issue {number}", "body": body,
            "labels": {"nodes": [{"name": n} for n in (labels or [])]}}


def data(ready=None, in_progress=None, prs=None, remaining=4000):
    return {"rateLimit": {"remaining": remaining},
            "repository": {
                "readyIssues": {"nodes": ready or []},
                "inProgressIssues": {"nodes": in_progress or []},
                "openPRs": {"nodes": prs or []}}}


class TestDispatcher(unittest.TestCase):
    def test_caps_match_approved_values(self):
        self.assertEqual(CAPS, {"active": 9, "build": 3, "validation": 3,
                                "ready_queue": 6, "design": 2, "staging": 2})

    def test_quota_halt_below_500(self):
        plan = build_plan(data(ready=[issue(1)], remaining=499))
        self.assertEqual(plan["action"], "halt_quota_low")
        self.assertEqual(plan["spawns"], [])

    def test_build_cap_and_overlap_guard(self):
        ready = [issue(1, "wp-content/plugins/a"),
                 issue(2, "wp-content/plugins/a/sub"),
                 issue(3, "wp-content/plugins/b"),
                 issue(4, "wp-content/plugins/c"),
                 issue(5, "wp-content/plugins/d")]
        plan = build_plan(data(ready=ready))
        builders = [s for s in plan["spawns"] if s["lane"] == "builder"]
        self.assertEqual([b["issue"] for b in builders], [1, 3, 4])

    def test_in_progress_paths_block_overlap(self):
        plan = build_plan(data(
            ready=[issue(2, "wp-content/themes/x")],
            in_progress=[issue(1, "wp-content/themes/x")]))
        self.assertEqual(plan["spawns"], [])

    def test_paths_parsing_and_overlap(self):
        self.assertEqual(declared_paths("Paths: a/b, c/d"), ["a/b", "c/d"])
        self.assertTrue(paths_overlap(["a/b"], ["a"]))
        self.assertFalse(paths_overlap(["a/b"], ["a/c"]))

    def test_atomic_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runtime" / "next_spawn.json"
            write_plan_atomically({"spawns": []}, path)
            self.assertEqual(json.loads(path.read_text()), {"spawns": []})
            self.assertFalse(path.with_suffix(".json.tmp").exists())


if __name__ == "__main__":
    unittest.main()
EOF_T_DISP

cat <<'EOF_T_WATCH' > tests/test_watchdog.py
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scripts" / "factory"))
from watchdog import reclaim_expired  # noqa: E402

NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)


def lease(agent, age_sec):
    ts = (NOW - timedelta(seconds=age_sec)).isoformat()
    return {"agent": agent, "issue": 1, "heartbeat_at": ts}


class TestWatchdog(unittest.TestCase):
    def test_fresh_kept_expired_reclaimed(self):
        kept, reclaimed = reclaim_expired(
            [lease("a", 30), lease("b", 600)], NOW, ttl_sec=180)
        self.assertEqual([k["agent"] for k in kept], ["a"])
        self.assertEqual(reclaimed[0]["agent"], "b")
        self.assertEqual(reclaimed[0]["reason"], "heartbeat_expired")

    def test_invalid_heartbeat_reclaimed(self):
        kept, reclaimed = reclaim_expired(
            [{"agent": "x", "heartbeat_at": "not-a-date"}], NOW)
        self.assertEqual(kept, [])
        self.assertEqual(reclaimed[0]["reason"], "invalid_heartbeat")


if __name__ == "__main__":
    unittest.main()
EOF_T_WATCH

cat <<'EOF_T_MERGE' > tests/test_auto_merge_gate.py
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scripts" / "factory"))
from auto_merge_gate import evaluate_pr  # noqa: E402

HEAD = "a" * 40


def pr(**overrides):
    base = {
        "headRefName": "agent/issue-1",
        "headRefOid": HEAD,
        "labels": [],
        "files": [{"path": "wp-content/plugins/x/x.php"}],
        "statusCheckRollup": [{"conclusion": "SUCCESS"}],
        "comments": [{
            "body": f"VERDICT PASS reviewer head={HEAD}",
            "author": {"login": "sohail-adnan"},
            "createdAt": "2026-12-19T12:00:00Z",
            "databaseId": 10,
        }],
    }
    base.update(overrides)
    return base


class TestAutoMergeGate(unittest.TestCase):
    def test_happy_path(self):
        self.assertEqual(evaluate_pr(pr()),
                         (True, "ci_green_and_verdict_pass"))

    def test_blocks(self):
        cases = [
            (pr(headRefName="feature/x"), "not_agent_branch"),
            (pr(isCrossRepository=True),
             "fork_pull_request_never_auto_merges"),
            (pr(files=[{"path": "wp-content/plugins/x/payment.php"}]),
             "high_risk_path_without_policy_approved"),
            (pr(labels=[{"name": "needs-human"}]), "needs_human"),
            (pr(files=[{"path": "AGENTS.md"}]),
             "protected_path_without_policy_approved"),
            (pr(statusCheckRollup=[]), "no_checks"),
            (pr(statusCheckRollup=[{"conclusion": "FAILURE"}]),
             "checks_not_all_success"),
            (pr(statusCheckRollup=[{"conclusion": None}]),
             "checks_not_all_success"),
            (pr(comments=[]), "no_countable_verdict"),
        ]
        for candidate, reason in cases:
            self.assertEqual(evaluate_pr(candidate), (False, reason))

    def test_policy_approved_protected_path_allowed(self):
        ok, _ = evaluate_pr(pr(
            files=[{"path": "scripts/factory/dispatcher.py"}],
            labels=[{"name": "policy-approved"}]))
        self.assertTrue(ok)

    def test_latest_fail_beats_earlier_pass(self):
        comments = pr()["comments"] + [{
            "body": f"VERDICT FAIL reviewer head={HEAD}",
            "author": {"login": "sohail-adnan"},
            "createdAt": "2026-12-19T12:05:00Z",
            "databaseId": 11,
        }]
        self.assertEqual(evaluate_pr(pr(comments=comments)),
                         (False, "latest_verdict_fail"))


if __name__ == "__main__":
    unittest.main()
EOF_T_MERGE

cat <<'EOF_T_BUGS' > tests/test_file_bug_issues.py
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "scripts" / "factory"))
from file_bug_issues import (count_filed_today, finding_title,  # noqa: E402
                             is_publicly_fileable, plan_filings)

TODAY = date(2026, 12, 19)


def finding(n):
    return {"check_id": f"rule-{n}", "path": f"wp-content/x{n}.php",
            "start": {"line": n}, "extra": {"message": "m"}}


def existing(n, created):
    return {"title": finding_title(finding(n)), "createdAt": created}


class TestBugFiler(unittest.TestCase):
    def test_daily_cap_not_per_run(self):
        already = [existing(90, "2026-12-19T01:00:00Z"),
                   existing(91, "2026-12-19T05:00:00Z")]
        self.assertEqual(count_filed_today(already, TODAY), 2)
        self.assertEqual(
            plan_filings([finding(1), finding(2)], already, TODAY), [])

    def test_yesterday_does_not_consume_budget(self):
        already = [existing(90, "2026-12-18T23:00:00Z")]
        planned = plan_filings(
            [finding(1), finding(2), finding(3)], already, TODAY)
        self.assertEqual(len(planned), 2)

    def test_security_findings_never_filed_publicly(self):
        sec = {"check_id": "php.lang.security.xss", "path": "x.php",
               "start": {"line": 1}, "extra": {"message": "m"}}
        self.assertFalse(is_publicly_fileable(sec))
        self.assertEqual(plan_filings([sec], [], TODAY), [])

    def test_dedupe_by_title(self):
        already = [existing(1, "2026-12-18T10:00:00Z")]
        planned = plan_filings([finding(1), finding(2)], already, TODAY)
        self.assertEqual([finding_title(p) for p in planned],
                         [finding_title(finding(2))])


if __name__ == "__main__":
    unittest.main()
EOF_T_BUGS

cat <<'EOF_CONTRACT' > scripts/factory/check_contract.py
#!/usr/bin/env python3
"""Machine-checkable contract proof for specs/SPEC-<issue>.md.

High risk: requires/ensures/invariants/forbidden/failure(+rollback).
Low risk: requires/ensures/forbidden. Every clause maps in the Evidence
table to test:<path> (must exist), ci:<check>, or probe:<name>.
Weakening a clause vs --base needs --policy-approved. Fail closed.
"""
import argparse, pathlib, re, sys
CLAUSE = re.compile(r"^- ((?:requires|ensures|invariants|forbidden|failure)-\d+): ([^\n]+)$", re.M)
CI_CHECKS={"php-wpcs-and-unit","fast-security","playwright-e2e","publish-dashboard"}
PROBES={"secret-scan","reviewer","reviewer-contract-correctness","reviewer-exact-head","playwright"}
HIGH_WORDS=("payment","login","supplier","security","auth","secret","checkout","provisioning","provider","pricing","credential","password","protected","scripts/factory",".github/workflows","agents.md")
EVID = re.compile(r"^\|\s*([a-z]+-\d+)\s*\|\s*(test|ci|probe):([^\s|]+)\s*\|", re.M)
HIGH = {"requires", "ensures", "invariants", "forbidden", "failure"}
LOW = {"requires", "ensures", "forbidden"}
METRICS = ("rework_rounds", "escaped_defects", "lead_time", "tokens")

def clauses(text): return dict(CLAUSE.findall(text))
def dupes(items):
    seen=set(); return [x for x in items if x in seen or seen.add(x)]

def check(path, root=None, base_text=None, policy_approved=False):
    text = pathlib.Path(path).read_text(); root = pathlib.Path(root or ".")
    errors = []
    risks = re.findall(r"^Risk:\s*(high|low)\s*$", text, re.M)
    if not risks: return ["missing 'Risk: high|low'"]
    m = re.search(r"^Risk:\s*(high|low)\s*$", text, re.M)
    need = HIGH if m.group(1) == "high" else LOW
    found = clauses(text); kinds = {k.rsplit("-", 1)[0] for k in found}
    if len(risks)>1: errors.append("duplicate Risk line")
    for d in dupes([c for c,_ in CLAUSE.findall(text)]): errors.append(f"duplicate clause {d}")
    for cid in re.findall(r"^- ((?:requires|ensures|invariants|forbidden|failure)-\d+):\s*$", text, re.M):
        errors.append(f"{cid} empty clause")
    for d in dupes([c for c,_,_ in EVID.findall(text)]): errors.append(f"duplicate evidence {d}")
    for cid,val in found.items():
        if len(val.strip())<10: errors.append(f"{cid} clause text too short")
    if m.group(1)=="low" and any(w in text.lower() for w in HIGH_WORDS):
        errors.append("low risk but high-risk keywords present; use Risk: high")
    for k in sorted(need - kinds): errors.append(f"missing {k} clause")
    if m.group(1) == "high" and not any(
            "rollback" in v.lower() for k, v in found.items() if k.startswith("failure")):
        errors.append("failure clause must state rollback")
    evid = dict((c, (t, v)) for c, t, v in EVID.findall(text))
    for cid in found:
        if cid not in evid: errors.append(f"{cid} has no evidence mapping"); continue
        kind, ref = evid[cid]
        if kind == "ci" and ref not in CI_CHECKS: errors.append(f"{cid} unknown ci check {ref}")
        if kind == "probe" and ref not in PROBES: errors.append(f"{cid} unknown probe {ref}")
        if kind == "test":
            f,_,fn = ref.partition("::")
            fp = root / f
            resolved = fp.resolve(); tests_dir = (root/"tests").resolve()
            if f.startswith("/") or tests_dir not in resolved.parents or not fp.is_file():
                errors.append(f"{cid} evidence test invalid: {ref}")
            elif fn and not re.search(rf"def {re.escape(fn)}\b", fp.read_text()):
                errors.append(f"{cid} test not found: {ref}")
    for metric in METRICS:
        if len(re.findall(rf"^{metric}:", text, re.M))>1: errors.append(f"duplicate metric {metric}")
        if not re.search(rf"^{metric}:\s*(unknown|\d+.*)$", text, re.M):
            errors.append(f"missing metric {metric} (use unknown, never invent)")
    if base_text and not policy_approved:
        base = clauses(base_text)
        if re.search(r"^Risk:\s*high", base_text, re.M) and m.group(1)=="low":
            errors.append("risk downgrade without policy-approved")
        base_evid = dict((c,(t,v)) for c,t,v in EVID.findall(base_text))
        for cid, val in base.items():
            if found.get(cid) != val:
                errors.append(f"{cid} weakened/removed without policy-approved")
            if evid.get(cid) != base_evid.get(cid):
                errors.append(f"{cid} evidence changed without policy-approved")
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
EOF_CONTRACT
cat <<'EOF_T_CONTRACT' > tests/test_check_contract.py
import importlib.util, pathlib, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "check_contract", ROOT / "scripts/factory/check_contract.py")
cc = importlib.util.module_from_spec(spec); spec.loader.exec_module(cc)
HIGH = """# SPEC-9
Risk: high
## Contract
- requires-1: dry-run on
- ensures-1: validator exits 0
- invariants-1: no secrets
- forbidden-1: live charge
- failure-1: fail closed; rollback: revert PR
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test_check_contract.py |
| ensures-1 | ci:php-wpcs-and-unit |
| invariants-1 | probe:secret-scan |
| forbidden-1 | test:tests/test_check_contract.py |
| failure-1 | probe:reviewer |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
"""
class ContractTest(unittest.TestCase):
    def check(self, text, **kw):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "SPEC-9.md"; p.write_text(text)
            return cc.check(p, root=ROOT, **kw)
    def test_high_contract_passes(self): self.assertEqual(self.check(HIGH), [])
    def test_missing_clause_fails(self):
        self.assertTrue(self.check(HIGH.replace("- forbidden-1: live charge\n", "")))
    def test_unmapped_clause_fails(self):
        self.assertTrue(self.check(HIGH.replace("| forbidden-1 | test:tests/test_check_contract.py |\n", "")))
    def test_missing_test_file_fails(self):
        self.assertTrue(self.check(HIGH.replace("tests/test_check_contract.py", "tests/nope.py")))
    def test_low_risk_short_contract(self):
        low = HIGH.replace("Risk: high", "Risk: low").replace("live charge","bad output").replace("secret-scan","reviewer")
        for line in ("- invariants-1: no secrets\n", "- failure-1: fail closed; rollback: revert PR\n"):
            low = low.replace(line, "")
        self.assertEqual(self.check(low), [])
    def test_weakening_needs_policy(self):
        weaker = HIGH.replace("no secrets", "few secrets")
        self.assertTrue(self.check(weaker, base_text=HIGH))
        self.assertEqual(self.check(weaker, base_text=HIGH, policy_approved=True), [])
    def test_fake_evidence_fails(self):
        self.assertTrue(self.check(HIGH.replace("ci:php-wpcs-and-unit","ci:nope")))
        self.assertTrue(self.check(HIGH.replace("probe:secret-scan","probe:nope")))
        self.assertTrue(self.check(HIGH.replace("test:tests/test_check_contract.py","test:/etc/passwd",1)))
    def test_duplicate_and_short_fail(self):
        self.assertTrue(self.check(HIGH+"- forbidden-1: nothing at all here\n"))
        self.assertTrue(self.check(HIGH.replace("no secrets","x")))
    def test_downgrade_fails(self):
        self.assertTrue(self.check(HIGH.replace("Risk: high","Risk: low"),base_text=HIGH))
        self.assertTrue(self.check(HIGH.replace("test:tests/test_check_contract.py","probe:reviewer",1),base_text=HIGH))
    def test_traversal_and_fake_fn_fail(self):
        self.assertTrue(self.check(HIGH.replace("test:tests/test_check_contract.py","test:tests/../AGENTS.md",1)))
        self.assertTrue(self.check(HIGH.replace("test:tests/test_check_contract.py","test:tests/test_check_contract.py::import",1)))
    def test_empty_clause_and_dup_risk_fail(self):
        self.assertTrue(self.check(HIGH.replace("- requires-1: dry-run on","- requires-1: \n- requires-2: dry-run on")))
        self.assertTrue(self.check("Risk: low\n"+HIGH))
    def test_low_risk_more_keywords_fail(self):
        low=HIGH.replace("Risk: high","Risk: low").replace("live charge","provisioning call")
        self.assertTrue(self.check(low))
if __name__ == "__main__": unittest.main()
EOF_T_CONTRACT
cat <<'EOF_SPECS' > specs/README.md
# Specs

One file per issue that introduces a new feature or contract:
`SPEC-<issue>.md`, added or updated in the same pull request as the
failing test and the implementation.

## Template (copy to SPEC-<issue>.md)
    # SPEC-<issue> <title>
    Risk: high|low
    ## Contract
    - requires-1: <caller/issue must prove before build; not a runtime check>
    - ensures-1: <holds on return / when the PR merges>
    - invariants-1: <ghost/model fact kept true throughout; high risk only>
    - forbidden-1: <must never happen; factory addition, cf. never_panics>
    - failure-1: <fail behaviour>; rollback: <undo>; high risk only
    Clauses are evidence goals (adapted from Rattle proof goals,
    https://rattlehandbook.com/guides/contracts): the PR blocks
    unless every clause is proved by its mapped evidence. This is
    evidence, not formal proof.
    ## Evidence
    | Clause | Evidence |
    |---|---|
    | requires-1 | test:tests/test_<name>.py |
    | ensures-1 | ci:<check-name> |
    | forbidden-1 | probe:<reviewer-probe> |
    ## Metrics
    rework_rounds: unknown
    escaped_defects: unknown
    lead_time: unknown
    tokens: unknown
Validate: python3 scripts/factory/check_contract.py specs/SPEC-<issue>.md
EOF_SPECS
cat <<'EOF_QA' > scripts/qa_gate.mjs
// Playwright smoke gate: mobile + desktop, light + dark evidence.
// Without STAGING_URL it verifies nothing live and exits 0, saying so.
const targetUrl = process.env.STAGING_URL || "";

if (!targetUrl) {
  console.log("STAGING_URL not set; skipping live Playwright smoke gate.");
  process.exit(0);
}

const { chromium } = await import("playwright");
const browser = await chromium.launch();
const views = [
  { name: "desktop-light", width: 1440, height: 900, scheme: "light" },
  { name: "desktop-dark", width: 1440, height: 900, scheme: "dark" },
  { name: "mobile-light", width: 390, height: 844, scheme: "light" },
  { name: "mobile-dark", width: 390, height: 844, scheme: "dark" },
];

try {
  for (const view of views) {
    const context = await browser.newContext({
      viewport: { width: view.width, height: view.height },
      colorScheme: view.scheme,
    });
    const page = await context.newPage();
    const response = await page.goto(targetUrl, {
      waitUntil: "domcontentloaded",
      timeout: 20000,
    });
    if (!response || response.status() >= 400) {
      throw new Error(
        `Staging smoke failed (${view.name}) status ${response?.status()}`,
      );
    }
    await page.screenshot({ path: `test-results/${view.name}.png` });
    await context.close();
    console.log(`Playwright smoke passed: ${view.name}`);
  }
} finally {
  await browser.close();
}
EOF_QA

cat <<'EOF_TELEMETRY' > docs/dashboard/telemetry.json
{
  "generated_at_utc": "bootstrap",
  "environment": "bootstrap",
  "doc": { "open_prs": 0, "ready_queue": 0, "needs_human": 0 },
  "soc": {
    "gates_enforced": ["Day-1-TDD", "WPCS", "Gitleaks", "Semgrep",
                        "Trivy", "Zizmor", "Playwright-E2E"],
    "prod_human_approval": "required (repository owner)",
    "last_pipeline_env": "bootstrap"
  }
}
EOF_TELEMETRY

cat <<'EOF_DASH_HTML' > docs/dashboard/index.html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lean Factory v2 Pilot Monitor</title>
<style>
  body { font-family: system-ui, sans-serif; background: #0b0f17;
         color: #e5e7eb; margin: 0; padding: 24px; }
  h1 { font-size: 1.4rem; margin: 0 0 8px; }
  .meta { color: #9ca3af; font-size: 0.85rem; margin-bottom: 24px; }
  .grid { display: grid; gap: 16px;
          grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); }
  .card { background: #111827; border: 1px solid #1f2937;
          border-radius: 10px; padding: 18px; }
  .card h2 { font-size: 1rem; color: #60a5fa; margin: 0 0 12px;
             text-transform: uppercase; letter-spacing: 0.05em; }
  .metric { display: flex; justify-content: space-between; gap: 12px;
            padding: 6px 0; border-bottom: 1px solid #1f2937; }
  .ok { color: #34d399; font-weight: 600; }
  .warn { color: #fbbf24; font-weight: 600; }
  .bad { color: #f87171; font-weight: 600; }
</style>
</head>
<body>
<h1>Lean Factory v2 Pilot</h1>
<p class="meta" id="meta">Loading telemetry...</p>
<div class="grid">
  <section class="card"><h2>DOC - Delivery</h2><div id="doc"></div></section>
  <section class="card"><h2>SOC - Security</h2><div id="soc"></div></section>
</div>
<script>
// All telemetry values are inserted with textContent only. No markup-string insertion
// is used, so a hostile telemetry value cannot inject markup.
function metric(parent, label, value, cls) {
  const row = document.createElement("div");
  row.className = "metric";
  const name = document.createElement("span");
  name.textContent = label;
  const val = document.createElement("strong");
  val.textContent = String(value);
  if (cls) val.className = cls;
  row.append(name, val);
  parent.append(row);
}

fetch("./telemetry.json?t=" + Date.now())
  .then((r) => r.json())
  .then((d) => {
    document.getElementById("meta").textContent =
      "Updated: " + d.generated_at_utc + " | Run: " + d.environment;
    const doc = document.getElementById("doc");
    metric(doc, "Ready queue", d.doc.ready_queue);
    metric(doc, "Open PRs", d.doc.open_prs);
    metric(doc, "Needs human", d.doc.needs_human,
           d.doc.needs_human > 0 ? "warn" : "ok");
    const soc = document.getElementById("soc");
    metric(soc, "Active gates", d.soc.gates_enforced.join(", "));
    metric(soc, "Prod gate", d.soc.prod_human_approval, "ok");
  })
  .catch((err) => {
    document.getElementById("meta").textContent =
      "Telemetry unavailable: " + err.message;
  });
</script>
</body>
</html>
EOF_DASH_HTML

cat <<'EOF_STAGING_DEPLOY' > .github/workflows/staging-deploy.yml
name: Staging Deploy (test2 only)
# Rollback: revert the offending PR (removes changes) or redeploy
# previous main via workflow_dispatch; then smoke must pass again.
# Traceability: issue -> spec -> PR -> this deploy -> smoke job.
"on":
  push:
    branches: [main]
  workflow_dispatch:
concurrency:
  group: staging-deploy-test2
  cancel-in-progress: false
permissions:
  contents: read
jobs:
  deploy:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    outputs:
      deployed: ${{ steps.gate.outputs.deployed }}
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
      - id: gate
        name: Check test2 secrets by name (values never printed)
        env:
          TEST2_FTP_HOST: ${{ secrets.TEST2_FTP_HOST }}
          TEST2_FTP_USERNAME: ${{ secrets.TEST2_FTP_USERNAME }}
          TEST2_FTP_PASSWORD: ${{ secrets.TEST2_FTP_PASSWORD }}
          TEST2_FTP_SERVER_DIR: ${{ secrets.TEST2_FTP_SERVER_DIR }}
          TEST2_URL: ${{ secrets.TEST2_URL }}
        run: |
          missing=""
          for name in TEST2_FTP_HOST TEST2_FTP_USERNAME \
              TEST2_FTP_PASSWORD TEST2_FTP_SERVER_DIR TEST2_URL; do
            [ -n "${!name}" ] || missing="$missing $name"
          done
          if [ -n "$missing" ]; then
            echo "::notice::Missing secret names:$missing - skipping staging deploy and smoke (not Done, unproven)"
            echo "deployed=false" >> "$GITHUB_OUTPUT"
            exit 0
          fi
          case "$TEST2_URL" in
            https://test2.blackbyte.net|https://test2.blackbyte.net/*) ;;
            *) echo "::error::TEST2_URL must be https://test2.blackbyte.net"; exit 1 ;;
          esac
          echo "deployed=true" >> "$GITHUB_OUTPUT"
      - name: FTPS upload wp-content/plugins/example-* to test2
        if: steps.gate.outputs.deployed == 'true'
        env:
          TEST2_FTP_HOST: ${{ secrets.TEST2_FTP_HOST }}
          TEST2_FTP_USERNAME: ${{ secrets.TEST2_FTP_USERNAME }}
          TEST2_FTP_PASSWORD: ${{ secrets.TEST2_FTP_PASSWORD }}
          TEST2_FTP_SERVER_DIR: ${{ secrets.TEST2_FTP_SERVER_DIR }}
        run: |
          python3 - <<'PY'
          import ftplib, os, pathlib, posixpath
          root = pathlib.Path("wp-content/plugins")
          files = sorted(p for d in root.glob("example-*") if d.is_dir()
                         for p in d.rglob("*") if p.is_file()
                         and "tests" not in p.parts)
          if not files:
              raise SystemExit("no example-* plugin files to deploy")
          base = os.environ["TEST2_FTP_SERVER_DIR"].strip("/")
          ftp = ftplib.FTP_TLS(os.environ["TEST2_FTP_HOST"], timeout=60)
          ftp.login(os.environ["TEST2_FTP_USERNAME"],
                    os.environ["TEST2_FTP_PASSWORD"])
          ftp.prot_p()  # encrypt the data channel too (FTPS)
          made = set()
          for path in files:
              rel = path.relative_to(".").as_posix()
              remote = posixpath.join(base, rel)
              parent = posixpath.dirname(remote)
              cur = ""
              for part in parent.split("/"):
                  cur = posixpath.join(cur, part)
                  if cur not in made:
                      try:
                          ftp.mkd(cur)
                      except ftplib.error_perm:
                          pass  # already exists
                      made.add(cur)
              with path.open("rb") as fh:
                  ftp.storbinary(f"STOR {remote}", fh)
              print(f"uploaded {rel}")
          ftp.quit()
          print(f"FTPS deploy complete: {len(files)} files")
          PY
  smoke:
    needs: deploy
    if: needs.deploy.outputs.deployed == 'true'
    runs-on: ubuntu-latest
    timeout-minutes: 10
    container:
      image: mcr.microsoft.com/playwright:v1.49.0-noble
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4
        with:
          persist-credentials: false
      - name: Playwright smoke test2 (mobile/desktop, light/dark)
        env:
          TEST2_URL: ${{ secrets.TEST2_URL }}
        run: |
          npm install --no-save playwright@1.49.0
          node scripts/staging_smoke.mjs
      - uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4
        if: always()
        with:
          name: staging-smoke-screenshots
          path: test-results/
          if-no-files-found: ignore
EOF_STAGING_DEPLOY

cat <<'EOF_STAGING_SMOKE' > scripts/staging_smoke.mjs
// Post-deploy smoke for test2 staging only. Asserts HTTP success,
// noindex (meta robots or X-Robots-Tag), and a hello marker, on
// mobile and desktop in light and dark, after a hard refresh.
import { mkdirSync } from "node:fs";

const target = process.env.TEST2_URL || "";
const url = new URL(target);
if (url.protocol !== "https:" || url.hostname !== "test2.blackbyte.net") {
  throw new Error(`Refusing smoke target: ${url.hostname}`);
}
const views = [
  { name: "desktop-light", width: 1440, height: 900, scheme: "light" },
  { name: "desktop-dark", width: 1440, height: 900, scheme: "dark" },
  { name: "mobile-light", width: 390, height: 844, scheme: "light" },
  { name: "mobile-dark", width: 390, height: 844, scheme: "dark" },
];
const { chromium } = await import("playwright");
const browser = await chromium.launch();
mkdirSync("test-results", { recursive: true });
try {
  for (const view of views) {
    const context = await browser.newContext({
      viewport: { width: view.width, height: view.height },
      colorScheme: view.scheme,
      bypassCSP: false,
    });
    const page = await context.newPage();
    let response = await page.goto(target, {
      waitUntil: "domcontentloaded", timeout: 30000,
    });
    // Hard refresh: bypass cache so a stale page cannot pass.
    response = await page.reload({
      waitUntil: "domcontentloaded", timeout: 30000,
    });
    if (!response || response.status() >= 400) {
      throw new Error(`Smoke ${view.name}: status ${response?.status()}`);
    }
    const header = response.headers()["x-robots-tag"] || "";
    const meta = await page.evaluate(() =>
      document.querySelector('meta[name="robots"]')?.content || "");
    if (!/noindex/i.test(header) && !/noindex/i.test(meta)) {
      throw new Error(`Smoke ${view.name}: noindex missing (staging must not be indexed)`);
    }
    const text = await page.evaluate(() => document.body?.innerText || "");
    if (!/hello/i.test(text)) {
      throw new Error(`Smoke ${view.name}: hello marker missing`);
    }
    await page.screenshot({ path: `test-results/staging-${view.name}.png` });
    await context.close();
    console.log(`Staging smoke passed: ${view.name}`);
  }
} finally {
  await browser.close();
}
EOF_STAGING_SMOKE

cat <<'EOF_SCAFFOLD' > scripts/scaffold_plugin.sh
#!/usr/bin/env bash
# Scaffold a plugin contract-first: spec + failing test + secure
# WPCS boilerplate. Usage: scaffold_plugin.sh <slug> <issue-number>
# Refuses invalid slugs (path traversal) and overwriting anything.
set -euo pipefail
slug="${1:-}"; issue="${2:-}"
[[ "$slug" =~ ^[a-z][a-z0-9-]*[a-z0-9]$|^[a-z]$ ]] || {
  echo "ERROR: slug must be lowercase letters, digits, hyphens" >&2; exit 1; }
[[ "$issue" =~ ^[0-9]+$ ]] || { echo "ERROR: issue must be numeric" >&2; exit 1; }
root="$(pwd)"; tpl="$root/scripts/templates/plugin"
prefix="${slug//-/_}"
title="$(echo "$slug" | sed 's/-/ /g' | awk '{for(i=1;i<=NF;i++)$i=toupper(substr($i,1,1))substr($i,2)}1')"
plugin_dir="$root/wp-content/plugins/$slug"
spec="$root/specs/SPEC-$issue.md"; test="$root/tests/test_$prefix.py"
for p in "$plugin_dir" "$spec" "$test"; do
  [ ! -e "$p" ] || { echo "ERROR: refusing to overwrite $p" >&2; exit 1; }
done
render() { sed -e "s/__SLUG__/$slug/g" -e "s/__PREFIX__/$prefix/g" \
  -e "s/__TITLE__/$title/g" -e "s/__ISSUE__/$issue/g" "$1" > "$2"; }
mkdir -p "$plugin_dir" "$root/specs" "$root/tests"
# 1) Contract spec, 2) failing test (fails until plugin exists),
# 3) secure boilerplate that makes it pass.
render "$tpl/spec.md.tmpl" "$spec"
render "$tpl/test_plugin.py.tmpl" "$test"
render "$tpl/plugin.php.tmpl" "$plugin_dir/$slug.php"
echo "Scaffolded $slug: $spec, $test, $plugin_dir/$slug.php"
echo "Next: tighten the contract clauses, run the test, then local_ci."
EOF_SCAFFOLD

cat <<'EOF_PLUGIN_GATE' > scripts/factory/check_plugin_contract.py
#!/usr/bin/env python3
"""Gate: every plugin PHP needs a matching spec and a matching test.

A plugin is wp-content/plugins/<slug>/ with top-level PHP. Its spec is
any specs/SPEC-*.md naming the slug (or slug with spaces); its test is
any tests/test_*.py naming the slug/prefix, or a plugin tests/*.php.
Fail closed: missing spec or test is an error, never a warning.
"""
import pathlib
import sys


def _read(paths):
    return "\n".join(p.read_text(errors="ignore") for p in paths)


def check_tree(root):
    root = pathlib.Path(root)
    plugins = root / "wp-content" / "plugins"
    if not plugins.is_dir():
        return []
    specs = _read(sorted((root / "specs").glob("SPEC-*.md"))).lower() \
        if (root / "specs").is_dir() else ""
    tests = _read(sorted((root / "tests").glob("test_*.py"))) \
        if (root / "tests").is_dir() else ""
    errors = []
    for plugin in sorted(p for p in plugins.iterdir() if p.is_dir()):
        if not list(plugin.glob("*.php")):
            continue
        slug = plugin.name
        if slug not in specs and slug.replace("-", " ") not in specs:
            errors.append(f"{slug}: plugin PHP without spec "
                          f"(add specs/SPEC-<issue>.md naming {slug})")
        has_php_test = (plugin / "tests").is_dir() and \
            bool(list((plugin / "tests").glob("*.php")))
        if slug not in tests and slug.replace("-", "_") not in tests \
                and not has_php_test:
            errors.append(f"{slug}: plugin PHP without test "
                          f"(add tests/test_{slug.replace('-', '_')}.py)")
    return errors


def main():
    errors = check_tree(pathlib.Path(sys.argv[1] if len(sys.argv) > 1
                                     else "."))
    for e in errors:
        print(f"PLUGIN CONTRACT FAIL: {e}")
    print("PLUGIN CONTRACT: PASS" if not errors
          else f"PLUGIN CONTRACT: FAIL ({len(errors)})")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
EOF_PLUGIN_GATE

cat <<'EOF_TPL_PHP' > scripts/templates/plugin/plugin.php.tmpl
<?php
/**
 * Plugin Name: __TITLE__
 * Description: Scaffolded plugin (SPEC-__ISSUE__). Tighten before use.
 * Version: 0.1.0
 * Text Domain: __SLUG__
 *
 * @package __PREFIX__
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Register the settings page. Capability gates viewing and saving.
 */
function __PREFIX___add_page() {
	add_options_page(
		esc_html__( '__TITLE__', '__SLUG__' ),
		esc_html__( '__TITLE__', '__SLUG__' ),
		'manage_options',
		'__SLUG__',
		'__PREFIX___render_page'
	);
}
add_action( 'admin_menu', '__PREFIX___add_page' );

/**
 * Handle the form. Capability and nonce verified before any write.
 */
function __PREFIX___handle_save() {
	if ( ! isset( $_POST['__PREFIX___nonce'] ) ) {
		return;
	}
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'Unauthorized.', '__SLUG__' ) );
	}
	$nonce = sanitize_text_field( wp_unslash( $_POST['__PREFIX___nonce'] ) );
	if ( ! wp_verify_nonce( $nonce, '__PREFIX___save' ) ) {
		wp_die( esc_html__( 'Invalid nonce.', '__SLUG__' ) );
	}
	$label = isset( $_POST['__PREFIX___label'] )
		? sanitize_text_field( wp_unslash( $_POST['__PREFIX___label'] ) )
		: '';
	update_option( '__PREFIX___label', $label );
}
add_action( 'admin_init', '__PREFIX___handle_save' );

/**
 * Render the screen. Capability checked before any output; escaped.
 */
function __PREFIX___render_page() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'Unauthorized.', '__SLUG__' ) );
	}
	$label = (string) get_option( '__PREFIX___label', '' );
	?>
	<div class="wrap">
		<h1><?php echo esc_html__( '__TITLE__', '__SLUG__' ); ?></h1>
		<form method="post" action="">
			<?php wp_nonce_field( '__PREFIX___save', '__PREFIX___nonce' ); ?>
			<input type="text" name="__PREFIX___label"
				value="<?php echo esc_attr( $label ); ?>" />
			<p><?php echo esc_html( $label ); ?></p>
			<?php submit_button( esc_html__( 'Save', '__SLUG__' ) ); ?>
		</form>
	</div>
	<?php
}
EOF_TPL_PHP

cat <<'EOF_TPL_SPEC' > scripts/templates/plugin/spec.md.tmpl
# SPEC-__ISSUE__ __TITLE__ (__SLUG__)
Risk: high
## Contract
- requires-1: Administrator with manage_options opens the __SLUG__ settings screen
- ensures-1: Save verifies nonce and capability before writing the label option, and output is escaped
- invariants-1: No state change without wp_verify_nonce and current_user_can
- forbidden-1: No unauthenticated writes, no unescaped output, no secrets in code or logs
- failure-1: Invalid nonce or capability dies without writing; rollback: deactivate and delete the __SLUG__ plugin
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test___PREFIX__.py::test_plugin_has_security_boilerplate |
| ensures-1 | test:tests/test___PREFIX__.py::test_plugin_has_security_boilerplate |
| invariants-1 | probe:reviewer-contract-correctness |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
EOF_TPL_SPEC

cat <<'EOF_TPL_TEST' > scripts/templates/plugin/test_plugin.py.tmpl
"""Failing-first test for __SLUG__ (SPEC-__ISSUE__).

Written before the plugin: it fails while the plugin file is absent
or lacks nonce, capability, or escaping boilerplate.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "wp-content/plugins/__SLUG__/__SLUG__.php"


class TestPlugin(unittest.TestCase):
    def test_plugin_has_security_boilerplate(self):
        text = PLUGIN.read_text()
        for token in ("wp_verify_nonce", "current_user_can",
                      "esc_html", "esc_attr", "ABSPATH"):
            self.assertIn(token, text)


if __name__ == "__main__":
    unittest.main()
EOF_TPL_TEST

cat <<'EOF_SKILL_CONTRACT' > skills/contract-proof/SKILL.md
# Skill: contract-proof (load on demand)

Use for every issue/PR. Spec Kit gives constitution/spec/plan/tasks;
this factory exceeds markdown honour with CI-enforced proof.

1. Spec: specs/SPEC-<issue>.md with Risk, Contract clauses, Plan,
   Tasks, Evidence table, Metrics. Ambiguity is marked
   [NEEDS CLARIFICATION: question] and blocks merge until resolved.
2. Clauses: requires/ensures (+invariants/forbidden/failure with
   rollback when high risk). Adapted from Rattle contracts principle:
   clauses are evidence goals; PR blocks unless each is proved.
3. Evidence: test:<path>::<fn> (must exist), ci:<check>, probe:<name>.
4. Validate: python3 scripts/factory/check_contract.py specs/SPEC-n.md
   CI re-runs with --base; weakening/removal/evidence change needs the
   policy-approved label. Never weaken a clause to pass.
5. Reviewer: (a) contract correctness (right clauses, risk tier,
   forbidden/failure), then (b) exact-head proof. PASS needs both.
6. Test-first: red test before code; scripts/new_slice enforces it.
EOF_SKILL_CONTRACT

cat <<'EOF_SKILL_SECURITY' > skills/security-review/SKILL.md
# Skill: security-review (load on demand)

Use for protected paths, guardrails, workflows, auth, payments.

- Bypass classes, each with its own regression test: scan scope
  (whole tree), extensionless/odd/case-variant suffixes, NUL/binary
  prefix, symlinked files/dirs with cycle guard, secret syntax forms
  (dot/bracket/spaced, any case, allowlist must not leak lookalikes),
  naming variants (verb/noun/plural/camelCase, canonical provider
  shapes), per-pattern assertions, prose false-positive safety.
- Workflows: SHA-pin actions, persist-credentials false, minimal
  permissions, no template injection (env, not inline expressions),
  no pull_request_target with untrusted code, zizmor clean.
- Secrets by name only; values never in code, logs, argv, or chat.
- Convergence bar and documented limits: see AGENTS.md. State the
  bar applied in the verdict; never weaken a gate to force green.
EOF_SKILL_SECURITY

cat <<'EOF_INSTR_PHP' > .github/instructions/php.instructions.md
---
applyTo: "wp-content/**/*.php"
---
# PHP / WordPress path instructions
- Nonce + capability before any state change; sanitize + unslash input.
- Escape all output; $wpdb->prepare() for every query; WPCS clean.
- Plugin needs specs/SPEC-<issue>.md + test (check_plugin_contract.py).
- Start from templates/plugin + templates/domain; test-first.
EOF_INSTR_PHP

cat <<'EOF_INSTR_WF' > .github/instructions/workflows.instructions.md
---
applyTo: ".github/workflows/*.yml"
---
# Workflow path instructions
- SHA-pin actions, persist-credentials: false, minimal permissions.
- Secrets by name only; env for expressions, never inline injection.
- No pull_request_target with untrusted checkout; zizmor clean.
- Deploy only test2.blackbyte.net; named rollback: revert the PR
  (removes workflow) or redeploy previous main; smoke after deploy.
- Protected path: policy-approved label + extra security review.
EOF_INSTR_WF

cat <<'EOF_ISSUE_TPL' > .github/ISSUE_TEMPLATE/slice.yml
name: Slice (story is the contract)
description: User story as contract; builder executes, cannot reinterpret.
title: "[slice] "
labels: []
body:
  - type: dropdown
    id: risk
    attributes:
      label: Risk tier
      description: Low = short contract + one reviewer. Medium adds property tests. High adds hidden/mutation + security reviewer + policy-approved.
      options: [low, medium, high]
    validations: {required: true}
  - type: textarea
    id: contract
    attributes:
      label: Contract clauses
      description: "requires-1 / ensures-1 / forbidden-1 (high adds invariants + failure with rollback). Ambiguity: [NEEDS CLARIFICATION: question] blocks the ready label."
      placeholder: |
        - requires-1: WHEN ..., the system SHALL ...
        - ensures-1: WHEN ..., the system SHALL ...
        - forbidden-1: The system SHALL NOT ...
    validations: {required: true}
  - type: textarea
    id: acceptance
    attributes:
      label: Acceptance (EARS)
      placeholder: "WHEN <trigger>, the system SHALL <behaviour>"
    validations: {required: true}
  - type: input
    id: paths
    attributes:
      label: Paths
      description: "Declared paths for the dispatcher overlap guard."
      placeholder: "Paths: wp-content/plugins/example-x, tests/test_example_x.py"
    validations: {required: true}
  - type: textarea
    id: evidence
    attributes:
      label: Evidence plan
      description: "test:<path>, ci:<check>, or probe:<name> per clause. UNKNOWN never PASS."
    validations: {required: true}
EOF_ISSUE_TPL

cat <<'EOF_TPL2_PHP' > templates/plugin/plugin.php.tmpl
<?php
/**
 * Plugin Name: __TITLE__
 * Description: Scaffolded plugin (SPEC-__ISSUE__). Tighten before use.
 * Version: 0.1.0
 * Text Domain: __SLUG__
 *
 * @package __PREFIX__
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Register the settings page. Capability gates viewing and saving.
 */
function __PREFIX___add_page() {
	add_options_page(
		esc_html__( '__TITLE__', '__SLUG__' ),
		esc_html__( '__TITLE__', '__SLUG__' ),
		'manage_options',
		'__SLUG__',
		'__PREFIX___render_page'
	);
}
add_action( 'admin_menu', '__PREFIX___add_page' );

/**
 * Handle the form. Capability and nonce verified before any write.
 */
function __PREFIX___handle_save() {
	if ( ! isset( $_POST['__PREFIX___nonce'] ) ) {
		return;
	}
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'Unauthorized.', '__SLUG__' ) );
	}
	$nonce = sanitize_text_field( wp_unslash( $_POST['__PREFIX___nonce'] ) );
	if ( ! wp_verify_nonce( $nonce, '__PREFIX___save' ) ) {
		wp_die( esc_html__( 'Invalid nonce.', '__SLUG__' ) );
	}
	$label = isset( $_POST['__PREFIX___label'] )
		? sanitize_text_field( wp_unslash( $_POST['__PREFIX___label'] ) )
		: '';
	update_option( '__PREFIX___label', $label );
}
add_action( 'admin_init', '__PREFIX___handle_save' );

/**
 * Render the screen. Capability checked before any output; escaped.
 */
function __PREFIX___render_page() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'Unauthorized.', '__SLUG__' ) );
	}
	$label = (string) get_option( '__PREFIX___label', '' );
	?>
	<div class="wrap">
		<h1><?php echo esc_html__( '__TITLE__', '__SLUG__' ); ?></h1>
		<form method="post" action="">
			<?php wp_nonce_field( '__PREFIX___save', '__PREFIX___nonce' ); ?>
			<input type="text" name="__PREFIX___label"
				value="<?php echo esc_attr( $label ); ?>" />
			<p><?php echo esc_html( $label ); ?></p>
			<?php submit_button( esc_html__( 'Save', '__SLUG__' ) ); ?>
		</form>
	</div>
	<?php
}
EOF_TPL2_PHP

cat <<'EOF_TPL2_CONTRACT' > templates/contract/spec.md.tmpl
# SPEC-__ISSUE__ __TITLE__ (__SLUG__)
Risk: high
OWASP: ASVS L1 baseline (L2 auth/payment/wallet/supplier/reseller, selected L3 payment/provisioning); cite ASVS/Top10 ID per clause, policy/owasp.json
Traceability: issue #__ISSUE__ -> this spec -> PR -> deploy -> smoke
## Contract
- requires-1: WHEN an administrator with manage_options opens __SLUG__, the system SHALL require capability before output
- ensures-1: WHEN the form is saved with a valid nonce, the system SHALL write only the sanitized label and SHALL escape all output
- invariants-1: WHEN nonce or capability fails, the system SHALL NOT change state
- forbidden-1: No unauthenticated writes, unescaped output, or secrets; ambiguity marked [NEEDS CLARIFICATION: question] blocks merge
- failure-1: WHEN validation fails, the system SHALL die without writing; rollback: deactivate and delete the __SLUG__ plugin

## STRIDE (full high/medium; low: one STRIDE checklist line)
Boundaries: trust boundaries between browser, WordPress, supplier/
payment webhooks, staging; actors, processes, data stores, flows:
list them here. N/A needs reason (N/A: why).
| Element | Threat | OWASP/ASVS | Mitigation | Evidence | Residual |
|---|---|---|---|---|---|
| S Spoofing | spoofed webhook | ASVS V2 | signature+nonce | test: | low |
| T Tampering | tampered price/wallet | ASVS V5 | server price, prepared SQL | test: | low |
| R Repudiation | repudiated provisioning | ASVS V7 | audit+idempotency | probe: | medium |
| I Information | QR/secret disclosure | ASVS V9 | HTTPS, secrets by name | ci: | low |
| D Denial | login/provisioning DoS | ASVS V11 | rate-limit, caps | probe: | medium |
| E Elevation | reseller elevation to admin/supplier | ASVS V4 | capability, isolation | test: | low |

## Plan
- [NEEDS CLARIFICATION: smallest implementation slice?]
- Constitution check: AGENTS.md boundaries, caps, gates, CLI-first.
## Tasks
- [ ] Red test, [ ] implementation, [ ] local_ci, [ ] PR + verdict,
  [ ] deploy to test2 only, [ ] smoke, [ ] rollback path named
## Evidence
| Clause | Evidence |
|---|---|
| requires-1 | test:tests/test___PREFIX__.py::test_plugin_has_security_boilerplate |
| ensures-1 | test:tests/test___PREFIX__.py::test_plugin_has_security_boilerplate |
| invariants-1 | probe:reviewer-contract-correctness |
| forbidden-1 | ci:fast-security |
| failure-1 | probe:reviewer-exact-head |
## Metrics
rework_rounds: unknown
escaped_defects: unknown
lead_time: unknown
tokens: unknown
EOF_TPL2_CONTRACT

cat <<'EOF_TPL2_TEST' > templates/test/test_plugin.py.tmpl
"""Failing-first test for __SLUG__ (SPEC-__ISSUE__).

Written before the plugin: it fails while the plugin file is absent
or lacks nonce, capability, or escaping boilerplate.
"""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "wp-content/plugins/__SLUG__/__SLUG__.php"


class TestPlugin(unittest.TestCase):
    def test_plugin_has_security_boilerplate(self):
        text = PLUGIN.read_text()
        for token in ("wp_verify_nonce", "current_user_can",
                      "esc_html", "esc_attr", "ABSPATH"):
            self.assertIn(token, text)


if __name__ == "__main__":
    unittest.main()
EOF_TPL2_TEST

cat <<'EOF_TPL2_PROP' > templates/test/property_test.py.tmpl
"""Property-based test starter for __SLUG__ (SPEC-__ISSUE__).

Property: for any generated input, the invariant holds. Uses only the
standard library (seeded random) until Hypothesis is adopted; see the
mutation/property follow-up issue. UNKNOWN is never PASS: if this
property cannot run, the slice is not proven.
"""
import random
import string
import unittest


class TestProperty(unittest.TestCase):
    def test_property_label_roundtrip(self):
        rng = random.Random(20261220)
        for _ in range(200):
            raw = "".join(rng.choices(string.ascii_letters + " ",
                                      k=rng.randint(0, 50)))
            cleaned = raw.strip()[:200]
            # Invariant mirrored from the typed domain template.
            self.assertEqual(cleaned, cleaned.strip())
            self.assertLessEqual(len(cleaned), 200)


if __name__ == "__main__":
    unittest.main()
EOF_TPL2_PROP

cat <<'EOF_TPL2_DOMAIN' > templates/domain/typed-domain.php.tmpl
<?php
/**
 * Typed domain starter for __SLUG__ (SPEC-__ISSUE__).
 * Strict types, readonly value object, no WordPress globals here:
 * domain rules stay pure and unit-testable without a WP bootstrap.
 *
 * @package __PREFIX__
 */

declare(strict_types=1);

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Immutable label value object with a single invariant.
 */
final class __PREFIX___Label {
	/**
	 * Validated label text.
	 *
	 * @var string
	 */
	public readonly string $value;

	/**
	 * @param string $value Raw label; trimmed, length-capped.
	 * @throws InvalidArgumentException When empty after trimming.
	 */
	public function __construct( string $value ) {
		$value = trim( $value );
		if ( '' === $value ) {
			throw new InvalidArgumentException( 'Label must not be empty.' );
		}
		$this->value = substr( $value, 0, 200 );
	}
}
EOF_TPL2_DOMAIN

cat <<'EOF_NEW_SLICE' > scripts/new_slice
#!/usr/bin/env bash
# new_slice <slug> <issue>: contract + red test + scaffold, in order.
# Refuses code without contract: existing plugin/spec/test aborts.
# Proves RED (test fails before plugin exists), then GREEN.
set -euo pipefail
slug="${1:-}"; issue="${2:-}"
[[ "$slug" =~ ^[a-z][a-z0-9-]*[a-z0-9]$|^[a-z]$ ]] || {
  echo "ERROR: invalid slug" >&2; exit 1; }
[[ "$issue" =~ ^[0-9]+$ ]] || { echo "ERROR: issue numeric" >&2; exit 1; }
root="$(pwd)"; prefix="${slug//-/_}"
title="$(echo "$slug" | sed 's/-/ /g' | awk '{for(i=1;i<=NF;i++)$i=toupper(substr($i,1,1))substr($i,2)}1')"
plugin_dir="$root/wp-content/plugins/$slug"
spec="$root/specs/SPEC-$issue.md"; test="$root/tests/test_$prefix.py"
for p in "$plugin_dir" "$spec" "$test"; do
  [ ! -e "$p" ] || { echo "ERROR: refusing, exists: $p" >&2; exit 1; }
done
render() { sed -e "s/__SLUG__/$slug/g" -e "s/__PREFIX__/$prefix/g" \
  -e "s/__TITLE__/$title/g" -e "s/__ISSUE__/$issue/g" "$1" > "$2"; }
mkdir -p "$root/specs" "$root/tests"
render "$root/templates/contract/spec.md.tmpl" "$spec"
render "$root/templates/test/test_plugin.py.tmpl" "$test"
echo "Contract: $spec  Test: $test"
if python3 -m unittest "tests.test_$prefix" >/dev/null 2>&1; then
  echo "ERROR: test passed before code exists; not a red test" >&2
  exit 1
fi
echo "RED confirmed: test fails before plugin exists"
mkdir -p "$plugin_dir"
render "$root/templates/plugin/plugin.php.tmpl" "$plugin_dir/$slug.php"
python3 -m unittest "tests.test_$prefix" >/dev/null
echo "GREEN: scaffold passes its test: $plugin_dir/$slug.php"
echo "Next: resolve [NEEDS CLARIFICATION] in $spec, run local_ci."
# Traceability: issue -> spec -> PR -> deploy -> smoke.
EOF_NEW_SLICE

cat <<'EOF_PRECOMMIT' > scripts/pre_commit.sh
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
EOF_PRECOMMIT

cat <<'EOF_OWASP_POLICY' > policy/owasp.json
{
    "ci_tools": [
        {
            "name": "Semgrep",
            "status": "implemented"
        },
        {
            "name": "Gitleaks",
            "status": "implemented"
        },
        {
            "name": "Trivy",
            "status": "implemented"
        },
        {
            "name": "Zizmor",
            "status": "implemented"
        },
        {
            "name": "WPCS",
            "status": "implemented"
        },
        {
            "name": "PHPStan",
            "note": "planned; WPCS is the live PHP gate, UNKNOWN blocks claiming it",
            "status": "UNKNOWN"
        }
    ],
    "evidence": {
        "FAIL": "blocks",
        "PASS": "mergeable",
        "UNKNOWN": "blocks"
    },
    "exceptions": [],
    "levels": {
        "L1": {
            "applies_to": "all stories",
            "checks": "deterministic only: contract, scaffold defaults, CI tools, one reviewer"
        },
        "L2": {
            "applies_to": "auth payment wallet supplier reseller",
            "checks": "L1 plus behavioural tests below"
        },
        "L3": {
            "applies_to": "selected payment provisioning only",
            "checks": "L2 plus hidden/mutation where feasible, security reviewer, policy-approved"
        }
    },
    "mappings": [
        {
            "clause": "forbidden: authn/authz",
            "level": "L2",
            "owasp": "ASVS V2/V3 Top10 A07",
            "scaffold": "capability check before privileged access",
            "tests": [
                "IDOR two-user",
                "rate-limit login"
            ]
        },
        {
            "clause": "invariants: authorization",
            "level": "L2",
            "owasp": "ASVS V4 Top10 A01",
            "scaffold": "current_user_can, supplier isolation, dry-run",
            "tests": [
                "IDOR two-user"
            ]
        },
        {
            "clause": "ensures: input validation",
            "level": "L1",
            "owasp": "ASVS V5 Top10 A03",
            "scaffold": "sanitize, unslash, prepared SQL, escaping",
            "tests": [
                "injection payloads",
                "CSRF/nonce"
            ]
        },
        {
            "clause": "forbidden: error leakage",
            "level": "L1",
            "owasp": "ASVS V7 Top10 A09",
            "scaffold": "no var_dump, no WP_DEBUG, generic errors",
            "tests": [
                "error leakage"
            ]
        },
        {
            "clause": "invariants: transport/config",
            "level": "L1",
            "owasp": "ASVS V9/V14 Top10 A02/A05",
            "scaffold": "HTTPS, noindex staging, secrets by name only",
            "tests": [
                "headers/TLS smoke"
            ]
        },
        {
            "clause": "failure: idempotency/rollback",
            "level": "L3",
            "owasp": "ASVS V11 Top10 A04",
            "scaffold": "dry-run, idempotent deploy, named rollback",
            "tests": [
                "CSRF/nonce",
                "injection payloads"
            ]
        }
    ],
    "source": "OWASP ASVS + OWASP Top10, policy as code (no spreadsheet)",
    "version": 1
}
EOF_OWASP_POLICY

cat <<'EOF_OWASP_CHECK' > scripts/factory/check_owasp_policy.py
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
EOF_OWASP_CHECK

cat <<'EOF_RISK_SCORE' > scripts/factory/risk_score.py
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
    return {"green_below": num("green_below", 0.30),
            "red_at": num("red_at", 0.80),
            "sample_low_percent": num("sample_low_percent", 10),
            "weights": weights, "critical_paths": lst("critical_paths"),
            "sensitive_keywords": lst("sensitive_keywords")}


def score_diff(policy, *, files, additions=0, deletions=0,
               history_fixes=0, history_reverts=0, tests_changed=False,
               tests_deleted=False, complexity_delta=0,
               public_api=False, owasp_tier="L1",
               unknown_signals=None, sample_key=""):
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
    return {"score": score, "band": band, "hard_high": hard,
            "reasons": reasons, "unknown_signals": unknown,
            "sample_review": sample,
            "auto_approve_eligible": band == "green" and not unknown
            and not sample and policy.get("auto_approve_enabled", False),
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
    a = p.parse_args()
    result = score_diff(load_policy(a.policy),
                        files=[f for f in a.files.split(",") if f],
                        additions=a.additions, deletions=a.deletions,
                        tests_changed=a.tests_changed,
                        owasp_tier=a.owasp_tier, sample_key=a.sample_key,
                        unknown_signals=[u for u in a.unknown.split(",")
                                         if u])
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
EOF_RISK_SCORE

cat <<'EOF_STRIDE_CHECK' > scripts/factory/check_stride.py
#!/usr/bin/env python3
"""STRIDE validator: high/medium specs need full STRIDE-per-element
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
    if m.group(1) == "low":
        return [] if "STRIDE checklist" in text else \
            ["low risk needs STRIDE checklist"]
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
EOF_STRIDE_CHECK

cat <<'EOF_RISK_POLICY' > policy/risk-policy.yml
# Risk scoring policy as code. Baseline: Meta Diff Risk Score signals
# (size, spread, history, tests, complexity, critical paths) plus
# OWASP likelihood x impact / ASVS tier. Read from base branch in CI;
# a PR changing this file needs the policy-approved label.
version: 1
auto_approve_enabled: false
mode: shadow
green_below: 0.30
red_at: 0.80
sample_low_percent: 10
weights:
  size: 0.25
  spread: 0.10
  history: 0.15
  missing_tests: 0.20
  deleted_tests: 0.20
  complexity: 0.10
  public_api: 0.10
  sensitive_surface: 0.25
  owasp_l2: 0.15
  owasp_l3: 0.30
critical_paths: [.github/workflows/, AGENTS.md, scripts/factory/, policy/]
sensitive_keywords: [payment, checkout, wallet, supplier, auth, login, provisioning, reseller, pricing, secret, credential]
routes:
  green: shadow only, auto-approve OFF, reviewer still required
  yellow: medium one adversarial reviewer from pool
  red: high security reviewer plus Sohail policy approval
unknown_signal: blocks auto-approve

# Backtest 2026-12-20: 12 PRs, 8 red 1 yellow 3 green, capture 2/2 known rework.
EOF_RISK_POLICY

# Optional GitHub labels: only when explicitly requested AND gh is already
# authenticated. This script never creates a repository or pushes.
if [ "${BOOTSTRAP_CREATE_LABELS:-0}" = "1" ] \
   && command -v gh >/dev/null 2>&1 \
   && gh auth status >/dev/null 2>&1; then
  echo "==> Creating GitHub factory labels (explicit opt-in)..."
  gh label create "ready" --color "0e8a16" --force || true
  gh label create "in-progress" --color "fbca04" --force || true
  gh label create "needs-fix" --color "d93f0b" --force || true
  gh label create "needs-human" --color "b60205" --force || true
  gh label create "bug" --color "ee0701" --force || true
  gh label create "policy-approved" --color "5319e7" --force || true
fi

echo "==> Running Day-1 unit tests..."
python3 tests/run.py
echo "==> Bootstrap complete (local only)."
echo "This script created no repository, pushed nothing, changed no schedule."
