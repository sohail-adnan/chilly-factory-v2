# Lean Factory v2 Knowledge Base (isolated pilot)

## Binding rules
- This is an isolated pilot. Staging allowed ONLY test2.blackbyte.net
  (Sohail, 2026-12-20). Never deploy to, sync with,
  or change live, chilly.red, test.blackbyte.net, or tandav systems.
  Production is out of scope. Done for staging-affecting work means
  merged plus deployed plus smoke passed on test2; a skipped deploy is not Done
  (secrets absent) and stays documented as unproven.
- Provisioning and payments stay in DRY_RUN mode. No real orders, no
  real charges, and no production credentials anywhere in this repo.
- This repository is public. Never commit secrets, personal data,
  internal hostnames or URLs, provider credentials, or security
  findings. Report security issues privately (see SECURITY.md).
- Tool discipline (Sohail, 2026-12-20): ALL tool calls CLI first.
  MCP requires Sohail or coordinator recorded approval before use.
  If no CLI exists, build a CLI wrapper for the API (commit it under
  scripts/cli/, no secrets) rather than falling back to MCP or browser.
  Browser is last, for login, visual, or human steps only. This applies
  to DirectAdmin, Cloudflare, GitHub, and WordPress. Existing CLIs:
  custom GitHub CLI (github_actions.py / gh2.py), /opt/hatch/bin/cloudflare,
  /opt/hatch/bin/github, Playwright CLI for QA.
- Playwright CLI is the default QA tool. No Done claim without mobile and
  desktop, light and dark, hard-refreshed Playwright evidence.
- No secrets or customer PII in code, issues, logs, or workflow files.
  Run a secret scan before every push.
- Third-party provider access is for the repository owner and the
  coordinator only. End users never get wp-admin and never get direct
  provider access.
- Atomic scope: one issue per PR, at most 300 lines changed per PR.

## Capacity caps
- Active packages: 9. Build: 3. Validation: 3. Ready queue: 6.
- Design: 2. Staging: 2.
- Concurrent builders must not claim overlapping file paths. The
  dispatcher enforces a file-path-overlap guard using each issue's
  declared `Paths:` line.

## WordPress and WooCommerce security policy
Every PHP change must enforce:
1. Nonces: wp_verify_nonce() or check_ajax_referer() on state-changing
   POST, AJAX, and REST requests.
2. Authorization: current_user_can() before privileged reads or writes.
3. Prepared SQL: $wpdb->prepare() on every database query.
4. Escaping: esc_html(), esc_attr(), esc_url(), or wp_kses_post() on output.
5. Clean code: pass WPCS lint, no var_dump(), no WP_DEBUG overrides.

## Day-1 TDD definition of done (builder)
1. Red: write a failing test in tests/ and/or scripts/qa_gate.mjs first.
2. Green: write the minimal secure implementation.
3. Spec: add or update specs/SPEC-<issue>.md for new contracts.
4. Verify: run bash scripts/local_ci.sh (full CI locally) and secret scan.
5. PR: include "Closes #<issue>".

## First-build quality (builder, before PR)
- Before opening a pull request, reproduce FULL CI locally by running
  `bash scripts/local_ci.sh` and paste its result in the PR body. It runs
  php -l, composer install, composer run lint (WPCS), tests/run.py
  (Python tests plus PHPUnit when vendor exists), node --check,
  gitleaks/semgrep/trivy/zizmor, the TDD changed-files check, and the
  Playwright qa_gate (installs playwright@1.49.0 like CI). Local green on a subset is not evidence; CI must
  not be the first place a failure is seen. If any required tool is
  missing locally, say so in the PR instead of claiming verification.
- PHPUnit needs phpunit.xml.dist (shipped by bootstrap) and test files
  named <ClassName>Test.php; a WordPress-style class-*.php name is not
  discovered and fails CI with "No tests executed".

## Bypass-class checklist (security / guardrail work)
Before opening a PR, probe and add a regression test for each class:
- Scan scope: whole tree, not selected dirs; excluded dirs justified.
- Extensionless files and odd suffixes (.inc/.phtml/.php5/.ts/.txt),
  case-insensitive suffixes; no extension whitelist.
- NUL/binary prefix must not skip a file; strip NULs and scan payload.
- Symlinked files and directories followed, with a cycle guard.
- Secret syntax forms: dot, bracket, and spaced-dot secret references,
  lowercase/mixed case; allowlist must not leak (NAME_EVIL flagged).
- Naming variants: verb-first, noun-first, plurals, camelCase, and
  canonical provider shapes (provider noun create calls,
  e.g. charges / paymentIntents / orders create).
- Per-pattern assertions: each pattern individually proven, never
  "at least N of M patterns fire".
- Prose false positives: documentation sentences about checkout,
  provisioning, or payments stay clean; scope patterns to call forms.

## Reviewer convergence bar
- Rounds 1-3: reviewer may block on any genuine bypass or defect.
- After round 3, the bar is canonical provider shapes plus the listed
  verb/noun forms in the checklist above, with no regressions, no
  secrets/PII, and no false-positive breakage. Exotic naming variants
  and obfuscated/dynamic/encoded calls beyond that bar are documented limits (tripwire, not proof), recorded in the verdict, not blocking.
- Reviewer must state the bar applied; builder must not weaken a gate
  to force green.

## Contract-proof (every issue and PR)
Lean contract, adapted from the Rattle Handbook contracts guide
(https://rattlehandbook.com/guides/contracts) - principle only, not
Rattle itself and not formal proof. In Rattle, requires is what every
verified caller must prove (nothing checks it at run time), ensures
holds if the function returns, invariants are ghost/model facts kept
true, and contracts become proof goals: the build fails unless every
goal is proved. Our adaptation: clauses become evidence goals and the
PR blocks unless each is proved by its mapped evidence. Forbidden and
failure/rollback are factory additions, analogous to Rattle's
never_panics/total attributes, not Rattle syntax. The issue declares
risk and paths; specs/SPEC-<issue>.md carries the contract:
- High risk (payment, login, supplier, security, auth, secrets,
  checkout, protected paths): full contract - requires, ensures,
  invariants, forbidden, failure with rollback.
- Low risk: short contract - requires, ensures, forbidden.
- Every clause (requires-1, ensures-1, ...) maps clause-by-clause in
  the Evidence table to machine-checkable evidence: test:<path>,
  ci:<check>, or probe:<name>. Unmapped clause = not done.
- Validate before PR: python3 scripts/factory/check_contract.py
  specs/SPEC-<issue>.md (also run by scripts/local_ci.sh and by GitHub
  CI on changed specs, with --base against the PR base and the
  policy-approved label passed from PR labels).
- Builder must not weaken or remove a clause to pass. Contract change
  vs base needs policy-approved label; validator enforces with --base.
- Reviewer checks separately: (a) contract correctness - right
  clauses, right risk tier, no missing forbidden/failure; then
  (b) exact-head proof - evidence actually passes on this head.
  PASS needs both; state both in the verdict comment.
- Metrics in the spec, updated at merge: rework_rounds,
  escaped_defects, lead_time, tokens. Unknown stays unknown;
  never invent a number to fill the table.

## Reviewer contract (fail-closed)
Audit the diff only after CI is green. Line 1 of the PR comment must be
exactly one of:
- VERDICT PASS reviewer head=<40-char-lowercase-sha>
- VERDICT FAIL reviewer head=<40-char-lowercase-sha>
The verdict is bound to the exact current head SHA. A stale, malformed,
untrusted, or issue (non-PR) verdict never counts.

## Protected paths, risk escalation, and auto-merge
- Protected paths: .github/workflows/, AGENTS.md, scripts/factory/.
  High-risk paths: anything matching payment, checkout, provisioning,
  provider, supplier, or pricing. Changes in either set need the
  policy-approved label from the repository owner plus an extra
  security review; one reviewer alone is not enough there.
- One reviewer is a single point of failure, and reviewer independence
  is procedural because agents act through the owner account. The
  risk-based escalation above is mandatory, not optional.
- Auto-merge only for same-repository agent/* branches (never fork
  pull requests), only when every check is SUCCESS, the latest
  countable verdict is PASS for the current head, and there is no
  needs-human label.
- Never use pull_request_target with checkout of untrusted code.

## Dispatcher and watchdog
- Dispatcher cadence: every 5 minutes, hard finish box, quota guard
  halts spawning below 500 GitHub API requests remaining.
- The dispatcher writes runtime/next_spawn.json atomically and prints it.
  The coordinator reads that plan and spawns subagents natively.
  There is no spawn-hook environment variable and no webhook bridge;
  spawning is polling, not event-driven. A future option is using the
  owner's GitHub notification mailbox as a wake-up hint only, always
  verified against the GitHub API, which remains the source of truth.
- Watchdog cadence: every 60 seconds; it reclaims expired agent leases
  and stale heartbeats. Every spawn requires ack within 60 seconds and
  heartbeat within 180 seconds; missing ack or stale heartbeat is
  reclaimed and respawned. Caps include design and staging; the
  dispatcher lists ready refill beyond spawned builders. Latest
  exact-head verdict drives action (PASS none, FAIL builder fix).
  Dispatcher and watchdog reporting is exception-only: silent when
  unchanged, halts and reclaims always report.
