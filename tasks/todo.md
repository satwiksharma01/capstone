# Numerical accuracy goal checklist

- [x] 1. Complete and independently check the full corrected-build stability study.
- [ ] 2. Resolve difficult-case instability/right censoring, including6208/Re1M/alpha−4.
- [ ] 3. Complete independent equation/convention/precision checks.
- [ ] 4. Establish systematic stable surface/wake and coordinate refinement families.
- [ ] 5. Justify, independently review and validate per-case numerical intervals.
- [ ] 6. Freeze and pass acceptance across the original scope and coverage requirements.
- [ ] 7. Publish locally the complete evidence demonstration and pass the requirement-by-requirement completion audit.

Training, bulk labels and surrogate optimization remain blocked. The goal stays active until numerical accuracy is demonstrated. The original scope,135-case grid plus coverage requirements, and proposed total CL0.005/CD0.00010 budgets are preserved in [plan.md](plan.md); budgets remain unfrozen proposals.

## Current checkpoint —2026-10-18

- Joint surface/wake study: all five Re500000 calibration levels converge; independent audit and archived-workspace reproduction each pass30,616 checks/0issues. All selected regional spacing statistics decrease; scalar-h suitability and numerical intervals remain unresolved. Separate Re1M/1600/512 completes200 iterations without convergence; coefficients stay null. [Evidence](../reports/joint-refinement-001.md).
- Same-angle study complete:30/30 calls accepted; audit and archived reproduction127,832/0, exact JSON. Re1M path fails at-2 after200 updates; target-4 unattempted/null; independent audit/reproduction17,057/0. [Evidence](../reports/same-angle-reentry-001.md).
- Next: execute the reviewed input161 comparison and diagnose the actual bubble mesh. Current all-five drag fit diagnostic U0.001110 does not support the proposed0.00010 total budget. Follow [recovery plan](numerical-accuracy-recovery-plan-001.md);1450/464 remains unrun pending a justified interval strategy.
- Latest complete repository suite:116 tests pass; subsequent changes affect evidence/docs and private experiments, with no further project behavior change. Input/spline, branch, iteration, conditioning/roundoff and finite-wake effects remain separate open components.

Earlier checkpoints are preserved in plan.md, the linked reports/raw studies, and Git history through5907ef8. This file intentionally contains only the current resume state.
