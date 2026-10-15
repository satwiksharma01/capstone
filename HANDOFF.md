# Capstone handoff — precise diagnostics and failed-case follow-up

Updated 2026-10-15. Formal title: **AI-Based Real-Time Aerodynamic Prediction and Optimization of Airfoils Using Surrogate Modeling**.

## Start here

Code `E:\my projects\capstone`; Obsidian `D:\obsidian\capstone`. Read AGENTS.md, reports/diagnostic-study-001.md, its audit/addendum and Obsidian capstone status. The ChatGPT workspace sources/ mirror is read-only.

**Numerical accuracy remains unresolved. Do not train, release bulk training labels or start surrogate optimization.** The user will keep this chat until accuracy is demonstrated; do not suggest changing chats at intermediate milestones. Proposed total per-case CL 0.005/CD 0.00010 budgets remain proposals, not established error bounds. Physical validation is separate and uncompleted.

## Verified build and implementation

Final optional research build: tools/xfoil/source-builds/diagnostic-dp-a-002/xfoil.exe; repeat b002 is byte-identical. SHA256 `382d156d02b48928e748af2bfccb5b2fbef1839306cf004267f98a12599d4489`. REAL64/DOUBLE64, bounds checks, capacities1600surface/512wake; same pinned portable compiler/archive as controlled003. No global installation. Geometry-only diagnostic001 pilots remain preserved and excluded. Production executable/API/default494-node bound remain unchanged.

Controlled003 SHA256 `9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`. DXPR adds only opt-in I/O and a local readiness guard in xoper.f. Build drivers and hashes are archived beside both final executables. All 92 tests pass after the final behavioral changes; full test log is retained. No code changes since that test run. Local implementation checkpoints `075dc25` and `af71e7f`; documentation checkpoint is recorded in Obsidian. No push.

## Latest evidence

data/raw/diagnostic-study-001:12 fixed cold attempts, six successful matched-control targets, four nonconvergences, two timeouts. No failed-case recovery. All three baseline/new pairs match all seven polar fields and PSAV/CPWR bytes exactly. Instrumented states: seven valid and two partial timeout exports. All three successful diagnostic targets have complete flow mappings and pass Mach0 Cp identity/correspondence checks. This is selected output noninterference, not general equivalence or an accuracy bound.

- 0008/Re1M/alpha10/N1600/WN256: ITER200 finishes at logged RMS 37.4; ITER400 times out at 238/RMS 124.2.
- 6208/Re0.5M/alpha−4/N800/WN256: both 200/400 finish, RMS 3600/2264; no saved target.
- 6208/Re0.5M/alpha−4/N1600/WN128:200 finishes at RMS 8.715;400 times out at 313/RMS 6.933.

Every cap is120 s; geometry81points/side, Mach0,Ncrit9,XTR1/1, TYPE1, WAKLEN1, PPAR R1 and fixed per-airfoil windows. Exact scripts/source/build identities frozen before solving. No warm starts/automatic retries. Timeouts are right-censored, not completed iteration ceilings. Independent audit: 16,693 checks; three initial command-path findings were resolved by a separate addendum, with zero unresolved issues. The original audit remains unchanged.

Reports diagnostic-study-001.md/json/csv and residual PNG/SVG; independent audit and separate addendum under reports/. Full raw diagnostic arrays, failed logs, source snapshots, audit/report drivers and 92-test log retained under data/raw/. Original36-run resolution-study-001 and additive resolution-analysis-002 remain unchanged; see their reports for prior sensitivity tables.

## Mathematical limits and new diagnostics

DXPR schema 1 exports current PANGEN LE/TE/CHORD, fitted-chord projections, WAKLEN×CHORD target, actual wake span, residual, current ITRAN/BL partition and guarded primitives at 17 significant digits. Current readiness is valid only immediately after the current viscous ALFA and consecutive DXPR commands; intervening commands invalidate it. Saved-polar acceptance remains separate.

At Mach0: Ue=GAM/QINF; Cf=TAU/(0.5QINF²); Hk=H=Dstar/Theta for positive Theta, otherwise unknown; Cp=1−Ue². Legacy BLDUMP uses an unassigned local HSTINV, so its old Hk cannot support correctness/accuracy claims. Raw historical files remain preserved. Post-transition bands require both original adjacent same-side nodes at/after current ITRAN and in projected XOCTR..XOCTR+.03. One node has an unknown step. Boundary arithmetic and printing radii are separate from numerical/model uncertainty.

Fixed WN does not fix wake spacing/trajectory; initial spacing comes from terminal surface intervals. WN changes are nonuniform redistributions. SETEXP warns and continues its last ratio after 100 Newton steps, with no fallback or final enforcement. Actual span residuals are now measured; they are not certified CFD error bounds. Incomplete/coupled families still preclude defensible Richardson/GCI. New local Hk drops remain sizable:0008upper~1.63 atN1600;6208lower~15.64 atN400. These are observations, not thresholds or proven causes.

## Next work

1. Investigate failed refinement cases using a frozen controlled stabilization/initialization comparison and precise diagnostics; preserve all failures. Extra runtime/ITER alone did not recover them.
2. Assess coordinate/spline and iteration sensitivity separately on stable families, and revisit6208/Re1M/alpha−4/full proposed-domain stability.
3. Build justified per-case numerical intervals, freeze supported scope/criteria, then perform an acceptance campaign. Do not infer bounds from small or tied printed changes.
4. Keep physical-model/experimental validation separate. Training stays blocked until the numerical gate is demonstrated.

Use Ponytail, Karpathy, relevant agent skills and Graphify. Read relevant code only, retain full logs but show them mainly on failures, avoid repeating unchanged checks and keep updates brief. Graphify's generated map remains stale and marked for refresh. No external publication/push authorized.
