# Corrected-build controlled solver stability study002

Recorded2026-10-17. **3/16 targets accepted; numerical accuracy remains unresolved and training stays blocked.**

The complete original16-cell protocol was repeated unchanged with the corrected headless build. Each ALFA retains ITER200 and its own120s watchdog. No retry replaces a failed procedure. Original study001 and separate setup checks remain unchanged.

Target states: `{'timeout': 5, 'not_attempted': 6, 'saved_target': 3, 'nonconverged': 2}`. Actual ALFA states: `{'timeout': 11, 'saved': 28, 'nonconverged': 2}`. Ten targets were attempted; six were not attempted after stopped seed paths. There were41 actual ALFA calls including31 seeds. Two targets completed200 iterations without convergence. Eleven calls timed out; a timeout is right-censored rather than proof of a completed iteration failure.

The independent standard-library audit passed **182,282 checks with0 issues**, including exact plans/scripts, all125 patched source hashes, build identity, command journals, per-call diagnostic and log provenance, null failures, operative geometry/flow measurements and reconstructed classifications. The complete audit is retained in `data/raw/stability-study-002/independent-audit`. No IEEE exit warning occurred in these16 procedures; this does not bound other numerical errors.

| Case | Airfoil | N/WN | Initialization | VACC | Target state | Last actual ALFA | Last iteration |
|---:|---|---|---|---:|---|---:|---:|
| 1 | 0008 | 1600/256 | cold | 0.01 | timeout | 10 | 176 |
| 2 | 0008 | 1600/256 | cold | 0 | timeout | 10 | 5 |
| 3 | 0008 | 1600/256 | angle_continuation | 0.01 | not_attempted | 7 | 190 |
| 4 | 0008 | 1600/256 | angle_continuation | 0 | saved_target | 10 | 6 |
| 5 | 6208 | 800/256 | cold | 0.01 | nonconverged | -4 | 200 |
| 6 | 6208 | 800/256 | cold | 0 | timeout | -4 | 15 |
| 7 | 6208 | 800/256 | angle_continuation | 0.01 | not_attempted | 0 | 4 |
| 8 | 6208 | 800/256 | angle_continuation | 0 | not_attempted | -1 | 115 |
| 9 | 6208 | 1600/128 | cold | 0.01 | nonconverged | -4 | 200 |
| 10 | 6208 | 1600/128 | cold | 0 | timeout | -4 | 16 |
| 11 | 6208 | 1600/128 | angle_continuation | 0.01 | not_attempted | -1 | 197 |
| 12 | 6208 | 1600/128 | angle_continuation | 0 | not_attempted | -1 | 21 |
| 13 | 2412 | 1600/512 | cold | 0.01 | saved_target | 4 | 9 |
| 14 | 2412 | 1600/512 | cold | 0 | timeout | 4 | 9 |
| 15 | 2412 | 1600/512 | angle_continuation | 0.01 | saved_target | 4 | 7 |
| 16 | 2412 | 1600/512 | angle_continuation | 0 | not_attempted | 1 | 9 |

The accepted procedures are0008/N1600/WN256/continuation/VACC0 and2412/N1600/WN512/cold and continuation/VACC.01. The matched2412 initialization contrast gives precise deltaCL=1.5645525428542584e-06 and deltaCD=2.133283197886665e-07. This is a procedure sensitivity, not an iteration/mesh bound or evidence of a unique branch. Other factorial contrasts lack two accepted targets and remain unresolved.

![Target residual histories](stability-study-002-target-residuals.png)

![Separate continuation seed histories](stability-study-002-seed-residuals.png)

Small RMS, accepted saved rows and absence of exception notes do not establish aerodynamic accuracy. The0008 and6208 cases still need stable measured surface/wake refinement; coordinate/spline, iteration, branch and conditioning effects remain. NACA6208/Re1M/alpha−4 and original full-domain coverage remain required. Proposed total CL0.005/CD0.00010 budgets stay unchanged and unfrozen.

The next separately frozen experiment changes only lower PPAR XB.005–.02 to.005–.05 for6208/Re500000/alpha−4/N800/WN256/cold/VACC0. It measures actual both-side/global redistribution, transition-relative spacing and wake geometry. A watchdog-only follow-up is a different resource experiment if censoring prevents interpretation. No criterion is weakened and no unavailable coefficient becomes zero.

Build executable SHA256`95be5ecad18cc99e92977ee0f024cd4776b77f74a840adc0579635030e8d2efc`; manifest SHA256`17bc9d4a301b7e65c31766a7193ed28b16cf886ac7cbf2c62b69b11ed5bdf4a9`. Reproduce a separate fresh campaign using`python -m tools.run_corrected_stability_study --output data/raw/stability-study-new`. Read-only reproduction of this audit uses its archived audit.py with the recorded --project and --raw arguments, copied to a fresh audit-output folder.

Local equation verification is recorded separately in[numerical-conventions-001.md](numerical-conventions-001.md). Physical validation and later surrogate evaluation remain separate workstreams.
