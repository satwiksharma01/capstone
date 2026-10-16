# Capstone handoff — controlled solver-stability comparisons

Updated 2026-10-16. Formal title: **AI-Based Real-Time Aerodynamic Prediction and Optimization of Airfoils Using Surrogate Modeling**.

## Start here

Code `E:\my projects\capstone`; Obsidian `D:\obsidian\capstone`. Read AGENTS.md, reports/stability-study-001.md and its independent audit, then Obsidian capstone status. ChatGPT workspace sources/ is read-only.

**Numerical accuracy remains unresolved. No training, bulk labels or surrogate optimization.** The user will keep this chat until accuracy is demonstrated. Proposed CL 0.005/CD 0.00010 budgets are not established bounds. Physical validation remains separate and uncompleted.

## Build and implementation

Research executable remains diagnostic-dp-a-002, SHA256 `382d156d02b48928e748af2bfccb5b2fbef1839306cf004267f98a12599d4489`; repeat b002 is byte-identical. REAL64/DOUBLE64, bounds checks,1600surface/512wake. Controlled003 baseline SHA256 `9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`. The main research executable and production API/defaults remain unchanged; the separate trap build is described below. See prior solver-build and diagnostic-study reports for compiler/source identity and rejected pilots.

New tools/run_stability_study.py is a research runner; production package unchanged. All 104 tests pass after the final behavior changes. Implementation checkpoint `96d591b`; documentation checkpoint recorded in Obsidian. No push.

## Latest retained evidence

The 16 fixed cells retain 0 accepted targets and 5 targets not attempted after stopped paths. Six target calls saved converged results but were rejected by whole-procedure checks. Target states: `{'nonconverged': 3, 'invalid': 6, 'not_attempted': 5, 'timeout': 2}`. Actual call states: `{'nonconverged': 5, 'saved': 35, 'timeout': 5}`. In the original factorial, no difficult-case procedure cell produced an accepted target. Failed and unattempted targets remain explicit; no recovery is claimed for that study.

A separate export-isolation check retains 3 eligible cold cells, removing only the final legacy DUMP. Observed classifications: `{'exit_note_persists_without_dump': 3}`. Exact saved-polar and immediate target-DXPR byte matches are required before interpreting a warning change. This checks association with the export path and does not identify the raising instruction. Original 16-cell counts stay unchanged; untested warm-cell flags remain unresolved and unaccepted. The separate audit completes 16,904 checks with zero issues. [Separate export check](<E:/my projects/capstone/reports/stability-export-isolation-001.md>).

One separate trap build, with unchanged A002 source and only -g/-ffpe-trap=zero added, stops with SIGFPE after 0.371 s during PPAR plotting/setup, before the planned mesh/VACC/target commands. A cross-checked but inferred ASLR relocation maps the first source frame to GETWINSIZE, plotlib/plt_base.f:681: XSIZE=float(GX_SIZ)/G_SCALE. The live module base and operands were not captured. This localizes an earlier setup trap under probe flags; it does not identify every original exit flag or establish a later solver-arithmetic cause. No original result is reclassified. [Source-localization evidence](<E:/my projects/capstone/reports/stability-fpe-probe-001.md>).

Four conditions each use a 2×2 comparison: cold versus one-degree angle continuation from zero, and VACC 0.01 versus 0 held throughout the path. Geometry (81 points/side), mesh, Mach0, Re, Ncrit9, XTR1/1, TYPE1, WAKLEN1 and PPAR profiles stay fixed within each condition. Every ALFA has the same ITER200 ceiling and 120 s watchdog. Each cell starts in a fresh process. A rejected seed stops continuation; its target remains not attempted. VACC contrasts in continuation include different seed states.

All 104 tests pass. The independent audit completes 208,928 checks with zero reported integrity/recomputation issues. Raw stability-study-001 includes exact plan/source/build identities, full and actually sent streams, actual per-call transcript byte slices, unique immediate DXPR phases, saved polars and all failures. Reports stability-study-001.md/json/csv and separate seed/target residual PNG/SVG. Independent audit and archived drivers under data/raw/stability-audit-001; full test/RED/GREEN logs and report drivers retained. Prior studies remain unchanged.

## Mathematical and interpretation limits

VACC is a numerical elimination drop tolerance; setting it to zero can increase per-iteration cost. A timeout remains right-censored and does not prove poorer nonlinear stability. Total procedure cost includes seeds and is separate from target-only cost. Unbuffered Fortran I/O is identical for all cells and its overhead is included. A saved converged result does not bound discretization/input/iteration error, prove a unique nonlinear branch or validate the physical model. Legacy DUMP Hk remains excluded from correctness claims; current guarded Mach0 diagnostics are used.

Current fitted LE/TE/CHORD and projection, actual WAKLEN×CHORD/span residual, current ITRAN/BL partition and original adjacent post-transition windows come from guarded schema1 diagnostics. Mach0: Ue=GAM/QINF, Cf=TAU/(0.5QINF²), Hk=H=Dstar/Theta for positive Theta, otherwise unknown; Cp=1−Ue². Printing and arithmetic allowances are separate from numerical/model uncertainty. Old BLDUMP Hk uses unassigned HSTINV; raw historical values are preserved but cannot support correctness claims.

Fixed wake count still changes spacing when surface spacing changes; wake-count changes are nonuniform. Incomplete/coupled families preclude a justified GCI. Per-case numerical intervals, coordinate/spline sensitivity, iteration error and 6208/Re1M/alpha−4/full-domain stability remain unresolved. Do not infer zero error from small or tied saved changes.

## Next work

Next verify plotting-scale initialization with directly observed state, correct the setup fault and check for further exceptions before repeating controlled stability comparisons. Then examine procedure-dependent coefficients and local post-transition resolution, construct stable refinement families and assess coordinate/spline and iteration sensitivity. Justify per-case numerical intervals and freeze supported scope/criteria before an acceptance campaign or training. Proposed CL 0.005/CD 0.00010 budgets remain proposals. Training stays blocked. The user will keep this chat until numerical accuracy is demonstrated. Graphify remains marked for refresh; no push.

Use Ponytail, Karpathy, relevant agent skills and Graphify navigation. Read relevant code only, retain full logs but show them mainly on failures, avoid unchanged reruns and keep updates brief. No remote publication/push authorized.
