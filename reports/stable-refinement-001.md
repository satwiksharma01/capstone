# Surface, wake and difficult-condition investigation 001

Recorded 2026-10-17. **The four new numerical-mesh comparisons save accepted targets; the Re1M case completes 200 iterations without convergence. Numerical accuracy remains unresolved; training stays blocked.**

The accepted R2 N800/WN256/Re500000 control is reused with exact result/input/geometry/source/build binding. Every new arm changes exactly one command: N400, N1600, WN128, WN512 or Re1000000. NACA6208/alpha−4, R2, XT0.005–0.02/XB0.005–0.05, cold VACC0, 81 geometry points/side, Mach0/Ncrit9/XTR1/1 and ITER200 remain fixed. ALFA has a separately registered 1800-second watchdog; setup/finalization retain 120 seconds. No retry replaces an original failure.

| Arm | N | WN | Re | Whole-procedure outcome | CL | CD | Iterations | Last RMS |
|---|---:|---:|---:|---|---:|---:|---:|---:|
|control_N800_WN256|800|256|500000|saved_target|0.1442969764|0.0415155450|123|7.321e-05|
|surface_N400|400|256|500000|saved_target|0.1437553371|0.0416199683|37|7.173e-06|
|surface_N1600|1600|256|500000|saved_target|0.1442806754|0.0408835512|99|1.822e-05|
|wake_128|800|128|500000|saved_target|0.1442880387|0.0414799701|96|2.992e-06|
|wake_512|800|512|500000|saved_target|0.1442977267|0.0415144125|150|1.407e-06|
|scope_Re1M|800|256|1000000|nonconverged|unknown|unknown|200|1.912|

Successive surface CD changes are -0.000104423264722028 and -0.000631993763918136; the fine change is about 6.05 times larger. The N800→1600 magnitude is about 6.32 times the proposed total CD0.00010 budget. CL changes are 0.00054163924968323 and -0.00001630098837986, reversing direction. These are measured differences, not error bounds. The current family does not demonstrate the asymptotic behavior needed for a justified extrapolation or GCI estimate. Counts are controls, not an assigned mesh spacing h.

Actual lower fixed-control transition-band maximum adjacent ds/c decreases from 0.00078364 to 0.00039099 to 0.00019529. The band contains 40/80/159 nodes. Local transition-relative maximum Hk drops are 13.27/42.97/25.40 for N400/800/1600. At N1600 the sharp post-transition pair is near x/c0.0181–0.0183, and remains poorly resolved by the manual's approximate Hk-drop screen. Grid phase and the transition-relative band differ between cases; smaller spacing alone has not produced orderly coefficient convergence. Surface refinement also changes first wake spacing from about0.0034203 to0.0016681 to0.00082326, so its induced wake change remains part of the interpretation.

At fixed N800, WN256→512 changes CD by about−1.13e-6; WN128→256 changes it by about+3.56e-5. Wake count alone is not a uniform refinement ratio: surface-coupled first spacing stays fixed in that comparison. Small wake differences do not bound the remaining wake error. Re1M is a separate physical-condition probe, not a member of either numerical refinement family; its unavailable coefficients remain null.

An independent standard-library audit passes **19,737 checks with zero issues**, including the accepted control, all five frozen one-factor arms, executable/manifest/125 patched source hashes, Python snapshots, actual labelled WDEF N/R/Re/windows/physics, every DXPR wake count, current-call provenance, coefficient/polar correspondence, complete outcomes and measured geometry/flow. Its workspace and complete results are retained under data/raw/stable-refinement-001/independent-audit. For reproduction without changing raw evidence, copy the complete archived audit-workspace to a fresh working directory, run its accuracy-goal-001 auditor, select the study's source_snapshot with --source-root, and use a fresh --output inside that working copy.

Next investigate concentrated resolution around the sharp lower bubble, retain global/surface/wake coupling checks and revisit Re1M. Stable systematic refinement plus a withheld finer confirmation, input/spline, iteration/branch and conditioning evidence are still required. Original scope,135-point grid plus coverage and proposed total CL0.005/CD0.00010 budgets remain unchanged and unfrozen. Physical validation remains separate. Guidance: [XFOIL numerical accuracy](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt) and [NASA grid convergence](https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html).

![Measured surface-family comparison](stable-refinement-001.png)
