# Panel-placement investigation 001

Recorded 2026-10-13. The solver pipeline and independent mathematical/export checks work, but the full proposed operating envelope is not yet numerically reliable. **Improved convergence does not establish accurate reference labels.**

## Protocol and reproduction

Run `python -m capstone panel-study --output data/raw/panel-placement-new` in a new directory. Thirteen previously selected conditions run with default spacing and two front-region density redistributions (fitted x/c 0–0.05 and 0–0.15), each at 160 and 240 panel nodes: 78 attempts. R remains 0.2. All use cold initialization, 200 iterations, 81 coordinate points per side, Mach 0, Ncrit 9, transition limits 1/1, and the same 15-second process timeout. Input geometry bytes and physical settings match across comparisons.

The [official XFOIL manual](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt) advises local panel resolution near strong boundary-layer gradients. Its Hk/Ue guidance is a diagnostic rule, not an accuracy bound. The archived PANGEN routine shows that R sets a curvature-attraction value in XT/XB regions. With a fixed total node count, this redistributes density; it does not guarantee finer nose spacing.

Plans, package source snapshots and their hashes precede execution. Raw data: `data/raw/panel-placement-001`. Follow-up reproduction: `python -m tools.run_panel_followup --output data/raw/panel-followup-new`; retained raw data: `data/raw/panel-followup-001`. Both require a fresh directory and the existing official solver. [Machine-readable report](panel-placement-001.json) · [Independent audit](panel-placement-audit-001.md).

## Measured outcomes

| Placement | Accepted at 160 nodes | Accepted at 240 nodes |
|---|---:|---:|
| Default | 10/13 | 4/13 |
| Front 0–0.05 | 11/13 | 12/13 |
| Front 0–0.15 | 10/13 | 12/13 |

Total: 59 accepted saved target rows and 19 nonconverged attempts. Both redistributed layouts recover eight default failures at 240 nodes without losing any default successes. At 160 nodes, each layout also loses one default success. Cases were selected for diagnosis; these counts are not a domain-wide success-rate estimate. All failures remain available and absent from accepted-label exports.

| Same-placement 160→240 comparison | Jointly accepted pairs | Max absolute delta CL | Max absolute delta CD |
|---|---:|---:|---:|
| default | 4 | 0.02010 | 0.00147 |
| front005 | 10 | 0.01100 | 0.02663 |
| front015 | 10 | 0.03350 | 0.00757 |

The paired sets differ because failures differ. Comparing these maxima alone cannot rank numerical accuracy. The front005 layout's largest drag change is NACA6208, Re500000, alpha −4: CD 0.01479 at 160 versus 0.04142 at 240 despite both points converging. The second-largest front005 drag disagreement is NACA6208, Re1M, alpha −4. No result is discarded or preferred because its drag is lower.

## Local resolution and follow-up

For NACA0008, Re1M, alpha 10, the default 240-node solution has a post-transition Hk drop of 13.891→4.321 = 9.570 over nominal x/c 0.00845→0.01066. The corresponding largest post-transition drops remain 9.874 and 12.944 in the two redistributed layouts. This symmetric section has coincident nominal/fitted chord axes, so this localized comparison avoids the cambered-section normalization ambiguity.

Within x/c 0–0.05, the 240-node default has 18 upper and 18 lower nodes, front005 has 17/17, and front015 has 15/15. The tested settings therefore did not improve resolution at this particular nose region. Global Ue jumps can occur near stagnation; they must not be presented as post-transition rule violations. Full node spacing, transition coordinates and control results are in the independent audit.

The bounded follow-up was frozen before its runs: the two largest NACA6208 drag disagreements and a NACA2412/Re1M/alpha4 control, with both redistributed layouts at 180/200/220/240 nodes. It produced 22 successes and two nonconvergences in 24 attempts. For Re500000/front005, CD is 0.04177, 0.04161, 0.04147, 0.04142; the monotone higher-resolution trend suggests the 160-node CD 0.01479 is a coarse-grid outlier. This is an inference, not a validated error estimate. Re1M remains irregular: front005 gives 0.04158, 0.02277, failure, 0.02839; front015 gives failure, 0.04138, 0.02803, 0.04124. The control's follow-up CD ranges are only 0.00002 and 0.00003 across the two layouts. The plots and audit retain gaps for failures. These extra levels test a numerical trend; they do not establish a certified error interval.

![Boundary-layer and panel-count diagnostics](panel-placement-001.png)

Curves show saved converged results only. Missing points break the lines. Hk is dimensionless at Mach 0; CD is dimensionless. Lines connect sampled settings for inspection and are not uncertainty bands or interpolation guarantees.

## Verification, error accounting and next action

- 33 automated tests pass. Tests cover panel commands and configuration validation, flow direction/signs, wake exclusion via CPWR surface counts/coordinates, supported dump formats, finite values, and separation of diagnostic export failures from target-label acceptance.
- Independent checks verify geometry/settings/identifiers and byte-exact source snapshots. Pressure and velocity obey the Mach-0 relation Cp = 1 − (Ue/Vinf)^2 within printed-rounding envelopes for all checked finite exports. This verifies export consistency, not physical accuracy.
- Raw unconverged dumps are retained for diagnosis and are not aerodynamic solutions. Failed or missing uncertainty remains unknown, never zero.
- Saved polar resolution remains CL 0.0001, CD 0.00001, alpha 0.001 degrees; DUMP velocity/coordinates are printed to five decimals and Hk to three. These serialization limits are distinct from discretization error.
- Initialization, panel placement and count have measured sensitivity. Physical-model/transition uncertainty and matched experimental agreement remain unresolved. No surrogate or optimizer accuracy has been measured.

G1 remains partial. Keep the default production settings unchanged. Next test actual denser spacing around the observed transition region (verify the resulting mesh), continue examining the NACA6208 drag variability, and obtain matching experimental evidence before freezing scope, reference settings or bulk-data acceptance. Do not promote a converged result into an accuracy claim.
