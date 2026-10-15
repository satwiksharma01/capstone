# Capstone handoff — reproducible solver build milestone

Updated 2026-10-15. Project: **AI-Based Real-Time Aerodynamic Prediction and Optimization of Airfoils Using Surrogate Modeling**.

## Start here

Code: `E:\my projects\capstone`; Obsidian: `D:\obsidian\capstone`. Read project `AGENTS.md`, `reports/solver-build-001.md`, and Obsidian `4 progress/capstone status.md`. The source mirror under the ChatGPT workspace `sources/` stays read-only.

The reproducible source-build/control milestone is complete. **Numerical accuracy remains unresolved. Do not train, release bulk training labels, or start surrogate optimization.** Convergence, repeatability, a lower drag value and identical executable bytes do not establish aerodynamic accuracy.

## Current verified build

- Final research executable: `tools/xfoil/source-builds/controlled-dp-a-003/xfoil.exe`; repeat `controlled-dp-b-003` is byte-identical.
- SHA256: `9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`.
- Precision probe: REAL64 / DOUBLE PRECISION64; bounds checks enabled.
- Capacity: 1600 surface points and explicit `OPER WN 3..512`; `WN 0` is automatic. Wake length stays at default one chord.
- Build tool: `python -m tools.build_xfoil`; pinned portable compiler at `tools/xfoil/build-toolchain/extract/w64devkit`. Exact archive URLs/hashes are in `tools/SOURCES.md`. No global install or PATH change.
- Default production solver/API remains the official executable with its existing 494-point bound. The experimental research runner sends source-build commands directly; it creates no training-label file.

## Completed evidence

44 automated tests pass. Final validation combines unchanged baseline evidence with corrected controlled tests: 29 saved targets, 12 malformed WN rejections, one unsupported old command. There are 42 logical targets and 68 actual initial/follow-up attempts; failures were retained.

Raw: `data/raw/solver-build-verification-001`, `solver-build-verification-002`, and final geometry capacity `source-build-capacity-004`. Final builds/manifests are under `tools/xfoil/source-builds`. Independent evidence: `reports/solver-build-audit-002.md/json`.

Earlier controlled001/002 candidates are rejected. Bounds checking exposed PANPLT S(0), then CPDISP's surface-only dummy extent for wake arrays. Final source guards both, expands reached spline/LU workspaces, moves BL bounds checks before writes, and removes unsafe enlarged scratch aliases. Wake changes preserve valid surface influence state while resetting wake/BL state. Do not remove these fixes or disable bounds checking to pass a case. Original and modified sources, compiler logs and patch provenance are retained.

## Next work: numerical accuracy

1. Design a fixed family that varies surface resolution and wake resolution separately; measure actual spacing, wake endpoint and post-transition gradients.
2. Assess coordinate/spline and iteration sensitivity separately. Keep geometry, Mach0, Ncrit9, transition limits1/1 and coefficient conventions matched.
3. Revisit NACA6208/Re0.5M and Re1M/alpha-4 instability. The new build has not resolved the full supported domain.
4. Justify per-case numerical intervals and freeze criteria/scope before accepting reference data. Proposed total budgets CL0.005/CD0.00010 remain proposals; see `reports/numerical-accuracy-proposal.md`.
5. Keep physical-model/experimental uncertainty separate. Missing uncertainty is unknown, never zero. No matched physical validation has been completed.

Selected new 0008/Re1M/alpha10 CD at surface800/1200/1600, wake128: .01999/.01995/.01991. Equal changes do not demonstrate a plateau or a valid extrapolation. Stock/new compiler outputs differ slightly; reported comparisons are sensitivities, not total error bounds.

## Working preferences

Use Ponytail, Karpathy guidelines, relevant agent skills and Graphify. Read only relevant code; retain full logs but show them only for failures; do not repeat unchanged checks; keep updates brief. Ask the user to change chats at completed milestones and maintain this handoff. Graphify was queried, but the generated map remains stale and marked for refresh. No push or publication is authorized.
