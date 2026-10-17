# Controlled density stability comparison001

Recorded 2026-10-17. **R2 recovers a converged target, while R1 and R1.5 do not converge in200 iterations. Numerical accuracy remains unresolved; training stays blocked.**

The shared PPAR density-attraction parameter R is the only command changed from the widened-window control. NACA6208/Re500000/alpha−4, N800/WN256, XT0.005–0.02/XB0.005–0.05, cold VACC0,81 geometry points/side, Mach0/Ncrit9/XTR1/1, ITER200 and1800s perALFA remain fixed. R acts on both windows and redistributes points globally; this is not an isolated change to one lower-flow spacing.

| R | Outcome | Last logged iteration | Last RMS |
|---:|---|---:|---:|
|1, reused completed widened control|Nonconverged|200|1.814|
|1.5|Nonconverged|200|0.9965|
|2|Accepted whole procedure|123|7.320973077708702e-5|

The R2 current high-precision coefficients are CL0.14429697638852296 and CD0.041515544996208506. Its lower transition is x/c0.017996981865206048. The transition-relative0.03-chord band contains80 nodes and79 original-adjacent pairs, with maximum |ΔUe/Qinf|0.01059961 and maximum Hk drop42.97235674 at original nodes429/430. The upper band contains8 nodes/7 pairs, with maximum velocity change0.00406116 and Hk drop0.10568551. These values were independently reproduced from guarded current Mach0 primitives; legacy DUMP Hk remains excluded.

The large lower Hk drop remains above the XFOIL manual's approximate1-per-point resolution guidance. That guidance is a diagnostic screen, not a coefficient-error tolerance. Recovery supplies a candidate for further investigation; it does not show that R2 is more accurate or that the sharp feature is resolved. No unavailable coefficients in the failed R1/R1.5 arms are replaced with zero. R2 versus the earlier narrow-window accepted baseline changes two parameters and cannot isolate an R effect on coefficients.

The independent standard-library audit passes **3,743 checks with0 issues**, covering exact frozen identities, command/input/source/build hashes, reused-control binding, per-call logs and diagnostics, actual labelled density/windows/physics, current coefficient/polar correspondence, complete-process acceptance and null failures. Before launch, a reviewer found missing reused-control provenance guards; those were added and checked before any new solver execution. All115 repository tests pass after the separate one-line requested-density metadata correction. No aerodynamic equation or numerical acceptance criterion changed.

The next independently reviewed matrix is in`data/raw/stable-refinement-001`: surface N400/N800/N1600 with WN256, wake WN128/256/512 at N800, and a separate Re1M difficult-case probe. It reuses the accepted N800/WN256/R2 control and changes exactly one command per new case. Actual spacing/coupling must establish whether a valid refinement family exists; counts alone do not define h. A finer independent confirmation, input/spline and iteration/conditioning assessment remain required before any conditional interval or full-scope acceptance. No Richardson/GCI estimate is inferred from the R1/1.5/2 comparison because R changes the family.

Raw sources, plans, complete failures and accepted target are preserved in`data/raw/density-stability-001`; the independent audit workspace is archived below it. Read-only reproduction can use its accuracy-goal-001/audit_density_study.py with`--source-root` pointing to the study's source_snapshot and`--output` to a fresh audit file. See[window/resource evidence](transition-coverage-001.md),[corrected16-cell comparison](stability-study-002.md) and[local equation checks](numerical-conventions-002.md). Proposed total CL0.005/CD0.00010 budgets and the original scope remain intact. Physical validation and surrogate work remain separate and incomplete.
