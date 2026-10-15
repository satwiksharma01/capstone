# Precise solver diagnostics and failed-case follow-up — study 001

Recorded 2026-10-15. **Numerical accuracy remains unresolved; training is blocked.**

All 12 frozen attempts are retained: **6 saved targets**, run states `{'success': 6, 'nonconverged': 4, 'timeout': 2}`. Three matched control pairs check selected saved outputs after adding optional diagnostics. None of the six failed-case follow-ups produced accepted coefficients. The implementation passes **92 automated tests**; the independent evidence audit is linked below. Extra printed digits improve measurement precision and do not establish aerodynamic accuracy.

## Build and fixed protocol

The optional research command `DXPR filename` exports operative fitted geometry, requested and solved conditions, current-call residuals, and guarded coefficients/flow primitives using ES24.16E3 (17 significant digits). It is read-only with respect to solver numerical state. Operative CHORD/LE come from the current PANGEN result. Current transition ITRAN is exported after its solver remapping. A local readiness flag is set only by the current viscous ALFA and cleared by every intervening non-DXPR command. Before-solve and cleared exports cannot expose accepted coefficients or flow. Pointer checks exclude uninitialized IBL1 mappings.

Final diagnostic002 builds reproduce byte for byte: SHA256 `382d156d02b48928e748af2bfccb5b2fbef1839306cf004267f98a12599d4489`. The matched controlled003 executable is `9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`. Both retain REAL64/DOUBLE64, bounds checks and capacities 1600 surface / 512 wake. Exact compiler/source/archive/driver hashes are retained in build manifests. Geometry-only diagnostic001 pilots were superseded before this campaign and remain preserved. No solver equations, production defaults or production API were changed.

All runs start cold: geometry 81 points per side, Mach0, Ncrit9, transition limits1/1, TYPE1, WAKLEN1, PPAR R1. Refinement windows are .006–.014 for 0008 and .005–.02 for 2412/6208. Each run has a 120 s cap. Three old/new pairs use ITER200; the three failed settings each use ITER200 then ITER400. Scripts and source snapshots were frozen before the first solve. No warm starts, automatic retries or training-label exports were added.

## Matched controls and coefficient precision

| Case / N / WN | Saved polar / pressure / surface control | Precise CL | Precise CD |
|---|---|---|---|
| 0008 / 1600 / 128 | exact_match | 1.049007147718684 | 0.019910316143261695 |
| 2412 / 1600 / 512 | exact_match | 0.71710537918845707 | 0.0070286121940497286 |
| 6208 / 400 / 128 | exact_match | 0.14398217966099414 | 0.041415895390006084 |

`exact_match` means all seven saved polar fields match exactly and PSAV/CPWR files are byte-identical for that pair. All three current diagnostic controls have complete flow correspondence and pass the Mach0 Cp identity check. All six precise coefficient/transition fields agree with saved polar values within their printing radii plus a separately stated floating-point allowance. This establishes selected output noninterference; it does not establish general solver equivalence or a numerical error bound. The JSON retains every comparison.

Legacy DUMP Hk is excluded from these correctness checks. Archived BLDUMP uses an unassigned local HSTINV. Finite or identical old Hk values are therefore not evidence of correctness. Old raw files remain unchanged. The new Mach0 diagnostic derives Hk=H=Dstar/Theta only for positive Theta from guarded primitives; otherwise it reports unknown.

## Failed-case outcomes

| Case / N / WN | ITER limit | Outcome | Last iteration / RMS | Completed limit | Time (s) |
|---|---|---|---|---|---|
| 0008 / 1600 / 256 | 200 | nonconverged | 200 / 37.4 | True | 101.29 |
| 0008 / 1600 / 256 | 400 | timeout | 238 / 124.2 | False | 120.02 |
| 6208 / 800 / 256 | 200 | nonconverged | 200 / 3600 | True | 19.28 |
| 6208 / 800 / 256 | 400 | nonconverged | 400 / 2264 | True | 35.00 |
| 6208 / 1600 / 128 | 200 | nonconverged | 200 / 8.715 | True | 73.10 |
| 6208 / 1600 / 128 | 400 | timeout | 313 / 6.933 | False | 120.02 |

Increasing the time cap from the prior 60 s study allowed 0008/N1600/WN256 to finish its 200 iterations, but it did not converge. At ITER400 it is right-censored by 120 s, so the 400-iteration outcome is unknown. The 6208/N800/WN256 pair completes both limits without converging; extra iterations did not recover a valid target. The 6208/N1600/WN128 run also finishes 200 iterations without converging, then times out at the 400 limit; its completed 400-iteration outcome remains unknown. Console coefficients from these attempts are never accepted labels. Lower finite RMS at a later step alone is not an error bound or evidence of eventual convergence.

![Logged residual histories](diagnostic-study-001-residuals.png)

The figure shows actual logged RMS and last logged points, with no extrapolation beyond timeout. 0 nonpositive, malformed or nonfinite residual records are omitted from the logarithmic display and counted per run in JSON. Lines show diagnostic histories, not uncertainty intervals. Requested ITER is an upper limit, not a promise that it is reached. This follows [XFOIL's documented iteration semantics](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt) and the distinction between residual monitoring and solution convergence in [NASA's iterative-convergence guidance](https://www.grc.nasa.gov/www/wind/valid/tutorial/iterconv.html).

## Operative geometry and wake target

| Case / N / WN / ITER | Operative chord | Measured wake span | Span minus target |
|---|---|---|---|
| 0008 / 1600 / 128 / 200 | 0.999999999 | 1 | +5.473365761e-09 |
| 2412 / 1600 / 512 / 200 | 1.00007872 | 1.00007872 | +9.103828802e-14 |
| 6208 / 400 / 128 / 200 | 1.00091078 | 1.00091078 | +4.118927421e-13 |
| 0008 / 1600 / 256 / 200 | 0.999999999 | 0.999999999 | +3.936029280e-10 |
| 6208 / 800 / 256 / 200 | 1.00091079 | 1.00091079 | +6.934453012e-13 |
| 6208 / 800 / 256 / 400 | 1.00091079 | 1.00091079 | +6.934453012e-13 |
| 6208 / 1600 / 128 / 200 | 1.00091079 | 1.00091079 | +5.245642587e-09 |

Target span is WAKLEN×operative CHORD; measured span is S(N+NW)−S(N+1). Chord/span columns are shortened for display; JSON retains full values and print radii. The first wake S equals the last surface S even though their XY points differ. Residuals above are measured endpoint-distribution discrepancies, not tolerances, certified bounds or total CFD errors. Completed nonconverged runs can expose geometric wake data; their physical flow remains unavailable. Timeouts expose only their valid pre-solve geometry. Diagnostic states across the nine instrumented runs: `{'valid': 7, 'partial': 2}`.

Holding WN fixed still changes wake spacing when surface spacing changes. XYWAKE derives the first wake interval from terminal surface intervals, and count changes redistribute later intervals nonuniformly. High precision resolves the prior unexported target; it does not remove this coupling or complete the previous refinement families.

## Current post-transition windows

Coordinates use the current fitted chord: cx=XTE−XLE, cy=YTE−YLE, c²=cx²+cy², x/c=((x−XLE)cx+(y−YLE)cy)/c². Each .03-chord band starts at current XOCTR. Both endpoints must have current IBL≥ITRAN, lie on the surface at/before the trailing edge, and be original adjacent same-side nodes. A projected-x band alone can include upstream contour nodes near a curved leading edge; current ITRAN removes that ambiguity. Strict computed boundaries retain their own rounding/conditioning limitation.

| Case / side | Current ITRAN / TE | Selected nodes | Max adjacent speed increment | Max adjacent Hk drop |
|---|---|---|---|---|
| 0008 / upper | 244 / 960 | 100 | 0.0358160146 | 1.62982806 |
| 0008 / lower | 642 / 642 | 1 | unavailable | unavailable |
| 2412 / upper | 533 / 878 | 17 | 0.0036030134 | 0.0888188422 |
| 2412 / lower | 724 / 724 | 1 | unavailable | unavailable |
| 6208 / upper | 168 / 197 | 5 | 0.0074813013 | 0.194492633 |
| 6208 / lower | 46 / 205 | 15 | 0.0133521373 | 15.6409063 |

One selected node has no adjacent step: its gradient is unknown, not zero. These are local resolution diagnostics, not acceptance thresholds. For 0008, the upper Hk drop remains about 1.63 at N1600. For 6208 at N400, the lower Hk drop is about 15.64. Their accuracy implications require stable refinement evidence rather than a threshold invented after observation. Previously reported raw-x DUMP proxy values remain historical evidence; they are not silently replaced or used as verified Hk.

At Mach0: Ue=GAM/QINF, Cf=TAU/(0.5 QINF²), Hk=H=Dstar/Theta for positive Theta, and Cp=1−Ue². Independent worked values, including a rotated 3–4–5 chord, verify these definitions. Parser checks use a documented 32u scaled arithmetic/conditioning allowance; coefficient correspondence uses polar half-quanta plus 64u. These are floating-point checks, not solver-error allocations. A printed diagnostic value has radius 0.5×10^(printed exponent−16); the metadata retain individual and per-array maximum printing radii. More digits do not recover missing solver accuracy.

## Verification, error ledger and next work

The final full suite passes 92 tests. Tests include current-call invalidation, invalid metadata/pointers/projections, post-transition membership and adjacency, independent flow/geometry values, nonfinite failed residuals, unknown zero-Theta ratios and overflow handling. Both final source builds are identical. The [independent raw-evidence audit](diagnostic-study-audit-001.md) completes 16,693 checks of archived drivers, frozen scripts, artifact hashes, exact arrays and independently recomputed measurements without solver reruns. Three initial build-command findings are resolved by the separate [path-only addendum](diagnostic-study-audit-001-addendum.md): only each build's absolute precision-probe invocation path differs; all 39 ordered compile/link commands and flags match. The original audit remains unchanged; zero issues remain unresolved.

| Component | Current evidence / remaining limit |
|---|---|
| Diagnostic precision and operative normalization | Current geometry/transform/wake target measured; raw print radii and arithmetic checks recorded |
| Iteration behavior | Six controlled failed-case follow-ups; none recovered; two timed out; no per-case iteration-error bound |
| Surface/wake discretization | Previous incomplete, coupled, nonuniform sensitivity families remain unresolved; no GCI or defensible error bound |
| Geometry/input representation | Fixed 81 points per side; coordinate/spline sensitivity still unresolved |
| Legacy DUMP Hk | Unassigned HSTINV prevents treating old values as verified shape factors; raw files preserved |
| Supported domain | These selected cases do not establish the proposed full domain;6208/Re1M/alpha−4 remains unresolved |
| Physical-model/experimental uncertainty | Separate and unvalidated; unknown uncertainty remains unknown |
| Surrogate error | No model trained |

Proposed total budgets CL 0.005/CD 0.00010 remain proposals, not frozen criteria or established bounds. Next use the precise diagnostics to investigate failed refinement cases and test a controlled stabilization/initialization approach, then check coordinate/spline and iteration sensitivity on stable families. Justify per-case numerical intervals and freeze the supported scope/criteria before bulk labels or training. [NASA's spatial-convergence guidance](https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html) does not justify extrapolation from this incomplete, coupled family. The user will continue this chat until numerical accuracy is demonstrated.

## Evidence and reproduction

Raw evidence: `data/raw/diagnostic-study-001`; independent audit: `data/raw/diagnostic-audit-001`. Plans, manifests, exact commands, source snapshots, geometry, logs, polars, diagnostic phases and failed cases remain retained. Compact [JSON](diagnostic-study-001.json), [CSV](diagnostic-study-001.csv), and an SVG version of the figure accompany this report. Report/audit drivers and the 92-test log are archived with raw evidence.

For a deliberately new campaign, use `python -m tools.run_diagnostic_study --output data/raw/diagnostic-new` with the pinned local executables and a fresh path. This performs 12 new solves; completed evidence need not be rerun. `tools.build_xfoil --diagnostics` adds the optional guarded export to the reviewed source-build workflow. The production interface stays unchanged. Ponytail, Karpathy, relevant agent skills and Graphify navigation were used; the generated Graphify map predates this increment and remains marked for refresh. No push or external publication occurred.
