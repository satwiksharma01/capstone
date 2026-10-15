# Capstone handoff — surface and wake sensitivity

Updated 2026-10-15. Formal title: **AI-Based Real-Time Aerodynamic Prediction and Optimization of Airfoils Using Surrogate Modeling**.

## Start here

Code `E:\my projects\capstone`; Obsidian `D:\obsidian\capstone`. Read project AGENTS.md, reports/resolution-study-001.md, reports/resolution-study-audit-001.md and Obsidian capstone status. The ChatGPT workspace sources/ mirror is read-only.

**Numerical accuracy remains unresolved. Do not train, release bulk training labels or start surrogate optimization.** The user clarified that this chat will continue until numerical accuracy is demonstrated; do not suggest changing chats at intermediate milestones.

## Verified build and implementation

The reviewed research executable remains tools/xfoil/source-builds/controlled-dp-a-003/xfoil.exe; repeat b003 is byte-identical. SHA256 `9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`. REAL64/DOUBLE PRECISION64, bounds enabled, capacity1600surface/512wake. Default production solver/API remains the official executable with its existing494-node bound. Compiler is portable and pinned; no global install. See tools/SOURCES.md and reports/solver-build-001.md.

New research modules tools/run_resolution_study.py and tools/resolution_metrics.py reuse existing saved-polar acceptance and flow helpers. Final full suite: **67 tests pass**. Implementation checkpoint `cd02cb2`; later correction/evidence checkpoint is recorded in Obsidian status. No push.

## Latest retained evidence

Fixed 36 attempts: **22 saved targets, 14 failures**; states `{'success': 22, 'timeout': 11, 'nonconverged': 3}`. All saved targets have valid export sets. Conditions0008/Re1M/alpha10,2412/Re1M/alpha4 and6208/Re0.5M/alpha−4. Surface N200/400/800/1600 at WN128and256; wake16/32/64/128/256/512 at N1600. Shared settings solved once. Geometry81points/side, Mach0,Ncrit9,XTR1/1,cold,ITER200,timeout60s, WAKLEN1 and per-condition fixed PPAR profiles.

Raw36 attempts and frozen original sources: data/raw/resolution-study-001. Additive corrected diagnostics: data/raw/resolution-analysis-002. Independent audit: data/raw/resolution-audit-001 and reports/resolution-study-audit-001.md/json. Coefficients/failures remain unchanged; no solver reruns were used to correct analysis. Report CSV/JSON and CL/CD figures are under reports/.

## Important mathematical limits

- Fixed WN keeps count fixed; first wake spacing derives from terminal surface intervals, so surface changes also alter wake spacing/trajectory. Wake-count doubling redistributes later intervals without a uniform mesh ratio. These are setting sensitivities, not isolated error components or a GCI.
- SETEXP can warn then continue with its last Newton ratio; there is no fallback or final endpoint enforcement. Actual wake span/endpoint are measured. PANGEN recomputes operative fitted CHORD/LE, which are not exported; LOAD's printed CHORDB is historical. Exact wake target/residual remains null.
- Polar Top_Xtr/Bot_Xtr are projected normalized XOCTR; DUMP x is raw. The .03 raw-x window is explicitly a proxy with unresolved transform, not an exact post-transition window. Original proxy analysis bridged disjoint selected contour nodes; two independent analytic regressions reproduced it. Corrected metrics use only original consecutive flow-node pairs. Original evidence is preserved.
- Saved rounding only: per-value CL±.00005/CD±.000005; differences CL±.0001/CD±.00001. Small or identical printed changes do not certify accuracy. Timeout60s does not imply200 iterations completed. Missing uncertainty is unknown, never zero.

## Next work

1. Obtain trustworthy operative LE/CHORD/coordinate-transform and high-precision diagnostic outputs, then measure exact wake endpoint residuals and post-transition resolution.
2. Investigate incomplete surface/wake families with preserved failures and explicitly controlled comparisons; avoid automatic retries or silent settings changes.
3. Assess coordinate/spline and iteration sensitivity separately, and revisit6208/Re1M/alpha−4/full proposed domain stability.
4. Justify per-case intervals and freeze criteria/scope before accepting reference data. Proposed total budgets CL.005/CD.00010 remain proposals, not demonstrated bounds.
5. Keep physical-model/experimental validation separate; none is completed.

Use Ponytail, Karpathy, relevant agent skills and Graphify. Read relevant code only, retain full logs but show them on failures, do not repeat unchanged checks, keep updates brief. The Graphify map remains stale and marked for refresh. No remote push/publication is authorized.
