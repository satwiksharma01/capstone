# Higher-resolution numerical investigation 001

Reviewed 2026-10-15; experiments began 2026-10-13 and continued 2026-10-15. **Numerical accuracy remains unresolved. Training is blocked.**

The official executable supports more surface nodes than the previous project limit of 240. A six-request inviscid capacity probe verified exact exported counts at 240, 280, 320, 400 and 494; a request for 500 was explicitly clamped to 494. Protocol 8 permits integer requests from 80 to 494. Default commands and physical settings are unchanged. This capacity check does not test viscous accuracy or boundary-layer capacity.

## Frozen experiments and reproduction

`python -m tools.run_high_resolution_study --output data/raw/high-resolution-new` runs 20 targets: NACA0008/Re1M/alpha10, NACA6208/Re0.5M and Re1M/alpha-4, and NACA2412/Re1M/alpha4, each at N=240/272/320/400/480. All use R=1, the same fitted-chord window 0.005–0.02 on both sides, cold initialization, 200 iterations, 81 geometry points per side and a 15-second timeout.

`python -m tools.run_high_resolution_followup --output data/raw/high-resolution-followup-new` runs ten separate targets: iteration and geometry-sampling checks on the four conditions, then two warm NACA6208 attempts at N480. It uses N480 for 0008/2412 and N400 for 6208 sensitivity checks, the highest converged base levels. Every follow-up uses a 30-second timeout, which changes configuration identity as well as the named sensitivity setting.

Use fresh directories. Plans, source snapshots and executable/source hashes precede execution. Mach 0, Ncrit 9, forced-transition limits 1/1 and saved-polar acceptance are unchanged. All failures and null coefficients remain in attempts; only accepted target rows enter diagnostic label files. These files are not a released training dataset.

Evidence: `data/raw/capacity-probe-001`, `data/raw/high-resolution-001`, `data/raw/high-resolution-followup-001`; [independent audit](high-resolution-audit-001.md) and [machine-readable audit](high-resolution-audit-001.json). The independent driver is preserved in `data/raw/high-resolution-001/independent_audit.py`.

## Results

The base study accepted 15/20 targets, with three nonconvergences and two timeouts. The follow-up accepted 8/10, with one nonconvergence and one timeout. Across both: **23/30 accepted**, four nonconvergences and three timeouts. All 35 automated tests pass; separate driver boundary checks verify frozen parameters, provenance, failure streaming and fresh-directory guards. The new panel-limit regression failed before implementation and caught an intentionally weakened 495-node guard.

| Case | CD at N240 | N272 | N320 | N400 | N480 |
|---|---:|---:|---:|---:|---:|
| 0008 / Re1M / alpha10 | 0.02011 | 0.02040 | 0.02000 | 0.02004 | 0.02005 |
| 6208 / Re0.5M / alpha-4 | 0.04155 | Nonconverged | 0.04160 | 0.04156 | Timeout |
| 6208 / Re1M / alpha-4 | Nonconverged | 0.04032 | Nonconverged | 0.04060 | Timeout |
| 2412 / Re1M / alpha4 | 0.00701 | 0.00702 | 0.00703 | 0.00702 | 0.00703 |

The final 0008 drag change is 0.00001, equal to the two-output rounding envelope. The N320/400/480 refinement ratios are unequal, and neither this small change nor three points establishes an asymptotic error estimate. No constant-r Richardson/GCI calculation is applied to this sequence.

![Higher-resolution diagnostic samples](high-resolution-001.png)

The figure uses base-study saved points, not uncertainty intervals. Failures are marked in the plot margin and have no assigned coefficient. Local post-transition diagnostics apply only to symmetric 0008; fitted and nominal chord axes differ for cambered 6208.

## Actual mesh and wake limitations

For 0008, upper-surface nodes within the selected window increase from 14 to 29, and the arclength bracket around nominal x/c=0.01 decreases from 0.00119 to 0.00059. Refinement is measured, not assumed from R or N.

At N480, the largest fully post-transition upper Hk drop is 2.751, near x/c 0.00915–0.00966; the largest adjacent Ue/Vinf change is 0.10031. Both remain above the [XFOIL manual's local-resolution guidance](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt). The manual's guidance is a warning screen, not a certified coefficient tolerance. The Hk maximum is not uniformly reduced by increasing N.

The official source has IQX=500, IWX=36 and IVX=336 (`XFOIL.INC:23–27`). PPAR clamps N to IQX-6 (`xfoil.f:2221–2224`). Wake generation requests N/8+2 points, capped by IWX (`xpanel.f:1267–1273`). Actual wake counts are 32 at N240 and 36 at N272/320/400/480. N>=280 exceeds the uncapped count; the tested N320/400/480 emit the expected wake-cap warning. Fixed wake count does not freeze wake coordinates or establish wake independence. No panel-generation failure, surface clamp or boundary-layer overflow appears in the viscous studies. Source archive and executable hashes are checked in the audit.

## Follow-up sensitivity

All four 200-to-400 iteration pairs have identical saved CL/CD. This establishes equality at printed precision only. Geometry sampling 81-to-161 points per side gives:

| Case and N | Delta CL | Delta CD | State |
|---|---:|---:|---|
| 0008 / Re1M / alpha10 / N480 | -0.0004 | +0.00003 | Both converged |
| 2412 / Re1M / alpha4 / N480 | -0.0001 | 0 | Both converged |
| 6208 / Re0.5M / alpha-4 / N400 | +0.0003 | -0.00006 | Both converged |
| 6208 / Re1M / alpha-4 / N400 | Unknown | Unknown | Refined geometry nonconverged |

Shared coordinate stations match exactly; each changed geometry sampling has a distinct content hash. Observed differences are sensitivities, not total uncertainty bounds.

Warm 6208/Re0.5M/N480 converges at CL=0.1436, CD=0.04160 with all four seeds saved. The earlier cold timeout remains preserved. Warm Re1M/N480 times out; its polar independently contains only seeds 0 and -1. `initialization_complete=null` means coverage was not evaluated by the timed-out runner, not that no seeds converged. Initialization and timeout changed together, so this is not a controlled attribution of recovery to one setting.

## Independent checks and error ledger

The independent stdlib reader performs 1,929 checks without importing project code or running the solver. It verifies plans, source/executable and geometry hashes, identities, settings, saved-polar metadata, failures, actual surface/wake counts, export coordinates and warnings. Twenty-six readable matched exports contain 9,568 surface nodes with zero Mach-0 Cp/Ue rounding-envelope violations. Failed-solution exports remain diagnostics; they do not validate physical flow. One failed Re1M/6208 dump has concatenated numeric fields; timeout exports are absent.

| Component | Measured evidence | Remaining uncertainty |
|---|---|---|
| Equations and geometry conventions | Earlier independent geometry values; unchanged physical inputs; exact shared sampling stations | Spline/input effect remains case-dependent; one refined input fails |
| Surface discretization | Actual spacing improves; selected CD differences shrink | Local gradients remain large; 6208 branches fail; no defensible bound |
| Wake discretization | Actual 32/36 counts and cap warnings verified | Wake independence unresolved |
| Iterative sensitivity | Four successful pairs match saved CL/CD | Failed cases and residual interpretation remain unresolved |
| Saved rounding | Half steps CL=0.00005, CD=0.000005; difference envelopes twice these | Equality is not zero total error |
| Physical model and experiment | Primary comparison sources identified separately | No matched physical validation performed |
| Surrogate generalization | No model trained | Training prohibited until the numerical gate is satisfied |

## Accuracy proposal and next gate

[Provisional numerical criteria](numerical-accuracy-proposal.md) propose total per-case budgets of 0.005 CL and 0.00010 CD. These are engineering allocations supported by benchmark context and draft model targets; they are not demonstrated bounds, frozen aircraft requirements or permission to train. Missing input, mesh/wake, iterative or rounding uncertainty cannot be treated as zero. The independent review corrected the extrapolation prerequisites, including positive observed order and resolved differences.

The [six-case narrower-window diagnostic](transition-window-001.md) also converged, but does not clear the local-resolution warnings. At N480 its R1/R4 results still have Hk drops 2.355/2.184 and velocity steps 0.09923/0.09846. Treat every R/window combination as a different family. Across these three studies, 29/36 targets are accepted and all seven failures remain preserved.

Next investigate a reproducible source build with independently verified surface and wake capacity, then assess wake sensitivity and stable supported-domain behavior. Do not blindly enable the source's larger-array example: its wake allocation can still cap the intended higher surface counts. The unresolved 6208 behavior, numerical interval method and matched reference comparison remain required work. Numerical verification and physical validation remain separate claims. The generated Graphify map was queried but still predates the latest studies and is marked for refresh.
