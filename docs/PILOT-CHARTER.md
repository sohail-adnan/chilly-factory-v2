# Pilot Charter — Harsh-Critic Review, Benchmark, Kill Criteria

Started 2026-12-19. Decision date: **2026-12-26**, or after five
benchmark issues complete, whichever comes first.

## Why this pilot exists

An external review (Gemini) diagnosed the existing factory as
enterprise-grade governance around a one-person codebase: dozens of
agent roles, three validator agents per pull request behind a
validation cap of three (so effectively one pull request validating
at a time), handover/acknowledgement comment ceremony, expiring
leases, and roughly ten schedules plus ten workflows polling the same
repository. Its prescription: keep the deterministic CI/security
gates, collapse to builder + one reviewer + a quiet-queue bug hunter,
one rulebook, small pull requests, few schedules and workflows, and
human approval only for production, secrets, pricing, and policy.

## Harsh-critic review of that advice

1. **Direction right, numbers invented.** Claims such as "80% of
   delays are coordination", "75% overhead cut", and "5x faster" are
   unmeasured estimates from a snapshot, not evidence. This pilot
   must measure lead time, CI duration, quota/token use, and escaped
   defects. No speed claim is accepted without those numbers.
2. **One reviewer is a single point of failure.** Worse, agents act
   through the repository owner's account, so reviewer independence
   is procedural, not structural. Mitigation is mandatory risk-based
   escalation: one reviewer for low-risk changes; protected paths
   (workflows, rulebook, factory scripts) and high-risk paths
   (payment, checkout, provisioning, provider, supplier, pricing)
   additionally need the `policy-approved` label from the owner and
   an extra security review. The auto-merge gate enforces the label.
3. **Public-repository risks the review ignored.**
   - Factory logic, backlog, and security rules are public here.
     Nothing internal, personal, or credential-shaped may be added.
   - A bug hunter filing security findings as public issues would
     disclose vulnerabilities before a fix exists. The sweep here
     files only generic quality findings, capped at 2 per UTC day;
     security findings are suppressed and must be reported privately
     per SECURITY.md.
   - Dashboard telemetry publishes counts and gate names only — no
     endpoints, URLs, quota, or internal state.
   - Fork pull requests never auto-merge and never run privileged
     workflows. No `pull_request_target` with checkout of untrusted
     code, anywhere, ever.
4. **An empty greenfield proves bootstrap, not delivery.** Passing
   unit tests in an empty tree says nothing about shipping real
   WordPress/WooCommerce changes. Only the benchmark below counts.
5. **Polling is not event-driven.** The dispatcher checks every five
   minutes; a ready issue can wait that long. A possible future
   improvement is using the owner's GitHub notification mailbox as a
   wake-up hint, always verified against the GitHub API, which stays
   the source of truth. That is still polling, and will be labelled
   as such.

## Isolation rules

- No connection to any production or staging system, other
  repository, or existing schedule. No automatic sync in either
  direction.
- Provisioning and payments: DRY_RUN only. No secrets in this repo.
- No deployment job performs a real deployment; the production job
  is an explicit placeholder behind a protected environment.

## Benchmark

Three to five small, real, comparable issues, each with declared
`Paths:`, a failing test first, and a pull request of at most 300
changed lines:

1. Example plugin settings screen: nonce, capability check, escaping,
   failing-first test.
2. Instant search/filter with Playwright coverage on a local fixture.
3. Checkout dry-run guardrail test proving no live provisioning or
   payment call happens in dry-run mode.
4. (Optional) A quarantined-test-style defect fix with regression test.
5. (Optional) A generic quality-sweep finding fixed end to end.

## Metrics (record per issue, compare against the existing factory)

- Ready-to-merge lead time (issue labelled ready → pull request merged).
- CI duration per pull request and number of CI runs per merge.
- GitHub API quota and model tokens consumed per merged issue.
- Reviewer wait time and number of verdict rounds.
- Escaped defects found after merge, and rework pull requests.

## Decision and kill criteria

- **Adopt** if median ready-to-merge lead time is at least 50% lower
  than the existing factory on comparable issues, with zero escaped
  security defects and no increase in rework. Adoption means
  migrating these lean rules into the existing codebase and retiring
  the old ceremony there.
- **Kill** if lead time is not clearly better, if any security defect
  escapes through the single-reviewer gate, if public-repo exposure
  causes a real incident, or if the benchmark is not complete by the
  decision date. Killing means archiving this repository and keeping
  the existing factory, improved incrementally.
- Running two factories permanently is failure by definition: it
  doubles schedules, quota, and confusion about the source of truth.
