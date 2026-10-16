# Capstone airfoil surrogate project

**AI-Based Real-Time Aerodynamic Prediction and Optimization of Airfoils Using Surrogate Modeling**

First working slice: finite-trailing-edge NACA four-digit geometry, isolated XFOIL runs, and a reproducible pilot dataset with rejected cases preserved. The surrogate, optimizer and interactive application are the next milestones; they have not been implemented or evaluated yet.

## Run on this computer

Open PowerShell in `E:\my projects\capstone`. Python 3.11 or newer is sufficient; this slice uses only the standard library. Verified with Python 3.13.2 and the official Windows XFOIL 6.99 binary.

```powershell
C:\Python313\python.exe -m unittest discover -s tests -v
C:\Python313\python.exe -m capstone geometry 2412
C:\Python313\python.exe -m capstone pilot --output data/raw/pilot-001
```

Use a **new output directory** for each run. Existing runs are never overwritten. `tools/xfoil/xfoil.exe` is the default solver location; `--xfoil` accepts another executable. Download provenance and source availability are recorded in [tools/SOURCES.md](tools/SOURCES.md).

## Pilot and evidence

[configs/pilot.json](configs/pilot.json) defines 30 cases: NACA 0012, 2412 and 4415; Reynolds 500,000 and 1,000,000; angles −4°, 0°, 4°, 8° and 10°. Mach is fixed at zero, Ncrit at 9, natural transition with forced-transition limits at the trailing edge, 160 solver panels, and 200 iterations. Coordinates use 81 points per side and a finite trailing edge.

Each run contains:

- `manifest.json`: configuration, Python/platform, solver and source hashes, timing boundary.
- `geometry.csv` and `geometry/`: canonical geometry identities and coordinate files.
- `case_XXXX/`: input commands, geometry, settings, solver output, saved polar and result.
- `attempts.csv`: every attempted case, including failures with blank coefficients.
- `labels.csv`: only accepted saved polar rows; `summary.json`: outcome counts.

Acceptance verifies the saved polar's geometry, operating mode, Reynolds number, Mach, Ncrit and transition limits, then requires a unique finite row at the requested angle with positive viscous drag. Iteration output is never used as a label. Run states are `success`, `nonconverged`, `timeout`, `process_error`, and `parse_error`. Invalid requests fail before creating output.

Study bounds currently enforced: camber 0–6%, camber position 20–60% for cambered sections, thickness 8–18%, Reynolds 500,000–2,000,000, and alpha −4° to 10°. Symmetric designations are canonicalized so equivalent sections share one geometry group for later dataset splitting.

## Working notes and next gate

Obsidian documentation lives at `D:\obsidian\capstone`; start with `README.md` and `4 progress/capstone status.md`. Results and next steps are in [reports/pilot-001.md](reports/pilot-001.md). Graphify's generated project map is in `graphify-out/GRAPH_REPORT.md` and `graphify-out/graph.html` after extraction.

This pilot establishes that the data pipeline runs. It does not establish experimental aerodynamic accuracy, validate the full design envelope, or demonstrate surrogate accuracy/speed. Before bulk generation, review convergence and panel sensitivity, freeze the evaluation protocol, and hold out entire geometry groups. Raw solver data, downloaded tools and generated graphs stay local and are ignored by Git.

## Independent verification and wider study

Run `python -m capstone study --output data/raw/verification-new` for the fixed 477-attempt study. Configuration is in `configs/verification-grid.json`; `points_per_side` is optional for pilot configurations (default 81). Protocol 2 writes LF coordinate files so their byte hashes match geometry identities. Historical runs remain unchanged.

[Verification report and error ledger](reports/verification-001.md): 456/477 accepted, with failures preserved and unresolved panel sensitivity. The reference-data gate remains partial; bulk training is not yet justified. Graphify was queried to trace geometry, polar parsing and validation dependencies; the generated map is refreshed after each completed increment; see its report for corpus and extraction limitations.

## Initialization diagnostic

`python -m capstone diagnose --output data/raw/initialization-new` runs the fixed 52-target cold/continuation comparison in a fresh directory. See [results and error ledger](reports/initialization-001.md): 27 accepted targets, 25 nonconvergences; continuation recovered one case and lost two, while the largest panel differences persisted.

The default pilot remains cold. Direct `run_case(..., continuation=True)` uses equal angle steps from zero, no larger than one degree; very small spans (at most 0.00102 degrees) run directly to avoid saved-angle ambiguity. Protocol 4 records method-specific identities, requested/saved seed angles and nonempty-path completeness. Saved polars include seeds; accepted label exports contain only the requested target. A converged target does not imply all seeds converged. No key or new dependency is required.

## Local panel-placement investigation

`python -m capstone panel-study --output data/raw/panel-placement-new` compares default and two front-region panel distributions on 78 diagnostic targets. `python -m tools.run_panel_followup --output data/raw/panel-followup-new` checks 24 additional settings on two disagreements and a control. Use fresh directories. [Results, figures and error ledger](reports/panel-placement-001.md): convergence improved in some cases, but local resolution and drag sensitivity remain unresolved.

`run_case` accepts an optional `panel_refinement=(start, end)` applied to both sides with R=0.2 and `dump_flow=True` to preserve pressure/boundary-layer exports. These options are diagnostic. Protocol 5 records them in settings and case identities. Export diagnostics verify actual surface node count and matching coordinates; wake points are excluded. Raw failed-point exports never become physical validation or regression labels. The default pilot remains unchanged.

## Dense local-mesh study and training gate

[Results and accuracy gate](reports/dense-mesh-001.md): 37/37 selected targets converged, but mesh sensitivity and large local post-transition gradients remain. Training is prohibited until numerical accuracy is demonstrated. Reproduce the 24-run screen and 13-run follow-up using the two `tools.run_dense_mesh_*` modules and fresh output directories. Protocol 7 accepts an explicit `refined_area_density_ratio` in (0,4] when a refinement interval is supplied; the default remains 0.2. This is a numerical control range, not an error tolerance. Graphify was queried for this increment; the generated map is marked for refresh after the new source/reports.

## Higher-resolution investigation

[Results and error ledger](reports/high-resolution-001.md): 23/30 targets accepted; unresolved NACA6208 failures, post-transition gradients and wake sensitivity keep training blocked. `python -m tools.run_high_resolution_study --output data/raw/high-resolution-new` and `python -m tools.run_high_resolution_followup --output data/raw/high-resolution-followup-new` reproduce the fixed studies in fresh directories. Protocol 8 allows 80–494 surface nodes after an independent capacity probe; defaults remain unchanged. The binary caps the wake at 36 nodes, so a surface refinement plateau does not establish wake independence.

[Proposed numerical budgets and benchmark plan](reports/numerical-accuracy-proposal.md) distinguish total per-case numerical uncertainty from physical-model/experimental uncertainty. The proposed 0.005 CL and 0.00010 CD budgets are not demonstrated bounds or a passed training gate. All 35 automated tests pass; raw failures and diagnostic source snapshots remain preserved. The generated Graphify map is still marked for refresh.

## Reproducible source build and independent wake controls

[Build milestone and reproduction](reports/solver-build-001.md): final controlled003 builds are byte-identical, use verified 64-bit real arithmetic and retain bounds checking. Actual capacity is 1600 surface points and 3–512 explicit wake points. All 44 tests pass; the independent build/control audit records 1,358 checks with zero unresolved issues. The official executable and production solver API remain unchanged. Numerical accuracy is still unresolved and training remains blocked. [Project handoff](HANDOFF.md).

## Surface and wake resolution sensitivity

[Study, figures and error ledger](reports/resolution-study-001.md):36 fixed attempts retained 22 saved targets and 14 failures. Actual counts/spacing are measured; surface/wake coupling, incomplete families and unexported operative geometry keep numerical accuracy unresolved. No GCI/error-bound or training release is claimed. Research reproduction: `python -m tools.run_resolution_study --output data/raw/resolution-new`. Additive diagnostic correction preserves the original frozen evidence and requires no solver reruns. All 67 tests pass. [Independent audit](reports/resolution-study-audit-001.md). The user will continue this chat until numerical accuracy is demonstrated.

## Precise diagnostics and failed-case follow-up

[Study, residual histories and error ledger](reports/diagnostic-study-001.md): an optional guarded DXPR export now measures operative geometry, wake target and current post-transition flow at 17 significant digits. Two final diagnostic002 builds reproduce byte for byte. Three old/new control pairs preserve all seven saved polar fields and PSAV/CPWR bytes exactly. Legacy DUMP Hk uses an unassigned value and is excluded from correctness claims; raw files remain intact.

The 12 fixed attempts retain six successful control targets, four nonconvergences and two timeouts; none of six failed-case follow-ups recovered. All 92 tests pass. [Independent audit](reports/diagnostic-study-audit-001.md) and [path-only findings addendum](reports/diagnostic-study-audit-001-addendum.md) distinguish initial findings from zero unresolved audit issues. Production defaults/API remain unchanged. Numerical accuracy remains unresolved and training is blocked. Research reproduction: `python -m tools.run_diagnostic_study --output data/raw/diagnostic-new` with a fresh path. See [current handoff](HANDOFF.md); Graphify remains marked for refresh.

## Controlled solver-stability comparisons

[Study and residual figures](reports/stability-study-001.md) compare cold/angle continuation and VACC0.01/0 on four fixed conditions. The 16 fixed cells retain 0 accepted targets and 5 targets not attempted after stopped paths. Six target calls saved converged results but were rejected by whole-procedure checks. Target states: `{'nonconverged': 3, 'invalid': 6, 'not_attempted': 5, 'timeout': 2}`. Actual call states: `{'nonconverged': 5, 'saved': 35, 'timeout': 5}`. In the original factorial, no difficult-case procedure cell produced an accepted target. Failed and unattempted targets remain explicit; no recovery is claimed for that study.

A [separate cold-cell export check](reports/stability-export-isolation-001.md) omits only legacy DUMP and keeps original study counts unchanged. Untested warm-cell exception origins remain unresolved.

A [separate source-localization probe](reports/stability-fpe-probe-001.md) traps before the planned target solve. Inferred address relocation points to a plotting-scale division in GETWINSIZE; live operands were not captured. Correct and verify setup arithmetic before a new stability campaign. Original outcomes stay unchanged.

Every ALFA has ITER200 and a 120 s watchdog; continuation advances only after a valid seed. Target-not-attempted, timeout and nonconvergence stay distinct. All 104 tests pass. [Independent audit](reports/stability-study-audit-001.md) checks frozen evidence and per-call diagnostics. Research reproduction: `python -m tools.run_stability_study --output data/raw/stability-new` with a fresh path. Numerical accuracy remains unresolved; training stays blocked. [Current handoff](HANDOFF.md).

## Confirmed headless plotting setup correction

[Measured cause, fix and paired evidence](reports/setup-fix-001.md). 5/7 additive matching procedures have accepted targets; 5 accepted procedures preserve the core saved aerodynamic files byte for byte. Unresolved originally saved-target comparisons: [4]. The seventh selected procedure is the previously nonconverged NACA6208/N1600 cold failure control. Cell 0004 stopped at seed alpha 7° after the 120-second cap: its 16 logged iterations match the original prefix, which previously finished at iteration 17. Its target remains unattempted; the timing cause is unmeasured. All 109 software tests pass. Corrected research builds repeat byte for byte and preserve the pinned numerical sources/flags apart from the shared plotting window query. Numerical accuracy remains unresolved; training stays blocked.

Reproduce in a fresh output directory with the pinned local toolchain:

```powershell
python -m tools.build_xfoil --toolchain "tools/xfoil/build-toolchain/extract/w64devkit" --output "tools/xfoil/source-builds/setup-new" --resolution-controls --bounds-check --diagnostics --headless-plot-fix
```

The explicit correction option and exact source/driver hashes are recorded in the manifest. Frozen studies retain their original executable pins. Use the corrected research build explicitly for the next stability campaign. See [plan](tasks/plan.md) and [checklist](tasks/todo.md).
