# Lean Factory v2 Knowledge Base (isolated pilot)

## Binding rules
- This is an isolated pilot. It must not deploy to, sync with, or change
  any production or staging system. Production is out of scope.
- Provisioning and payments stay in DRY_RUN mode. No real orders, no
  real charges, and no production credentials anywhere in this repo.
- This repository is public. Never commit secrets, personal data,
  internal hostnames or URLs, provider credentials, or security
  findings. Report security issues privately (see SECURITY.md).
- Tool priority: CLI first, MCP second, browser last (login, visual, human).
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
4. Verify: run python3 tests/run.py and the secret scan.
5. PR: include "Closes #<issue>".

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
  and stale heartbeats.
