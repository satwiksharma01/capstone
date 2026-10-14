# Narrower transition-window diagnostic 001

Recorded 2026-10-15. **Numerical accuracy remains unresolved; training is blocked.**

The earlier audit located the largest NACA0008 post-transition gradients near x/c 0.009–0.010 and recovery around 0.011–0.014. This bounded diagnostic tests whether concentrating the existing surface capacity there is enough before changing the solver build. It is an exploratory family selected from prior diagnostic evidence, not a preregistered acceptance test.

## Frozen plan and reproduction

`python -m tools.run_transition_window_study --output data/raw/transition-window-new` runs six NACA0008/Re1M/alpha10 targets: N320/400/480 crossed with R1/4, window 0.006–0.014 on **both sides**, cold initialization, 200 iterations, 81 geometry points per side and a 30-second timeout. Mach 0, Ncrit 9 and transition limits 1/1 remain fixed. Plans, source snapshots and manifest hashes precede execution. Use a fresh directory.

Raw evidence: `data/raw/transition-window-001`; [independent audit](transition-window-audit-001.md), [machine-readable audit](transition-window-audit-001.json). The independent stdlib driver is preserved as `data/raw/transition-window-001/independent_audit.py`. Saved-polar convergence remains distinct from an accuracy pass.

## Results

| Surface nodes | CL, R1 | CD, R1 | CL, R4 | CD, R4 |
|---:|---:|---:|---:|---:|
| 320 | 1.0474 | 0.02022 | 1.0498 | 0.01983 |
| 400 | 1.0486 | 0.02003 | 1.0497 | 0.01989 |
| 480 | 1.0487 | 0.01996 | 1.0496 | 0.01978 |

All six targets converge; all pressure/BL surface counts match the request, and actual wake count is 36. Cp/Ue exports are consistent within printed rounding. No result is promoted as a more accurate physical solution merely because drag is lower.

At N480, the original R1 window's printed arclength bracket near x/c 0.01 was 0.00059. The new R1 bracket is approximately 0.00057, and R4 about 0.00055. The 0.00002 R1 difference is at the conservative difference-rounding envelope, so its improvement is not resolved beyond that envelope. R4 changes the density control as well as the window.

| N480 diagnostic | New R1 | New R4 |
|---|---:|---:|
| Maximum fully post-transition upper Hk drop | 2.355 | 2.184 |
| Maximum adjacent post-transition Ue/Vinf change | 0.09923 | 0.09846 |

These remain above the [official manual's diagnostic guidance](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt), approximately 1 for Hk drop and 0.05 for velocity change. The guidance is not a certified coefficient error limit. Transition-adjacent pairs whose classification is ambiguous under printed rounding are recorded separately, not silently removed from the evidence. Whole-surface gradients near stagnation are kept separate from post-transition checks. At N480, the largest positive-Ue-side nose step grows to 0.33093 under narrowed R4 versus 0.15205 under narrowed R1; this is a redistribution diagnostic, not a post-transition rule violation.

Comparing **R1 with R1**, changing the window gives delta CD +0.00022, -0.00001 and -0.00009 at N320/400/480. The base timeout was 15 seconds; this study uses 30, so configuration identities differ. R4 versus the original R1 changes both window and density control and cannot isolate a window effect. The R4 drag sequence is oscillatory. No Richardson/GCI estimate or universal mesh prescription is inferred.

## Consequence for the accuracy gate

Further arbitrary window tuning is not justified by this screen. Investigate a reproducible source build and independently checked wake/surface limits next. Wake independence, input/spline error and NACA6208 stability remain unresolved in the [higher-resolution study](high-resolution-001.md). Before selecting higher capacity, size the source wake allocation for the planned maximum N using its N/8+2 request rule; the commented IQX1000/IWX72 example still caps the wake at sufficiently large N. Verify actual binary exports and warnings after any build.

The [0.005 CL / 0.00010 CD proposal](numerical-accuracy-proposal.md) is a total numerical research budget, not a demonstrated bound. The full supported-domain gate and physical validation remain incomplete. No training has begun.
