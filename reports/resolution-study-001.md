# Surface and wake resolution sensitivity — study 001

Recorded 2026-10-15. **Numerical accuracy remains unresolved; training is blocked.**

The fixed study retained all 36 attempts: **22 saved targets with 22 valid export sets, 14 failed attempts**. Run states: `{'success': 22, 'timeout': 11, 'nonconverged': 3}`. SETEXP distribution warnings: **0**. These observations cover three selected conditions, not the full proposed application domain. No solver equations or production API were changed for this study; no training-label file was generated.

## Fixed design

NACA0008/Re1,000,000/alpha10 is the transition-sensitive case; NACA2412/Re1,000,000/alpha4 is the control; NACA6208/Re500,000/alpha−4 is the difficult condition. Every attempt is a fresh process with geometry81 points per side, Mach0, Ncrit9, transition limits1/1, TYPE1, ITER200, timeout60s and default wake-length factor1. The fixed PPAR ratio is1; upper/lower windows are .006–.014 for0008 and .005–.02 for2412/6208. Identical input geometry bytes are used within each condition.

Surface sweeps use N200/400/800/1600 at WN128 and again at WN256. The wake sweep holds N1600 and uses WN16/32/64/128/256/512. Shared settings are solved once, giving 12 unique targets per condition and36 overall. Requested settings and complete scripts were frozen before the first solve; actual counts and spacing were measured separately.

The reviewed controlled003 executable is pinned to SHA256 `9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`, with REAL64/DOUBLE PRECISION64 and bounds checking. See [build provenance](solver-build-001.md).

## Saved coefficients

Cells below are **CL / CD**. Failure cells are deliberately missing coefficients; transient console values never substitute for a saved valid target.

| Case / wake count | N200 | N400 | N800 | N1600 |
|---|---|---|---|---|
| 0008 / WN128 | 1.0469 / 0.02048 | 1.0485 / 0.02002 | 1.0487 / 0.01999 | 1.0490 / 0.01991 |
| 0008 / WN256 | 1.0469 / 0.02047 | 1.0485 / 0.02003 | 1.0486 / 0.02000 | timeout |
| 2412 / WN128 | 0.7167 / 0.00701 | 0.7171 / 0.00702 | 0.7172 / 0.00703 | 0.7171 / 0.00703 |
| 2412 / WN256 | 0.7167 / 0.00701 | 0.7171 / 0.00702 | 0.7172 / 0.00703 | 0.7171 / 0.00703 |
| 6208 / WN128 | nonconverged | 0.1440 / 0.04142 | 0.1441 / 0.04151 | timeout |
| 6208 / WN256 | nonconverged | 0.1439 / 0.04157 | nonconverged | timeout |

| Case at N1600 | WN16 | WN32 | WN64 | WN128 | WN256 | WN512 |
|---|---|---|---|---|---|---|
| 0008 | timeout | timeout | timeout | 1.0490 / 0.01991 | timeout | timeout |
| 2412 | 0.7173 / 0.00703 | 0.7171 / 0.00703 | 0.7171 / 0.00703 | 0.7171 / 0.00703 | 0.7171 / 0.00703 | 0.7171 / 0.00703 |
| 6208 | timeout | timeout | timeout | timeout | timeout | timeout |


The control2412 has identical printed CD at N800/N1600 and throughout the N1600 wake sweep; this is rounding-limited agreement, not a zero-error claim. For0008 at WN128, N800→1600 changes CL by+0.0003 and CD by−0.00008; the previous CD increment was−0.00003, so a shrinking-change plateau is not established. The WN256 finest point failed. For6208, N400→800 at WN128 changes CD by+0.00009; at N400, changing WN128→256 changes CD by+0.00015. Its finer families remain incomplete. Four of nine families are export-complete; the other five are incomplete.

Adjacent changes and differences between the WN128/WN256 surface increments are retained in [machine-readable evidence](resolution-study-001.json). Missing levels are not bridged. A same printed value or small increment is a sensitivity observation, not a demonstrated numerical error bound.

![Lift sensitivity](resolution-study-001-cl.png)
![Drag sensitivity](resolution-study-001-cd.png)

Bars show saved-output rounding only: ±0.00005 CL and ±0.000005 CD per value. Adjacent differences carry conservative rounding radii ±0.0001 CL/±0.00001 CD; a difference of two surface increments carries ±0.0002 CL/±0.00002 CD. These exclude geometry, iteration, discretization and model uncertainty. Count axes do not represent uniform mesh ratios. SVG versions are also retained.

## Actual spacing and coupled controls

| Case / N / WN | Surface min / max spacing | Terminal-panel mean | First wake Δs | Wake span Δs |
|---|---|---|---|---|
| 0008 / 200 / 128 | 0.0013444 / 0.0129861 | 0.0051111 | 0.00511 | 1.00000 |
| 0008 / 400 / 128 | 0.0006682 / 0.0064646 | 0.0024175 | 0.00242 | 1.00000 |
| 0008 / 800 / 128 | 0.0003332 / 0.0032257 | 0.0011741 | 0.00117 | 1.00000 |
| 0008 / 1600 / 128 | 0.0001659 / 0.0016115 | 0.0005785 | 0.00058 | 1.00000 |
| 2412 / 200 / 128 | 0.0016090 / 0.0154302 | 0.0056747 | 0.00567 | 1.00007 |
| 2412 / 400 / 128 | 0.0007998 / 0.0076817 | 0.0027470 | 0.00274 | 1.00008 |
| 2412 / 800 / 128 | 0.0003989 / 0.0038333 | 0.0013515 | 0.00135 | 1.00008 |
| 2412 / 1600 / 128 | 0.0001988 / 0.0019151 | 0.0006700 | 0.00067 | 1.00008 |
| 2412 / 1600 / 256 | 0.0001988 / 0.0019151 | 0.0006700 | 0.00067 | 1.00008 |
| 2412 / 1600 / 16 | 0.0001988 / 0.0019151 | 0.0006700 | 0.00067 | 1.00008 |
| 2412 / 1600 / 32 | 0.0001988 / 0.0019151 | 0.0006700 | 0.00067 | 1.00008 |
| 2412 / 1600 / 64 | 0.0001988 / 0.0019151 | 0.0006700 | 0.00067 | 1.00008 |
| 2412 / 1600 / 512 | 0.0001988 / 0.0019151 | 0.0006700 | 0.00067 | 1.00008 |
| 6208 / 400 / 128 | 0.0007277 / 0.0069235 | 0.0024523 | 0.00245 | 1.00091 |
| 6208 / 800 / 128 | 0.0003628 / 0.0034553 | 0.0011926 | 0.00119 | 1.00091 |


Distances above use saved nominal input-coordinate units. Surface Euclidean distances come from six-decimal PSAV coordinates; their conservative rounding radius is √2×10⁻⁶. Wake s differences come from five-decimal DUMP output, giving ±10⁻⁵ per difference. Full endpoint coordinates and spacing statistics are in [CSV](resolution-study-001.csv) and JSON.

Archived source explains why these are **coupled setting sensitivities**. `xpanel.f:1282–1283` derives the first wake interval from the two terminal surface intervals. Holding WN constant therefore leaves wake count fixed while changing its spacing and trajectory. At fixed N, increasing WN preserves the first interval and redistributes later intervals; doubling wake count is not uniform refinement. The two surface families expose sensitivity to wake count, but do not separately bound surface and wake error.

SETEXP (`xutils.f:41–60`) may exhaust100 Newton steps, issue a warning and continue with its last ratio. It has no fallback or final endpoint enforcement. A saved target with such a warning remains evidence with unresolved distribution quality. CD uses final-wake state through Squire–Young (`xfoil.f:1123–1131`), so endpoint consistency matters.

WAKLEN1 requests one **operative fitted chord** of wake arclength, not endpoint x=2. PANGEN recomputes the spline LE/CHORD (`xfoil.f:2063–2072`); LOAD's printed chord is historical buffer CHORDB. The operative value is not exported, so exact requested wake span and residual remain null. Observed span and endpoint are measured without claiming a certified endpoint tolerance.

## Retained failures

| Case | N / WN | State | Last logged iteration / RMS |
|---|---|---|---|
| 0008 | 1600 / 256 | timeout | 79 / 0.7587E+00 |
| 0008 | 1600 / 16 | timeout | 114 / 0.4316E+03 |
| 0008 | 1600 / 32 | timeout | 113 / 0.4963E+03 |
| 0008 | 1600 / 64 | timeout | 117 / 0.3206E+04 |
| 0008 | 1600 / 512 | timeout | 58 / 0.1204E+02 |
| 6208 | 200 / 128 | nonconverged | 200 / 0.8319E+04 |
| 6208 | 1600 / 128 | timeout | 102 / 0.8353E+00 |
| 6208 | 200 / 256 | nonconverged | 200 / 0.5622E+03 |
| 6208 | 800 / 256 | nonconverged | 200 / 0.3600E+04 |
| 6208 | 1600 / 256 | timeout | 79 / 0.5089E+02 |
| 6208 | 1600 / 16 | timeout | 105 / 0.1013E+01 |
| 6208 | 1600 / 32 | timeout | 111 / 0.6785E+00 |
| 6208 | 1600 / 64 | timeout | 102 / 0.4280E+03 |
| 6208 | 1600 / 512 | timeout | 57 / 0.4116E+00 |


Timeout60s is a resource limit, not proof that200 iterations were completed. Last logged iteration/RMS are diagnostic; they are not accepted coefficients. VISCAL's RMS<10⁻⁴ convergence rule is itself not a bound on iteration error. No automatic retries or continuation runs were added to this frozen family.

## Measurement correction and independent review

An independent audit found that selecting a raw-x proxy window could leave disjoint contour intervals. The original diagnostic then paired non-adjacent selected nodes and overstated a gradient. Two analytic regression cases reproduced the defect before correction. The corrected diagnostic considers only original consecutive flow nodes whose endpoints lie in the proxy window.

Original36 solver attempts, frozen sources and original analysis remain intact under `data/raw/resolution-study-001`. Additive corrected diagnostics, source snapshots, original-file hashes and the correction driver are under `data/raw/resolution-analysis-002`; **zero solver reruns** were used for this correction. Coefficients and solve classifications are unchanged. Final full test suite: **67 passing tests**. [Independent audit](resolution-study-audit-001.md) checks the raw evidence and the additive correction separately.

The independent audit completed **8,019 checks with zero integrity/recomputation discrepancies**. Seven original0008 upper proxy windows contained disjoint gaps; all seven corrected windows independently match the retained source data. Corrected WN128 upper proxy maximum velocity increments across N200/400/800/1600 are0.17950/0.13949/0.06809/0.03582, replacing invalid values around2.2–2.3. Hk-drop maxima were unchanged. These remain raw-x proxy diagnostics with unresolved normalization.

Polar transition coordinates are projected fitted-chord XOCTR (`xbl.f:452–458`), while DUMP x is raw geometry x. The optional .03 raw-x window is explicitly a **proxy with unresolved coordinate transformation**, not an exact post-transition chord window. No normalization is fabricated from the historical LOAD chord or logged transition indices.

## Error ledger and next work

| Component | Current evidence / limit |
|---|---|
| Geometry/input representation | Fixed81 points per side here; coordinate/spline sensitivity unresolved |
| Surface and wake discretization | Measured setting sensitivities and actual spacing; coupling, incomplete families and nonuniform refinement prevent a justified error bound |
| Iteration and initialization | Cold/200/60s procedure held fixed; iteration-error bound and difficult-case recovery unresolved |
| Saved-output rounding | Quantified above; printed ties and tiny changes do not establish exact equality |
| Exact chord/transition/end-state diagnostics | Current operative transform/target not exported; exact post-transition window and wake endpoint residual unresolved |
| Physical-model/experimental uncertainty | Unvalidated and separate from numerical verification; missing uncertainty is unknown |
| Surrogate error | No model trained |

The proposed total per-case budgets CL0.005/CD0.00010 remain proposals. They are not frozen acceptance criteria and are not demonstrated error bounds. Three selected conditions cannot establish accuracy over the proposed domain.

Next obtain trustworthy operative geometry/high-precision diagnostic outputs, investigate the incomplete refinement families, then assess coordinate/spline and iteration sensitivity. Justify per-case intervals and freeze supported scope/criteria before any acceptance campaign or training. The user will keep this chat until numerical accuracy is demonstrated.

The choice to report measured sensitivity without extrapolated error follows the conditions and cautions in [NASA's spatial-convergence guidance](https://www.grc.nasa.gov/www/wind/valid/tutorial/spatconv.html). Solver conventions are checked against archived source and [Drela's XFOIL documentation](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt). No Richardson/GCI estimate is asserted for this coupled, incomplete and nonuniform family.

## Reproduction and evidence

Run `python -m tools.run_resolution_study --output data/raw/resolution-study-new` from the project using the reviewed local controlled003 executable and a fresh output path. This command performs36 new solves; do not repeat completed evidence merely for reassurance. The retained analysis correction driver can recompute diagnostics without solver execution; its pinned paths identify this completed study.

Raw plans/manifests, exact inputs, settings, geometry, solver logs, polars and exports are retained. The report-generation/plot drivers and full test log are saved with the raw evidence. Graphify's saved map was queried for navigation; it predates the solver work and remains marked for refresh. Ponytail, Karpathy, TDD and independent source/evidence review were applied. No push or external publication occurred.
