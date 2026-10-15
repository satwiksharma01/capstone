# Reproducible XFOIL source build and resolution controls

Completed 2026-10-15. **This build/control milestone is complete; numerical accuracy remains unresolved and training is blocked.**

## Result

The final research executable supports 1,600 surface nodes and an explicit wake count from 3 to 512. Two clean builds produce identical bytes:

`9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`

Both builds use 64-bit REAL and DOUBLE PRECISION, verified by a compiled precision probe, and retain runtime array-bounds checking. The binary imports only Windows KERNEL32.dll and msvcrt.dll. The official executable and production Python solver defaults remain unchanged. The new build is an experimental reference candidate, not an accuracy-certified replacement.

Final executable: `tools/xfoil/source-builds/controlled-dp-a-003/xfoil.exe`; independent repeat: `controlled-dp-b-003`. Each directory retains extracted sources, commands, hashes, compiler output, precision probe and a build manifest.

## Reproduction

From the project root, with the pinned portable toolchain already extracted:

```powershell
C:\Python313\python.exe -m tools.build_xfoil --toolchain tools/xfoil/build-toolchain/extract/w64devkit --precision double --resolution-controls --bounds-check --output tools/xfoil/source-builds/reproduce-new
```

Use a fresh output directory. To reproduce unchanged-capacity baselines, omit `--resolution-controls` and select `--precision single` or `double`. All baseline numerical Fortran sources remain byte-identical to the pinned archive. Graphics use the same Fortran plotting library with a headless GWX boundary; requested graphical operations abort explicitly. Optional TS-frequency plotting is replaced by the archive's own `frplot0.f` stub.

`tools/run_solver_build_verification.py` defines the fixed 42-target experiment. The initial run is preserved at `data/raw/solver-build-verification-001`. After repairing the discovered plotting interface, only the 26 controlled targets were repeated:

```powershell
C:\Python313\python.exe -m tools.run_solver_build_verification --controlled-only --output data/raw/solver-build-verification-new
```

The current fixed plan selects final candidate003. It records every attempt and creates **no training-label file**. Reusing the unchanged baseline evidence avoids repeating the original 15 successful baseline solves and one unsupported-command test. All raw failed candidates and intermediate probes remain preserved.

## Provenance and precision

Source: the archived official XFOIL 6.99 distribution, SHA256 `940bdb5be4d0345a5062cfb430c90d1d9411f4db00ca283a48e5a1de940d08c7`.

Compiler: portable w64devkit 2.8.0, GNU Fortran 16.1.0, x86_64-w64-mingw32. Compiler download SHA256: `6252bf34fe2231a55ac7f03d482b36d2c7c58697990551bba508102cfb3f342e`. No global compiler installation or PATH change was made. See [tool provenance](../tools/SOURCES.md).

Fortran flags: `-O2 -std=legacy -ffp-contract=off`, plus `-fdefault-real-8 -fdefault-double-8` for double precision and `-fcheck=bounds` for controlled builds. The paired precision flags prevent unintended promotion of DOUBLE PRECISION to 128 bits. All Fortran units, including plotting code, use the same precision flags. [GNU precision options](https://gcc.gnu.org/onlinedocs/gfortran/Fortran-Dialect-Options.html).

The build uses static linking, `-Wl,--no-insert-timestamp`, consistent relative source paths, a fixed child locale and source-date epoch, and cleared compiler search overrides. Manifests record ordered commands, compiler queries, selected compiler/runtime hashes, original and patched source hashes, headless backend, precision probe and executable identity. The byte comparison establishes repeatability for this pinned environment; it does not establish cross-compiler or cross-machine numerical equivalence. [GNU linker options](https://sourceware.org/binutils/docs/ld/Options.html).

Six legacy rank warnings remain visible in compiler logs. They concern geometry-edit input and plotting interfaces outside the selected batch path; graphical/edit workflows are not validated by this milestone. Warnings were not hidden.

## Controls and bounded storage changes

| Property | Archived source | Final controlled build |
|---|---:|---:|
| Surface-array IQX | 500 | 1606 |
| PPAR maximum surface count | 494 | 1600 |
| Wake capacity IWX | 36 | 512 |
| Boundary-layer extent IVX | 336 | 2118 |
| SPLINE/SPLIND scratch extent | 1000 | 3212 |
| LUDCMP scratch extent | 1000 | 1606 |

In OPER, `WN 0` preserves the automatic `N/8+2` rule, capped at IWX; `WN 3` through `WN 512` request an exact wake count. Invalid, malformed and over-capacity explicit requests terminate clearly. Above N279, the enlarged automatic wake differs from the stock cap, so matched comparisons at N480 explicitly hold the controlled wake at 36. Wake length stays at its default one chord; changing the legacy WAK command within a process is outside this validated workflow.

The reviewed patch changes eight files. It moves the boundary-layer bounds check before pointer writes, removes UPDATE scratch aliases that would overlap VA/VB at the enlarged extent, and raises reached spline/LU scratch capacities without changing their equations or loop order. Wake-count changes invalidate wake geometry, wake influence and BL state while preserving the still-valid surface influence matrix. Current input-coordinate limits remain unchanged; capacity declarations do not establish support for arbitrary geometry-edit paths.

## Failures found and corrected

The first byte-reproducible candidate failed bounds checking during panel setup: PANPLT accessed S(0) in a logical AND expression. An explicit nested `I>1` guard repairs that access without relying on short-circuit evaluation.

The next candidate passed geometry checks but failed during viscous plotting: CPDISP's dummy coordinate arrays were declared with the surface-only extent while the routine also plotted wake points. Its sole caller now supplies N+NW; the argument only declares array extents, so the calculation and loop bounds are unchanged. Both rejected candidates and their logs remain available.

A separate probe counter initially skipped the first PSAV coordinate because it assumed a header. PSAV is plain coordinates. The counter was corrected and independently checked; the failed probe is retained. Final capacity evidence is `data/raw/source-build-capacity-004`: requests 80/1600/1601 export 80/1600/1600, with the expected explicit clamp warning for 1601.

## Validation evidence

All **44 automated tests pass**. Runtime evidence combines 16 unchanged baseline/control-negative targets from the initial experiment with 26 final controlled targets: **29 saved aerodynamic targets, 12 expected malformed-input rejections and one expected unsupported stock command**. These are 42 logical validation targets; the initial run plus corrected follow-up contain 68 actual attempts. Fourteen earlier controlled failures are retained rather than overwritten.

All 14 valid final controlled targets produce saved rows and readable flow exports, including N1600 with 512 wake points. All 12 malformed WN inputs are rejected. All five controlled versus baseline-double CL/CD pairs agree at printed precision. Changing WN36 to WN128 in one process matches a fresh WN128 solve at all seven saved polar fields, with separate first/final polars and exports.

The independent audit completes **1,358 checks with zero unresolved issues**. Thirty accepted export pairs, including the initial wake-reset solve, contain 13,360 surface rows. The six expected stock-baseline IWX-cap warnings remain explicitly documented. [Independent audit](solver-build-audit-002.md) and [machine-readable evidence](solver-build-audit-002.json) record exact counts, hashes, endpoint diagnostics and comparison limits. Their first warning classification and the cached correction are preserved; no solver or full audit was repeated for that correction.

The official and newly compiled baselines are close but not identical. Across five matched conditions, their maximum observed absolute differences are 0.0004 CL and 0.00001 CD. These are compiler/build sensitivities at saved precision, not total error bounds.

| Selected higher-resolution case | Surface nodes | Explicit wake nodes | Saved CL | Saved CD |
|---|---:|---:|---:|---:|
| 0008 / Re1M / alpha10 | 800 | 128 | 1.0487 | 0.01999 |
| Same case | 1200 | 128 | 1.0488 | 0.01995 |
| Same case | 1600 | 128 | 1.0490 | 0.01991 |
| 2412 / Re1M / alpha4 | 1600 | 512 | 0.7171 | 0.00703 |

The thin-airfoil drag changes by equal -0.00004 increments over these surface counts. A numerical plateau or defensible asymptotic error bound is not established. No accuracy claim follows from these successful runs, executable reproducibility, or a lower drag value.

## Next numerical-accuracy work

Use the now-independent surface/wake controls to measure their errors separately under a fixed physical model. Check actual transition-region spacing and gradients, wake endpoint/spacing, iteration and input-coordinate sensitivity; revisit unstable NACA6208 conditions. Freeze a justified supported scope and per-case error method before releasing reference data. The [proposed 0.005 CL / 0.00010 CD budgets](numerical-accuracy-proposal.md) remain proposals rather than demonstrated bounds. Matched physical validation is separate.

The production Python runner still enforces its earlier 494-node bound and does not expose WN. The experimental validation runner sends the recorded source-build commands directly. Graphify was queried; its generated map remains stale and marked for refresh. No training or push was performed. [Handoff for the next chat](../HANDOFF.md).
