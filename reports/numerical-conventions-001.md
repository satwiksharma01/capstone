# Independent local force, moment and drag checks 001

Recorded 2026-10-16. **33/33 selected assertions pass. Numerical accuracy remains unresolved; training stays blocked.**

The actual archived `CLCALC` and `CDCALC` routines were compiled unchanged against independently worked synthetic states. Both routine byte streams match the pinned XFOIL source ZIP. The complete probe, analytic derivation, source copies, compiler commands, executable, output, initial compiler-environment failure and recovery are preserved in [raw evidence](../data/raw/numerical-conventions-001/force-checks/README.md).

## Results and provenance

| Check | Independently expected result |
|---|---|
| Prescribed rectangle pressures, zero angle, quarter-chord reference | CL=1, pressure-integral CD=0, clockwise-positive CM=-1/4 |
| Reference shifted to mid-chord | CM=0; force unchanged |
| Same pressure field rotated to pi/2 radians | CL=0, pressure-integral CD=1, CM=-1/4, dCL/dalpha=-1 |
| Gamma and free-stream speed both doubled | Coefficients unchanged |
| Uniform pressure on a closed contour | Zero force and moment |
| Selected Mach-squared derivative at Mach0 | dCL/d(M²)=1/4 for the baseline pressure fixture |
| Synthetic wake and shear, Qinf1 | CD=CDF=1/2048 exactly |
| Same wake/shear, Qinf2 | CD=1/32768; CDF=1/8192 exactly |
| Clean inviscid zero-shear state | CD=CDF=0 exactly |

31 equation/convention assertions and two storage assertions pass. REAL and DOUBLE PRECISION are both64bits. Maximum absolute residual is5.551115123125783e-17. The selected arithmetic allowance is64 binary64 epsilons times the stated natural coefficient scale; precision and clean inviscid zeros are exact checks. This is a probe allowance, not a global floating-point bound or aerodynamic error budget. The independent derivation and every numeric row are retained.

The probe used O2, disabled FMA contraction, REAL64/DOUBLE64, bounds checks and division/invalid/overflow traps. Compiler and runtime exit codes are0; final compiler and runtime stderr are empty. Executable SHA256: `cf922b81d0cb4be63bb63b2098c8cfb3bfe5f75fbc3e61a53cb6315717707fe6`. Reviewed source-build manifest SHA256: `17bc9d4a301b7e65c31766a7193ed28b16cf886ac7cbf2c62b69b11ed5bdf4a9`.

A separate standard-library audit independently re-evaluated every saved expectation, residual and allowance; checked all31 original file hashes, original ZIP routine equality and build/compiler identity; and rejected three deliberately corrupted controls (nonfinite value, wrong analytic expectation and missing assertion). **65 checks pass,0 issues.** [Audit record](../data/raw/numerical-conventions-001/force-checks-independent-audit.json). Reproduce read-only with `python -X utf8 data/raw/numerical-conventions-001/audit_force_checks.py`; an optional fresh output path saves a new audit without overwriting archived evidence. No compiler or flow-solver rerun is needed for this audit.

## Convention and coverage limits

`CLCALC` at archived xfoil.f:1031–1111 supplies the surface-pressure drag integral. In the viscous reporting path xoper.f:2589 replaces `CDP` with `CD-CDF`. Therefore the reported viscous polar CDp and direct surface-pressure integral must not be mixed. `CDCALC` ends at xfoil.f:1151;1157 belongs to the following routine.

The existing project convention remains nominal generating chord1, alpha in degrees relative to the generating x-axis, and finite trailing-edge geometry without subsequent normalization. The fitted XFOIL spline chord can differ; see [selected-point geometry verification](verification-001.md). The [official XFOIL manual, Units and Force calculation](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt) documents the unit-reference force, moment and Reynolds conventions. A different geometric chord requires explicit conversions for external comparisons.

An adversarial follow-up found that the baseline rectangle's pressure-gradient moment terms cancel. These33 assertions consequently cannot detect removal of that term. A separate preregistered nonuniform-pressure fixture is needed before declaring moment coverage complete. Command degree conversion, nonunit-chord/Re scaling and conditioning propagation also need adequate independent evidence. The passing probe is a local check, not proof of every numerical equation or input path.

No panel/BL solution, mesh convergence, nonlinear branch uniqueness, physical model or experimental validation is established by these states. The Squire–Young drag formula is checked as the chosen model; its physical validity is separate. Step3 of the master accuracy plan remains incomplete, as do surface/wake/input/iteration intervals and full-scope acceptance. Proposed total budgets CL0.005/CD0.00010 remain unchanged and unfrozen.
