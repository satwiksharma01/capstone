# Independent stability audit 001

Read-only audit: **208928 checks, 0 issues**. No project imports, solves, compiler runs, tests, or prior full-audit reruns.

Retained 16 planned cells, 0 accepted targets; 11 targets attempted and 5 not attempted. Target states: {'nonconverged': 3, 'invalid': 6, 'not_attempted': 5, 'timeout': 2}. Step states: {'nonconverged': 5, 'saved': 35, 'timeout': 5}.

Executed 45 ALFA calls including 34 seeds, from the frozen maximum of 60 calls including 44 seeds.

6 target steps were individually saved; 6 of these were subsequently rejected as whole procedures. Their step evidence is retained and their final target labels stay null.

| Airfoil | N/WN | Initialization | VACC | Target state | Target iterations | Last target RMS | Total logged iterations |
|---|---|---|---:|---|---:|---|---:|
| 0008 | 1600/256 | cold | 0.01 | nonconverged | 200 | 0.3740E+02 | 200 |
| 0008 | 1600/256 | cold | 0 | invalid | 11 | 0.2925E-04 | 11 |
| 0008 | 1600/256 | angle_continuation | 0.01 | not_attempted | unattempted | unavailable | 271 |
| 0008 | 1600/256 | angle_continuation | 0 | invalid | 6 | 0.7428E-05 | 113 |
| 6208 | 800/256 | cold | 0.01 | nonconverged | 200 | 0.3600E+04 | 200 |
| 6208 | 800/256 | cold | 0 | invalid | 86 | 0.1373E-05 | 86 |
| 6208 | 800/256 | angle_continuation | 0.01 | invalid | 44 | 0.9497E-04 | 119 |
| 6208 | 800/256 | angle_continuation | 0 | not_attempted | unattempted | unavailable | 156 |
| 6208 | 1600/128 | cold | 0.01 | nonconverged | 200 | 0.8715E+01 | 200 |
| 6208 | 1600/128 | cold | 0 | timeout | 26 | 0.4369E+00 | 26 |
| 6208 | 1600/128 | angle_continuation | 0.01 | not_attempted | unattempted | unavailable | 219 |
| 6208 | 1600/128 | angle_continuation | 0 | not_attempted | unattempted | unavailable | 27 |
| 2412 | 1600/512 | cold | 0.01 | invalid | 9 | 0.3613E-04 | 9 |
| 2412 | 1600/512 | cold | 0 | timeout | 9 | 0.1065E-03 | 9 |
| 2412 | 1600/512 | angle_continuation | 0.01 | invalid | 7 | 0.2952E-04 | 49 |
| 2412 | 1600/512 | angle_continuation | 0 | not_attempted | unattempted | unavailable | 21 |

VACC is fixed throughout each trajectory. Continuation VACC contrasts include treatment-dependent seed states and compare complete numerical procedures. Per-call ITER200/120 s limits do not equalize total procedure cost. A timeout is right censored; a queued DXPR is not proof that the export completed. Failed seeds stop the path, and unattempted targets remain explicit.

Independent checks cover frozen plans, all scripts and hashes, source/build provenance, actual WDEF VACC, planned-prefix command journals, current per-call log-byte slices, seed gating, current DXPR flags and data, operative projection, Mach0 flow identities, wake span residuals, and adjacent post-transition windows. All coefficient contrasts require two accepted final targets. Null failed/unattempted labels remain null.

Wake span residuals, Cp consistency and decimal-format radii describe exported arithmetic and output correspondence; they are not certified solver-error bounds. Legacy BLDUMP Hk remains uncertified. Numerical accuracy, branch uniqueness, physical validation and surrogate accuracy remain unresolved. **Training remains blocked.**

Exit IEEE notes occur in: case_0001 (IEEE_DIVIDE_BY_ZERO), case_0002 (IEEE_DIVIDE_BY_ZERO), case_0003 (IEEE_DENORMAL, IEEE_DIVIDE_BY_ZERO, IEEE_UNDERFLOW_FLAG), case_0004 (IEEE_DIVIDE_BY_ZERO), case_0005 (IEEE_DIVIDE_BY_ZERO), case_0006 (IEEE_DIVIDE_BY_ZERO), case_0007 (IEEE_DIVIDE_BY_ZERO), case_0009 (IEEE_DIVIDE_BY_ZERO), case_0011 (IEEE_DIVIDE_BY_ZERO), case_0013 (IEEE_DIVIDE_BY_ZERO), case_0015 (IEEE_DIVIDE_BY_ZERO). Their arithmetic origin is unresolved; the note appearing during finalization does not establish that finalization raised it. Saved-step evidence is not upgraded to accepted-procedure evidence.

## Issues

None found in the audited contract.
