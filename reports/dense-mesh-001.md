# Local dense-mesh study 001

Recorded 2026-10-13. **Numerical accuracy has not yet been demonstrated; training is blocked by the user's explicit instruction.** This study measures actual local resolution rather than assuming a density setting creates a finer mesh.

## Reproduction and frozen plans

- `python -m tools.run_dense_mesh_study --output data/raw/dense-mesh-new`: 24 attempts; four selected conditions, 160/200/240 nodes, R=0.2/1.0, fitted-chord interval 0.005–0.02 on both sides.
- `python -m tools.run_dense_mesh_followup --output data/raw/dense-mesh-followup-new`: 13 attempts; eight R=4 cases at 200/240 nodes, four 400-iteration checks at 240 nodes, and one NACA0008 coordinate-resolution check with 161 points per side.

Use fresh directories. All runs use cold initialization, the official XFOIL binary, Mach 0, Ncrit 9, transition limits 1/1, and a 15-second timeout. Base runs use 200 iterations and 81 coordinate points per side. Plans and byte-exact source snapshots precede execution. Saved-polar acceptance is unchanged. Allowing an additional experimental panel-control setting does not relax numerical accuracy criteria.

Selected conditions: NACA0008/Re1M/alpha10, NACA0012/Re500000/alpha−4 and +4, and a NACA2412/Re1M/alpha4 control. The window comes from the NACA0008 transition diagnostic; it is not a verified universal prescription for the other conditions. No NACA6208 result or full-domain numerical claim is inferred from this screen.

Evidence: `data/raw/dense-mesh-001`, `data/raw/dense-mesh-followup-001`, [independent audit](dense-mesh-audit-001.md), [machine-readable report](dense-mesh-001.json). The independent audit driver is preserved in `data/raw/dense-mesh-001/independent_audit.py` with a recorded hash.

## Results and mesh evidence

All 37 target attempts produced accepted saved rows; all 34 automated tests pass. This demonstrates successful execution, not numerical accuracy.

For the symmetric NACA0008 at 240 nodes, the window has 4 upper nodes for R=0.2, 14 for R=1, and 15 for R=4. Arclength spacing across nominal x/c 0.01 is approximately 0.00367, 0.00119 and 0.00113 respectively. R=1 therefore provides measured finer spacing relative to R=0.2. R=4 provides only a small additional local-density change: the panel generator redistributes points globally and its response need not scale with R.

| NACA0008 panel nodes | CD, R=0.2 | CD, R=1 | CD, R=4 |
|---:|---:|---:|---:|
| 160 | 0.02591 | 0.02075 | Not run |
| 200 | 0.02639 | 0.02043 | 0.01968 |
| 240 | 0.02237 | 0.02011 | 0.01958 |

R=1 gives equal successive CD changes of −0.00032 over 160→200→240: an asymptotic plateau is not established. R=4 changes CD by −0.00010 from 200→240, but at 240 the R=1→4 difference remains −0.00053. Two higher-R panel counts cannot establish a discretization error bound.

The fully post-transition upper-surface Hk-drop diagnostic at 240 nodes is 2.130 for R=1 and 3.045 for R=4. The R=4 maximum adjacent velocity change past transition is about 0.174. These remain above the [official XFOIL manual's local-resolution guidance](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt). Its guidance is a warning screen, not a certified accuracy tolerance. The stronger setting shifts the transition and does not uniformly improve local gradients.

![Dense-mesh diagnostics](dense-mesh-001.png)

Curves show saved converged values and sampled surface nodes, not error intervals. X/c and the post-transition classification here apply to the symmetric NACA0008, whose nominal and fitted chord axes coincide. The audit excludes the positive-Ue lower-nose segment when evaluating the geometric upper surface after transition; global gradient maxima are not substituted for post-transition diagnostics.

## Iteration and coordinate checks

All four R=4, 240-node, 200→400-iteration pairs have identical saved CL/CD. This means equality at printed precision only. For NACA0008, 81→161 coordinate points per side gives delta CL=−0.0004 and delta CD=0 at saved precision. The geometry-content hash changes as expected with sampling; the shared coordinate stations match. This does not prove the absence of input or numerical error.

Independent checks cover plans, source/executable hashes, geometry identities, fixed physical settings, actual exported node counts, surface/wake separation, case identifiers, saved-polar metadata, paneling warnings and Mach-0 Cp/Ue consistency within printed rounding. No matched experimental validation was performed in this increment.

## Accuracy gate and remaining work before training

1. Resolve unstable numerical conditions or explicitly justify the supported domain; demonstrate local mesh and solver-setting stability across it.
2. Freeze justified numerical CL/CD error limits and an error-accounting method; none is inferred from these selected cases or manual heuristics.
3. Complete an appropriate reference/experimental benchmark comparison, keeping physical-model and transition uncertainty separate from numerical error.
4. Freeze the reference protocol, then generate, audit and split data by airfoil geometry before training.

The user explicitly prohibited training before demonstrated numerical accuracy. Convergence counts, repeatability, equal saved output and lower drag do not satisfy that gate. Next investigate a mesh strategy with stronger measurable resolution at the moving transition region, or a supported higher-resolution reference solver configuration; retain the unresolved NACA6208 cases from the previous investigation. Production reference settings are not changed by this diagnostic study.
