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
