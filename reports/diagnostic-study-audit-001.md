# Independent diagnostic audit 001

Read-only audit: 16693 checks, 3 issues. No solver, compiler, or test reruns; no project imports.

Retained study: 12 attempts, 6 saved targets; states {'success': 6, 'nonconverged': 4, 'timeout': 2}.

Final diagnostic a002/b002 SHA256: `382d156d02b48928e748af2bfccb5b2fbef1839306cf004267f98a12599d4489`. Retained controlled003 SHA256: `9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`. Earlier geometry-only pilot001 builds are excluded from this final study.

The final diagnostic a002/b002 executables are byte-identical. The only Fortran source change from controlled003 is xoper.f: opt-in I/O, local readiness provenance, and a writer. Removing those additions restores the computational source. Ordered compiler flags and build commands match controlled003; REAL and DOUBLE PRECISION are 64 bits and bounds checking is enabled.

## Matched saved-output controls

| Airfoil | N | WN | State | 7 polar fields | PSAV bytes | CPWR bytes |
|---|---:|---:|---|---|---|---|
| 0008 | 1600 | 128 | exact_match | True | True | True |
| 2412 | 1600 | 512 | exact_match | True | True | True |
| 6208 | 400 | 128 | exact_match | True | True | True |

These comparisons establish saved-output noninterference for three cases only. Legacy BLDUMP files are preserved and hashed. Their Hk column is not certified: BLDUMP uses a local HSTINV without assigning it.

## Cold failure followups

| Airfoil | N | WN | ITER | Outcome | Last logged iteration | Last RMS token | Requested limit completed |
|---|---:|---:|---:|---|---:|---|---|
| 0008 | 1600 | 256 | 200 | nonconverged | 200 | 0.3740E+02 | True |
| 0008 | 1600 | 256 | 400 | timeout | 238 | 0.1242E+03 | False |
| 6208 | 800 | 256 | 200 | nonconverged | 200 | 0.3600E+04 | True |
| 6208 | 800 | 256 | 400 | nonconverged | 400 | 0.2264E+04 | True |
| 6208 | 1600 | 128 | 200 | nonconverged | 200 | 0.8715E+01 | True |
| 6208 | 1600 | 128 | 400 | timeout | 313 | 0.6933E+01 | False |

A timeout is right censored at 120 seconds, not evidence that ITER200 or ITER400 was exhausted. An iteration-limit inference requires the lower-limit run to finish its requested limit. Missing failed-case aerodynamic labels remain null.

## Available diagnostic measurements

| Case | Airfoil | N/WN | Wake span residual | First wake spacing | Surface flow/missing | Cp identity | Upper nodes | Lower nodes |
|---|---|---|---:|---:|---|---|---:|---:|
| case_0002 | 0008 | 1600/128 | 5.473365760622073e-09 | 0.0005784465499223401 | 1600/0 | True | 100 | 1 |
| case_0004 | 2412 | 1600/512 | 9.103828801926284e-14 | 0.0006701398564490368 | 1600/0 | True | 17 | 1 |
| case_0006 | 6208 | 400/128 | 4.118927421359331e-13 | 0.002452441270312189 | 400/0 | True | 5 | 15 |
| case_0007 | 0008 | 1600/256 | 3.9360292802825825e-10 | 0.0005784465499223401 | 0/0 | None | None | None |
| case_0008 | 0008 | 1600/256 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |
| case_0009 | 6208 | 800/256 | 6.934453011808728e-13 | 0.001192612691578887 | 0/0 | None | None | None |
| case_0010 | 6208 | 800/256 | 6.934453011808728e-13 | 0.001192612691578887 | 0/0 | None | None | None |
| case_0011 | 6208 | 1600/128 | 5.245642586970689e-09 | 0.0005879774977044505 | 0/0 | None | None | None |
| case_0012 | 6208 | 1600/128 | unavailable | unavailable | unavailable | unavailable | unavailable | unavailable |

Projection is independently recomputed from the current operative LE, TE and squared chord. Actual wake arclength span is compared with operative WAKLEN×CHORD. This I/O residual is measured; it is not a certified solver-error bound.

At Mach 0, UE=GAM/Qinf, Cf=Tau/(0.5 Qinf²), and Hk=H=Dstar/Theta only for positive Theta. Cp=1−UE² is checked with a scaled 32u floating arithmetic allowance, not a solver-error tolerance. Post-transition windows require both original adjacent flow nodes to be at/after current ITRAN and inside XOCTR..XOCTR+0.03, with no upstream or missing-node gap bridging. ITRAN beyond TE produces no surface window.

ES24.16E3 carries 17 significant decimal digits for binary64 round trips. Reported per-value decimal-format radii are 0.5×10^(exponent−16); printing, floating arithmetic, numerical solver error, and physical uncertainty remain distinct.

**Numerical accuracy remains unresolved. Training remains blocked.** Geometry/input uncertainty, numerical error bounds, transition/model assumptions, experimental validation, and surrogate accuracy are not established by this study.

## Issues

- controlled-dp-b-003: Ordered build commands unchanged ()
- diagnostic-dp-a-002: Ordered build commands unchanged ()
- diagnostic-dp-b-002: Ordered build commands unchanged ()
