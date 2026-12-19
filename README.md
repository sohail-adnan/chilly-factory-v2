# Lean Factory v2 — Isolated Pilot

A clean-slate, lean software-factory pilot: one builder role, one
reviewer role, deterministic CI/security gates, and a polling
dispatcher. It exists to test one hypothesis with measurements, not
assertions: that removing multi-agent coordination ceremony makes
delivery faster without losing quality or security.

## What this is

- A **completely isolated pilot** in a public repository, chosen for
  public-repo GitHub features (standard Actions minutes, Pages,
  branch protection, environments).
- Generic WordPress/WooCommerce security rules, Day-1 TDD, small
  atomic pull requests, a fail-closed reviewer verdict bound to the
  exact head commit, and risk-based escalation for protected and
  high-risk paths.
- Capacity caps: active 9, build 3, validation 3, ready queue 6,
  design 2, staging 2, with a file-path-overlap guard for concurrent
  builders.
- Polling, honestly labelled: a 5-minute dispatcher writing
  `runtime/next_spawn.json` for a coordinator to act on, and a
  60-second watchdog reclaiming expired leases. There is no webhook
  bridge and spawning is not event-driven.

## What this is not

- Not connected to any production or staging system. It does not
  deploy anywhere, sync with any other repository, or change any
  existing factory, schedule, or site.
- Provisioning and payments are **DRY_RUN only**. No real orders, no
  real charges.
- No secrets, credentials, personal data, internal hostnames or URLs,
  or provider details belong in this repository. It is public.
- Security findings are never filed as public issues. See
  [SECURITY.md](SECURITY.md).

## Layout

- `AGENTS.md` — the single rulebook every agent reads.
- `docs/PILOT-CHARTER.md` — harsh-critic review, benchmark, metrics,
  and kill criteria. Read this before believing any speed claim.
- `.github/workflows/` — dev CI/security gate, auto-merge gate,
  production deep-security gate (placeholder deploy), generic quality
  sweep.
- `scripts/factory/` — dispatcher, watchdog, verdict parser,
  auto-merge gate, generic bug filer, public-safe dashboard builder.
- `tests/` — Day-1 unit tests. Run `python3 tests/run.py`.
- `bootstrap_factory.sh` — regenerates this tree in an empty
  directory and runs the unit tests. It creates no repository, pushes
  nothing, and changes no schedule.

## Status

Pilot. Success means migrating the lean rules into the existing
production codebase and retiring the old ceremony there — not running
two factories permanently. See the charter for the decision date and
kill criteria.
