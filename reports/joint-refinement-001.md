# Joint surface and wake refinement 001

Audited 2026-10-18 IST; solver procedures ran 2026-10-17. **All five calibration levels converge. The independent audit passes 30,616 checks with 0 issues. Re1M still fails after its full 200 iterations. Numerical accuracy remains unresolved; training stays blocked.**

The four new calibration procedures retain NACA6208/Re500000/alpha−4, frozen 81-points-per-side decimal geometry, shared density R2, upper window 0.005–0.02, lower window 0.005–0.05, cold VACC0, Mach0, Ncrit9 and XTR1/1. They jointly change surface and wake counts; they are not one-factor comparisons. The accepted 800/256 control is reused unchanged. New ALFA allowances are 3600 seconds with ITER200; the reused control completed under 1800 seconds. No timing comparison or failure replacement is made.

| Surface nodes | Wake nodes | CL | CD |
|---:|---:|---:|---:|
| 400 | 128 | 0.1438625529 | 0.0412790174 |
| 600 | 192 | 0.1437297303 | 0.0416020789 |
| 800 | 256 | 0.1442969764 | 0.0415155450 |
| 1000 | 320 | 0.1443257815 | 0.0415004576 |
| 1200 | 384 | 0.1441481866 | 0.0415238344 |

Both coefficients are nonmonotonic. For the three finest calibration levels, CD spans about 0.00002338. This is observed variation, not a numerical-error interval or a pass against the proposed total CD budget 0.00010. The already observed 1600/512 procedure is a separate seen pilot. The reserved 1450/464 confirmation remains unrun.

Actual normalized spacing is measured on original adjacent pairs in fixed leading-edge, inner/outer refinement, body, trailing-edge and wake bands. Every available regional min/max/mean/median statistic decreases. The range of coarse/fine ratios across those statistics is:

| Adjacent levels | Minimum spacing ratio | Maximum spacing ratio | Coarsening metrics |
|---|---:|---:|---:|
| N400_WN128 → N600_WN192 | 1.433357 | 1.574854 | 0 |
| N600_WN192 → N800_WN256 | 1.280104 | 1.378794 | 0 |
| N800_WN256 → N1000_WN320 | 1.221424 | 1.273894 | 0 |
| N1000_WN320 → N1200_WN384 | 1.179689 | 1.224747 | 0 |

These measurements support a systematic-grid candidate, but do not establish one scalar h or pointwise proportional grids. The analysis definitions were frozen while the study was active; the run plan named regions but did not preregister their exact boundaries. Limited coarse bubble pairs and the unchanged absolute first-wake-point offset 0.0001 remain limitations. No h definition, GCI, observed order or fitted interval is assigned.

The separate Re1M/1600/512 arm changes the Reynolds input relative to the accepted fine pilot, with the declared larger resource allowance. It completes all 200 iterations without convergence (last logged RMS 6.634), rather than timing out. Whole-procedure CL/CD remain null. It is outside the Re500000 calibration family and remains a required unresolved condition in the original scope.

The audit checks every original outcome, exact launch plan/manifest/build/source/input identities, all actual commands and current fields, effective N/R/Re/physics, pressure forces and moments, wall shear and terminal drag. Common wake stations retain original brackets and interpolate primitives without extrapolation. Arithmetic correspondence and successful integrity checks do not bound flow-solution error. Full raw outputs, failures and the independent workspace are retained in data/raw/joint-refinement-001; the tracked JSON is a compact ledger pointing to the complete audit by hash. A fresh copy of the archived audit workspace reproduces all 30,616 checks with 0 issues; its result and log are retained separately. To reproduce, copy the workspace to a new directory, remove only its copied joint-independent-audit.json result, and run the adjacent audit_joint_refinement_study.py with the documented E: study/build dependencies present.

The reviewed [Eça–Hoekstra procedure](https://doi.org/10.1016/j.jcp.2014.01.006) can treat some noisy/nonmonotonic refinement data, but requires a defensible spatial scale and sufficiently small iteration/roundoff contamination. It supplies an empirical uncertainty estimate, not a rigorous error bound. Its selection and weight-normalization ambiguities are recorded in the retained source review. No fit is applied here. Input/spline representation, iteration, branch/history, conditioning/roundoff, finite-wake/domain truncation and drag-extrapolation effects remain separate requirements.

The next frozen experiment uses exactly six same-angle calls per calibration level and checks the first field exactly against the accepted cold control. Its private occurrence-aware validator has 16 independently rerun tests, including failed-current-state and sticky-convergence rejection. It measures re-entry sensitivity under unchanged EPS1=1e-4 and ITER200; it does not claim tighter convergence or a coefficient-error bound. A separate five-angle initialization comparison for Re1M is prepared for review. Full original scope and proposed total CL0.005/CD0.00010 budgets remain unchanged.

![Converged calibration outputs](joint-refinement-001.png)
