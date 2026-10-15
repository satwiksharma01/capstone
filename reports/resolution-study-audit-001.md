# Independent resolution-study audit

Audit checks: 8019; integrity/recomputation issues: 0.

36 attempts; 22 saved targets; 22 valid exports; 0 SETEXP warnings.

A complete evidence audit is not an accuracy pass. Numerical accuracy remains unresolved and training remains blocked.

| Case/family | Finest adjacent levels | ΔCL | ΔCD | State | SETEXP warning |
|---|---|---:|---:|---|---|
| 0008-surface-WN128 | 800→1600 | 0.0003 | -8e-05 | measured_sensitivity | False |
| 0008-surface-WN256 | 800→1600 | None | None | unresolved | False |
| 0008-wake-N1600 | 256→512 | None | None | unresolved | False |
| 2412-surface-WN128 | 800→1600 | -0.0001 | 0.0 | measured_sensitivity | False |
| 2412-surface-WN256 | 800→1600 | -0.0001 | 0.0 | measured_sensitivity | False |
| 2412-wake-N1600 | 256→512 | 0.0 | 0.0 | measured_sensitivity | False |
| 6208-surface-WN128 | 800→1600 | None | None | unresolved | False |
| 6208-surface-WN256 | 800→1600 | None | None | unresolved | False |
| 6208-wake-N1600 | 256→512 | None | None | unresolved | False |

## Raw coefficient table

| NACA | N | WN | CL | CD | Saved/valid | SETEXP |
|---|---:|---:|---:|---:|---|---|
| 0008 | 200 | 128 | 1.0469 | 0.02048 | True/True | False |
| 0008 | 400 | 128 | 1.0485 | 0.02002 | True/True | False |
| 0008 | 800 | 128 | 1.0487 | 0.01999 | True/True | False |
| 0008 | 1600 | 128 | 1.049 | 0.01991 | True/True | False |
| 0008 | 200 | 256 | 1.0469 | 0.02047 | True/True | False |
| 0008 | 400 | 256 | 1.0485 | 0.02003 | True/True | False |
| 0008 | 800 | 256 | 1.0486 | 0.02 | True/True | False |
| 0008 | 1600 | 256 | None | None | False/False | False |
| 0008 | 1600 | 16 | None | None | False/False | False |
| 0008 | 1600 | 32 | None | None | False/False | False |
| 0008 | 1600 | 64 | None | None | False/False | False |
| 0008 | 1600 | 512 | None | None | False/False | False |
| 2412 | 200 | 128 | 0.7167 | 0.00701 | True/True | False |
| 2412 | 400 | 128 | 0.7171 | 0.00702 | True/True | False |
| 2412 | 800 | 128 | 0.7172 | 0.00703 | True/True | False |
| 2412 | 1600 | 128 | 0.7171 | 0.00703 | True/True | False |
| 2412 | 200 | 256 | 0.7167 | 0.00701 | True/True | False |
| 2412 | 400 | 256 | 0.7171 | 0.00702 | True/True | False |
| 2412 | 800 | 256 | 0.7172 | 0.00703 | True/True | False |
| 2412 | 1600 | 256 | 0.7171 | 0.00703 | True/True | False |
| 2412 | 1600 | 16 | 0.7173 | 0.00703 | True/True | False |
| 2412 | 1600 | 32 | 0.7171 | 0.00703 | True/True | False |
| 2412 | 1600 | 64 | 0.7171 | 0.00703 | True/True | False |
| 2412 | 1600 | 512 | 0.7171 | 0.00703 | True/True | False |
| 6208 | 200 | 128 | None | None | False/False | False |
| 6208 | 400 | 128 | 0.144 | 0.04142 | True/True | False |
| 6208 | 800 | 128 | 0.1441 | 0.04151 | True/True | False |
| 6208 | 1600 | 128 | None | None | False/False | False |
| 6208 | 200 | 256 | None | None | False/False | False |
| 6208 | 400 | 256 | 0.1439 | 0.04157 | True/True | False |
| 6208 | 800 | 256 | None | None | False/False | False |
| 6208 | 1600 | 256 | None | None | False/False | False |
| 6208 | 1600 | 16 | None | None | False/False | False |
| 6208 | 1600 | 32 | None | None | False/False | False |
| 6208 | 1600 | 64 | None | None | False/False | False |
| 6208 | 1600 | 512 | None | None | False/False | False |

## Limits and retained warnings

- Saved targets and successful exports do not demonstrate accuracy, mesh quality, or a justified numerical error bound.
- SETEXP warning continues with the final Newton iterate; there is no fallback or endpoint enforcement.
- Surface changes alter the initial wake spacing; wake trajectory depends on the inviscid field. These are coupled setting sensitivities.
- Raw wake arclength span is measured. The operative fitted CHORD/LE are not exported; printed LOAD chord is historical and does not justify a target-length residual.
- Transition windows compare raw DUMP x with normalized, fitted-chord transition XOCTR. They are proxies rather than exact normalized post-transition windows.
- Original raw-x window selection can leave disjoint contour intervals and bridge excluded nodes. The separate additive correction is verified against originally adjacent same-side node pairs; original values remain retained and gaps explicitly listed here.
- Saved-output rounding radii are separate from unknown solver numerical and physical-model uncertainties. Nulls are missing values, never zeros.
- No GCI, order estimate, extrapolation, demonstrated error bound, physical validation, training, or solver/test rerun was performed.

Proxy windows with selected-node adjacency gaps: 7.

## Issues

Separate corrected proxy windows with changed metrics: 7.

No integrity or numerical recomputation discrepancies found.

Frozen plan SHA256: `e45d7da07cc3936c7d11999ee22923ee820f80f960a3aded82356b6aac7eb982`.
Solver SHA256: `9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`.

The JSON includes every recomputed metric, warning flag, original-index proxy gap, family increment and a complete raw-file SHA256 inventory.
