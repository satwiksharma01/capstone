# Capstone handoff — confirmed headless setup correction

Updated 2026-10-16. Code: E:\my projects\capstone. Obsidian: D:\obsidian\capstone. Read AGENTS.md, reports/setup-fix-001.md and tasks/plan.md. ChatGPT sources/ is read-only.

**Numerical accuracy remains unresolved. No training, bulk labels or surrogate optimization.** The user stays in this chat until accuracy is demonstrated. Proposed CL 0.005/CD 0.00010 budgets are not established bounds. Physical validation is separate.

## Confirmed cause and correction

With output disabled, I_DEV=0, LGW_GEN=false, LPS_GEN=false, GX_SIZ=GY_SIZ=1 and G_SCALE=0 were directly printed immediately before the division. X_PAGE/X_WIND=11 and Y_PAGE/Y_WIND=8.5 were already finite. The separate observation run then trapped. PLOPEN skips gw_init when graphics are disabled; GETWINSIZE nevertheless divided the pixel dimensions by that unset scale.

The exact-source guarded patch changes only GETWINSIZE in plotlib/plt_base.f: when LGW_GEN is false, it returns the page dimensions already initialized by PLOPEN. The active-graphics pixel/scale expressions remain intact. No denominator is invented, warning suppressed, aerodynamic equation changed, or acceptance tolerance relaxed.

The explicit --headless-plot-fix option records exact source/driver hashes in the build manifest. Corrected ordinary research builds setup-dp-a-001 and setup-dp-b-001 are byte-identical: 95be5ecad18cc99e92977ee0f024cd4776b77f74a840adc0579635030e8d2efc. Separate zero-trap build setup-trap-001: bcec217878d342f9202c9b879405dcc53bfa447e4b939a9af9f40fc6fc3d13ab. Same pinned source/toolchain, REAL64/DOUBLE64, bounds, capacities1600surface/512wake. Production package/executable unchanged; old studies retain their original pins. Do not silently repoint or reclassify them.

## Verification evidence

Compiled regression: RED traps at original division; GREEN checks disabled landscape, portrait, PostScript-only and controlled initialized graphical state. Real graphical hardware was not exercised. Corrected trap setup and the exact previous 292-byte cold no-DUMP representative return 0 with no warning, preserving saved polar/current DXPR/surface/pressure bytes.

5/7 additive matching procedures have accepted targets; 5 accepted procedures preserve the core saved aerodynamic files byte for byte. Unresolved originally saved-target comparisons: [4]. The seventh selected procedure is the previously nonconverged NACA6208/N1600 cold failure control. Cell 0004 stopped at seed alpha 7° after the 120-second cap: its 16 logged iterations match the original prefix, which previously finished at iteration 17. Its target remains unattempted; the timing cause is unmeasured. Per-call watchdogs and acceptance rules are unchanged. All 109 tests pass; independent stdlib check 395 checks/0 issues. Retained evidence data/raw/setup-fix-001, reports/setup-fix-001.md/json. Original stability-study-001 still 0/16 accepted; its six saved target calls rejected by exit flags remain unchanged.

This confirms the plotting/setup fault and its correction for the observed and checked paths. It does not establish lift/drag error bounds, physical validity, unique nonlinear branches or full-domain stability. The original 16-cell study remains unchanged with zero accepted targets; these are separate additive checks. Legacy DUMP Hk remains excluded because its source uses an unassigned HSTINV. Numerical accuracy remains unresolved; training, bulk labels and surrogate optimization stay blocked.

## Next work

Next repeat the full controlled stability comparison with the corrected, explicitly identified build, then establish stable surface/wake refinement families, coordinate/spline and iteration sensitivity, and justified per-case numerical intervals. NACA6208/Re1M/alpha-4 and the declared full domain still need verification. Freeze supported scope and numerical criteria before an acceptance campaign. CL 0.005/CD 0.00010 remain proposed budgets. Keep physical validation separate.

Use corrected research build explicitly in a separately frozen full stability campaign. Inspect procedure-dependent coefficients and post-transition resolution, then mesh/geometry/iteration uncertainty. Never infer zero error from small or tied printed changes. Existing diagnostic schema1 uses current Mach0 primitives; legacy DUMP Hk cannot support accuracy claims.

## Workflow

Ponytail and user Karpathy guidelines; relevant agent-skills planning/debugging/TDD/Git/review/docs. Graphify Python structure refreshed: 42 files, 495 nodes, 1,413 edges; document semantics still stale. Raw map diagnostics: 401 dangling endpoint references/17 collapsed relation pairs are navigation limits. Full logs and all failed probes retained; avoid unchanged numerical reruns. No push.

Implementation checkpoint `3fb352e`; documentation checkpoint is recorded in Obsidian. No push.
