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
- High risk: medium plus persistent invariant suite, mutation nightly
or pure financial packages only,
  security reviewer, and policy-approved label. Nothing else escalates.
- Gate budget: no gate without a measured defect it prevents; gates
  are deterministic, automatic, under about 2 minutes. Review gates
  on evidence: if a gate's queue or rework cost exceeds the defect
  cost it prevents, cut it or automate it. Governance must never slow
  fast agents more than the defects it stops.

## Risk routing
Deterministic score policy/risk-policy.yml (base-branch config):
green <0.30 shadow only (auto-approve OFF allowlist, disqualifiers),
yellow reviewer pool, red >=0.80 high security + Sohail. Unknown
blocks; 10% sampled; shadow 50-100 PRs 0 security false negatives.

STRIDE: high or new trust boundary specs carry trust boundaries + S/T/R/I/D/E
rows (threat, OWASP, mitigation, evidence, residual); validator
fails missing rows, N/A needs reason; low short checklist.

## OWASP baseline
ASVS baseline in scaffold/static (L1/L2/selected L3), not per-story
mapping; cite relevant clauses only. Policy as code:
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
Risk score routes: green low auto-approve by rule after CI+contract
(smoke eligibility post-merge), yellow one adversarial reviewer from
reviewer pool with claim lease + SLA escalate, red security + Sohail.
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
## Second-opinion cuts (#49, detail docs/second-opinion-cuts.md)
coordinator expansion frozen, low-concurrency FIFO; risk auto-approve OFF
shadow allowlist, hook surface disqualifiers; STRIDE high/new-boundary
only; ASVS baseline in scaffold/static; Playwright matrix UI-change only,
backend API smoke; mutation nightly/pure financial only; declared areas
+ hook surface, material ambiguity only; human contract sign-off
medium/high batch; invariant suite tests/test_financial_invariants.py;
metering policy/metering-schema.json; cheap catastrophic guards
unconditional, ROI only slow/noisy heuristic gates; freeze primitives
do not rip out; trap PRs <0.30 block auto-approve; stateful rollback
proof before CI auto-deploy unblock. Detail docs/second-opinion-cuts.md
