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
