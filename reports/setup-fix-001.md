# Confirmed headless plotting setup correction — 001

Recorded 2026-10-16. **Setup defect corrected; numerical accuracy remains unresolved and training is blocked.**

## Direct confirmation

With output disabled, I_DEV=0, LGW_GEN=false, LPS_GEN=false, GX_SIZ=GY_SIZ=1 and G_SCALE=0 were directly printed immediately before the division. X_PAGE/X_WIND=11 and Y_PAGE/Y_WIND=8.5 were already finite. The separate observation run then trapped. PLOPEN skips gw_init when graphics are disabled; GETWINSIZE nevertheless divided the pixel dimensions by that unset scale.

## Minimal source correction

The exact-source guarded patch changes only GETWINSIZE in plotlib/plt_base.f: when LGW_GEN is false, it returns the page dimensions already initialized by PLOPEN. The active-graphics pixel/scale expressions remain intact. No denominator is invented, warning suppressed, aerodynamic equation changed, or acceptance tolerance relaxed.

The patch is selected by `--headless-plot-fix` and its source/driver hashes are recorded before compilation. Existing frozen builds and study pins remain preserved for reproduction. The production package/executable is unchanged.

## Regression and build evidence

The compiled regression uses the actual archived plotting routines. Before the fix it stops with SIGFPE (return 3). After the fix it returns 0 and checks disabled landscape 11×8.5, disabled portrait 8.5×11, PostScript-only 11×8.5, and a controlled initialized graphical state: 96/8=12, 64/8=8. Those values are exactly representable; the checks require equality, without a fitted tolerance. A real graphical display was not exercised by this headless build.

Two corrected ordinary builds are byte-identical. All 125 source hashes are checked: only plotlib/plt_base.f differs from A002. The pinned 972 toolchain hashes, source archive, resolution/diagnostic patches, REAL64/DOUBLE64 precision, bounds checks, capacities and ordinary numerical flags remain matched.

| Build | Executable SHA256 |
|---|---|
| setup-dp-a-001 | `95be5ecad18cc99e92977ee0f024cd4776b77f74a840adc0579635030e8d2efc` |
| setup-dp-b-001 | `95be5ecad18cc99e92977ee0f024cd4776b77f74a840adc0579635030e8d2efc` |
| setup-trap-001 | `bcec217878d342f9202c9b879405dcc53bfa447e4b939a9af9f40fc6fc3d13ab` |

The separate trap build adds only -g/-ffpe-trap=zero. Its setup-only and exact previous 292-byte cold no-DUMP representative both return 0 without timeout or arithmetic flags. The representative preserves polar, current DXPR, surface and pressure bytes exactly. These checks retain the 120-second watchdog.

## Additive matching procedures

5/7 additive matching procedures have accepted targets; 5 accepted procedures preserve the core saved aerodynamic files byte for byte. Unresolved originally saved-target comparisons: [4]. The seventh selected procedure is the previously nonconverged NACA6208/N1600 cold failure control. Cell 0004 stopped at seed alpha 7° after the 120-second cap: its 16 logged iterations match the original prefix, which previously finished at iteration 17. Its target remains unattempted; the timing cause is unmeasured.

| Original cell | Procedure | Original state | Corrected state | Core files + target DXPR identical | New IEEE flags |
|---|---|---|---|---|---|
| 0002 | 0008, Re1e+06, alpha10, N1600, cold, VACC0 | invalid | saved_target | yes | none |
| 0004 | 0008, Re1e+06, alpha10, N1600, angle_continuation, VACC0 | invalid | not_attempted | unavailable | none |
| 0006 | 6208, Re500000, alpha-4, N800, cold, VACC0 | invalid | saved_target | yes | none |
| 0007 | 6208, Re500000, alpha-4, N800, angle_continuation, VACC0.01 | invalid | saved_target | yes | none |
| 0013 | 2412, Re1e+06, alpha4, N1600, cold, VACC0.01 | invalid | saved_target | yes | none |
| 0015 | 2412, Re1e+06, alpha4, N1600, angle_continuation, VACC0.01 | invalid | saved_target | yes | none |
| 0009 | 6208, Re500000, alpha-4, N1600, cold, VACC0.01 | nonconverged | nonconverged | unavailable | none |

Each matching run reuses the original planned procedure and unchanged per-ALFA watchdog/acceptance rules. Actual sent streams, stopped seeds, residual histories and failures remain retained. Elapsed times include unbuffered I/O and polling; no speed comparison is claimed. Missing comparisons remain unavailable.

For incomplete procedures, the independent check records the matching observed iteration-history prefix and the actual final logged iteration. A time-capped seed leaves its target unattempted. Matching prefixes do not supply the missing target or prove why wall-clock timing differed; the original 120-second limit is preserved without a recovery retry.

All 109 software tests pass. The independent standard-library evidence check performs 395 checks with zero integrity/comparison issues. It recomputes file hashes and comparisons without importing project parsers. It is an integrity/noninterference check, not an aerodynamic error bound.

## Limits and next work

This confirms the plotting/setup fault and its correction for the observed and checked paths. It does not establish lift/drag error bounds, physical validity, unique nonlinear branches or full-domain stability. The original 16-cell study remains unchanged with zero accepted targets; these are separate additive checks. Legacy DUMP Hk remains excluded because its source uses an unassigned HSTINV. Numerical accuracy remains unresolved; training, bulk labels and surrogate optimization stay blocked.

Next repeat the full controlled stability comparison with the corrected, explicitly identified build, then establish stable surface/wake refinement families, coordinate/spline and iteration sensitivity, and justified per-case numerical intervals. NACA6208/Re1M/alpha-4 and the declared full domain still need verification. Freeze supported scope and numerical criteria before an acceptance campaign. CL 0.005/CD 0.00010 remain proposed budgets. Keep physical validation separate.

## Graphify and workflow

Ponytail and Karpathy guided the minimal correction; applicable agent-skills supplied planning, systematic debugging, TDD, build/test review and documentation. Graphify Python structural coverage was refreshed for 42 files: 495 nodes and 1,413 edges. Document semantic coverage remains stale and .needs_update is retained. The raw extraction reports 401 dangling endpoint references and 17 collapsed relation pairs; these map limitations remain visible in health.json and the graph report. The structural extraction used no semantic LLM calls; total host-session token use was not measured.

Raw evidence: `data/raw/setup-fix-001`; corrected builds: `tools/xfoil/source-builds/setup-dp-a-001`, `setup-dp-b-001`, and separate `setup-trap-001`. The plan and task checklist are in `tasks/plan.md` and `tasks/todo.md`. Windows sandbox/test and Graphify process-pool retry logs are retained alongside their successful checks.
