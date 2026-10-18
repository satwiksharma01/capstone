# Five-level fit feasibility diagnostic

All five original calibration levels were retained: N400/600/800/1000/1200 with WN128/192/256/320/384. The declared coordinate is h=1/(N−1). The protocol and implementation preparation were frozen before this single calibration fit. Ten groups of independent worked and invariance fixtures passed; three Python sources passed syntax checks. NumPy 2.3.5 SVD least squares was used, without a solver run or any E: changes.

These are diagnostic fit components. They are not validated numerical error intervals, formal GCI values, proof of coverage, or accuracy/training releases. The original proposed total budgets CL 0.005 and CD 0.0001 remain unchanged proposals.

| Quantity | Appendix A selection | Section 2.4 selection | Extrapolate phi0 | Finest-level diagnostic U |
|---|---|---|---:|---:|
| CL | Weighted RE, p=0.9111532958 | Same | 0.1445358372 | 0.003221874344 |
| CD | Weighted mixed h+h² fallback | Same | 0.04115449599 | 0.001110141086 |

The two published selection interpretations coincide for these observations; their reported envelope therefore has zero method-choice spread. This does not test broader model adequacy.

For CL, sigma=0.000250698900 exceeds D=0.000149012800. The inflated sigma≥D formula applies. At N1200, e=0.0002812204182 and d=0.0001064301350. The unweighted RE candidate instead has p=0.1591931541 and sigma=0.000260506751. Both search minima are stable across the three declared finite windows; local column-normalized Jacobian condition numbers are about 45.7 weighted and 1302 unweighted. This is local arithmetic evidence, without a global optimum or statistical identifiability claim.

For CD, both signed-p searches select their positive outer boundary at p=8, 16 and 32 as the window expands. The objective keeps decreasing. Therefore the RE route is explicitly unavailable; p is not clamped into the acceptable range and no global optimum is asserted. The six fixed-fit fallback selects weighted h+h² with sigma=0.00005735502536<D=0.00008076535837. At N1200, e=0.0003417238121 and d=0.00002761462406. No usable observed p exists for the safety-factor test.

Neither raw coefficient sequence is monotonic. Fs=3 applies to both. The CD diagnostic component exceeds the proposed total CD budget by about a factor of 11; it gives no support for an accuracy pass. A smaller CL component also cannot certify its proposed total budget because eligibility and separate components are unresolved.

| N | CL diagnostic U | CD diagnostic U |
|---:|---:|---:|
| 400 | 0.005603159442 | 0.0004951357517 |
| 600 | 0.005333905213 | 0.001283087618 |
| 800 | 0.004168768026 | 0.001305458449 |
| 1000 | 0.003557405953 | 0.001210557521 |
| 1200 | 0.003221874344 | 0.001110141086 |

The nominal h coordinate is a declared refinement path, not proof of geometrically similar meshes. The trailing-edge spacing-profile defects, generated wakes, flow/branch comparability, finite-wake/domain treatment and Squire–Young extrapolation remain material eligibility/component questions. Same-angle reentry measures a particular iteration sensitivity and does not alone establish the paper's negligible-iteration assumption. Geometry representation, arithmetic/conditioning, physical-model discrepancy and future surrogate errors remain separate. No unquantified components have been summed or hidden in U. N1450 was not observed or fitted; the already seen N1600 pilot was not included.

Provenance:

- Protocol SHA256: `bd8f557c868d82c6b6b0585ca1b1a142913c804fb9c50fe2a856341934f48a08`.
- Preparation SHA256: `a016e9837cdaa6caeca73d84747ac706b129f3c5a9010de8a855f59e2d703778`.
- Original joint audit SHA256: `2a86cd6df2f4f73b2afccf8e11eae55eac4507b4e1456c469b1571502e5414c8`.
- Full output [eca-fit-feasibility-001.json](eca-fit-feasibility-001.json), SHA256 `3c7ef5c0abde0f907e89ba1e8e37b2c3ba17286e3313cf4680ee9601fa1e7c33`.
- Source method and applicability: [uncertainty-method-review.md](../data/raw/numerical-accuracy-review-001/analysis-workspace/accuracy-goal-001/uncertainty-method-review.md); implementation conventions and official numerical documentation: [eca-fit-feasibility-implementation-notes.md](../data/raw/numerical-accuracy-review-001/analysis-workspace/accuracy-goal-001/eca-fit-feasibility-implementation-notes.md).

Numerical error bound: unresolved/null. Numerical accuracy gate: unresolved. Training gate: blocked.
