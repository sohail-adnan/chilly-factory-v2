# Security Policy

This is a public pilot repository. Treat everything in it as public.

## Reporting a vulnerability

Do **not** open a public issue, pull request, or discussion for a
security vulnerability. Public disclosure before a fix exists puts
users at risk.

Report privately to the repository owner through GitHub's private
vulnerability reporting for this repository (Security tab → Report a
vulnerability), if enabled, or by contacting the owner through a
private channel. Include reproduction steps, affected files, and the
commit SHA you tested.

## Rules for contributors and agents

- Never commit secrets, tokens, passwords, personal data, internal
  hostnames or URLs, or provider credentials.
- Automated sweeps in this repository file only generic quality
  findings as public issues. Security findings are suppressed by
  design and must be reported privately as above.
- Fork pull requests never auto-merge and never run privileged
  workflows. Do not add `pull_request_target` workflows that check
  out untrusted code.
- Provisioning and payments stay in DRY_RUN mode. No real orders, no
  real charges, no production credentials.
