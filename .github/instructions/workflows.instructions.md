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
