# Fixed-surface wake refinement 001

Recorded 2026-10-17. **The WN512 whole procedure converges and passes 16,168 independent checks with 0 issues. The terminal wake anomaly disappears in this comparison; numerical accuracy remains unresolved and training stays blocked.**

Only WN256 → WN512 changes relative to the accepted NACA6208/Re500000/alpha−4/N1600/R2 control. Frozen decimal geometry, actual surface nodes, fitted chord, cold initialization, VACC0, Mach0, Ncrit9, XTR1/1, ITER200 and the 1800-second ALFA limit match. Actual first normalized wake spacing is exactly equal, 0.0008225100791088647. Wake direction and flow can respond to the changed discretization; identical surface nodes do not imply identical complete flow-dependent wake geometry.

| Wake nodes | CL | CD | Endpoint Ue/Qinf | Endpoint theta | Iterations |
|---:|---:|---:|---:|---:|---:|
| 256 | 0.1442806754 | 0.0408835512 | 1.477996808 | 0.006290564 | 99 |
| 512 | 0.1442735006 | 0.0415021724 | 0.992780994 | 0.021214517 | 112 |

The new procedure completes in about 1202 seconds, with last logged RMS 6.187e-7. Reported drag changes by +0.0006186211534, exceeding the proposed total CD budget of 0.00010. That difference is a sensitivity, not an error bound. The endpoint speed returns from 1.4780 to 0.992781 times freestream and momentum thickness no longer collapses there. This associates the earlier anomaly with the wake discretization response; it does not prove a particular source defect, a unique nonlinear branch or physical validity.

The audit independently reconstructs complete outcomes, current diagnostic validity, effective settings, all artifact/control/script/geometry/build/source identities, pressure forces, wall friction and terminal Squire–Young drag. New CD agreement residual is zero in binary64; CDF residual is 3.47e-18. These arithmetic checks have selected justified comparison tolerances and are not coefficient-error intervals. Current printed fields and untouched source equations are checked separately.

Frozen stations at s/c = 0, 0.01, 0.05, 0.1, 0.5, 0.9 and 1 use arclength from the first wake node and the operative fitted chord. Ue/Qinf, displacement thickness and momentum thickness are interpolated only within original adjacent brackets; bracket IDs, spacing and weights are retained. Uncovered stations remain unavailable. The drag relation is evaluated after primitive interpolation. Reported endpoint CD remains the label; no downstream sample replaces it and no interpolation bound is claimed.

A source-pinned check of the terminal Mach0, zero-wall-friction wake momentum relation uses full displacement-shape ratio. Two analytic constant-shape controls pass: doubling speed with H=2 requires theta to fall by 16; the deliberately wrong factor 8 leaves ln(2). The large terminal accelerations in the earlier R2/R8 solutions satisfy this selected momentum relation to about 1.2e-10/1.7e-11, so the thickness collapse is consistent with that equation rather than evidence of an index error. The WN512 terminal residual is 1.81e-15. This is a selected consistency check, not a global residual or error bound.

The independent audit workspace, raw per-call exports, frozen inputs and source/build manifests are retained in data/raw/wake-tail-001. For reproduction, copy the archived audit workspace to a fresh directory, remove only the copied accuracy-goal-001/wake-tail-independent-audit.json result, and run the adjacent audit_wake_tail_study.py. The auditor writes that exact fresh result path and rejects an existing one. It reads the immutable studies and current pinned build/source at the documented E: project location. Controls in density-stability-001 and stable-refinement-001 remain immutable dependencies. The fresh archived-workspace reproduction also passes 16,168 checks with 0 issues; its log and result are retained separately. The full proposed scope, Re1M instability, concentrated surface feature, scalar-h suitability, iteration/input/roundoff/conditioning and numerical intervals remain open. A separately reviewed five-level joint surface/wake study is running, with Re1M tested separately and a finer 1450/464 confirmation held unrun until an interval protocol is reviewed and frozen.

![Wake response with the same surface](wake-tail-001.png)
