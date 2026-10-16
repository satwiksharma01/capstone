# Initialization and viscous-acceleration stability — study 001

Recorded 2026-10-16. **Numerical accuracy remains unresolved; training is blocked.**

All 16 frozen procedures are retained: **0 accepted saved targets from 11 attempted targets**, with **5 targets not attempted**. Attempted-target states: `{'nonconverged': 3, 'invalid': 6, 'timeout': 2}`. 6 current target ALFA calls saved but were subsequently rejected by whole-procedure acceptance. Seed-call states: `{'saved': 29, 'nonconverged': 2, 'timeout': 3}`. A stopped seed leaves its target absent; it is never counted as target nonconvergence, timeout, or convergence.

## Fixed protocol

The 2×2 factors are cold versus angle continuation and VACC .01 versus 0. Continuation begins at zero and advances by 1 degree only after an accepted seed. VACC stays fixed throughout each complete trajectory, with a fresh solver process per cell. The four fixed conditions appear below. Geometry is 81 points per side; Mach0, Ncrit9, XTR1/1, TYPE1, WAKLEN1 and PPAR R1 remain fixed. Refinement windows stay .006–.014 for 0008 and .005–.02 for 6208/2412. Each ALFA has ITER200 and its own 120 s watchdog; setup and finalization have separate 120 s caps. The pinned diagnostic build, source snapshots, exact sent commands, byte offsets, inputs and output hashes are retained in raw evidence.

XFOIL uses the previous solution as a Newton starting guess and recommends modest angle changes for difficult calculations. VACC omits small off-diagonal linear-system entries; the documentation suggests trying smaller values when convergence fails, especially below Re100000. These selected Re500000/1000000 experiments test that rationale without extending it to a guarantee. [XFOIL documentation](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt).

All child processes record `GFORTRAN_UNBUFFERED_ALL=y`. Unbuffered small sequential I/O can slow execution, so elapsed times include that overhead and watchdog polling; they are observations rather than speed benchmarks. [GNU Fortran documentation](https://gcc.gnu.org/onlinedocs/gfortran/GFORTRAN_005fUNBUFFERED_005fALL.html).

## Target outcomes

| Condition | Cold, .01 | Cold, 0 | Continuation, .01 | Continuation, 0 |
|---|---|---|---|---|
| NACA 0008<br>Re=1e+06<br>alpha=10 deg<br>N=1600 / WN=256 | nonconverged; iter 200; RMS 37.4 | invalid (call saved); iter 11; RMS 2.925e-05 | absent: seed alpha=7 nonconverged | invalid (call saved); iter 6; RMS 7.428e-06 |
| NACA 6208<br>Re=500000<br>alpha=-4 deg<br>N=800 / WN=256 | nonconverged; iter 200; RMS 3600 | invalid (call saved); iter 86; RMS 1.373e-06 | invalid (call saved); iter 44; RMS 9.497e-05 | absent: seed alpha=-1 timeout |
| NACA 6208<br>Re=500000<br>alpha=-4 deg<br>N=1600 / WN=128 | nonconverged; iter 200; RMS 8.715 | timeout; iter 26; RMS 0.4369 | absent: seed alpha=-1 nonconverged | absent: seed alpha=-1 timeout |
| NACA 2412<br>Re=1e+06<br>alpha=4 deg<br>N=1600 / WN=512 | invalid (call saved); iter 9; RMS 3.613e-05 | timeout; iter 9; RMS 0.0001065 | invalid (call saved); iter 7; RMS 2.952e-05 | absent: seed alpha=1 timeout |

![Target ALFA histories](stability-study-001-target-residuals.png)

Only each target call’s own byte slice supplies its history. An empty target history stays empty. Timeouts are right-censored at their actual final logged record; no curve reaches an unobserved iteration limit. 0 nonpositive, malformed or nonfinite residual records are retained in JSON and shown as NaN gaps, so lines cannot bridge them. A lower residual or an accepted saved point does not establish aerodynamic accuracy.

6 current saved target calls were subsequently rejected by whole-procedure acceptance. Their call-level acceptance is preserved separately in JSON/CSV, but their whole-procedure coefficients and selected contrasts remain unavailable. An IEEE warning first reported at exit does not locate its origin; solver arithmetic versus legacy final-export arithmetic remains unresolved. Any additive DUMP-omission investigation is separate evidence and cannot reclassify or be pooled into this frozen campaign.

![Continuation seed ALFA histories](stability-study-001-seed-residuals.png)

Every seed curve represents one ALFA call. The procedure stops after its first unaccepted seed; these histories do not supply target evidence. VACC contrasts measure complete procedures, including different VACC-dependent accepted seed states. They cannot isolate a pure target-only VACC effect.

## Selected current saved-target differences

Signed differences below are “to minus from” from guarded schema-1 highprecision coefficients, only when both complete procedures saved valid current targets. The JSON retains exact input/operative mesh checks, flow correspondence, saved-polar print-rounding checks and diagnostic print radii. The comparison does not establish general solver equivalence or an error bound.

| Condition | From → to | ΔCL | ΔCD | Surface / wake node correspondence |
|---|---|---:|---:|---|
| No eligible pair | Both current valid saved targets required | unavailable | unavailable | unavailable |

16 selected contrasts remain unresolved because one or both targets were absent or unaccepted. Unresolved differences are null rather than zero. Legacy DUMP Hk is excluded because its archived implementation used an unassigned HSTINV; the guarded Mach0 diagnostic derives Hk from positive-Theta primitives instead. Extra digits and output correspondence improve measurement precision, not solver accuracy.

## Separate first-trap localization

One separate build adds only -g and -ffpe-trap=zero to the pinned A002 source/flags. Its single representative run stops with SIGFPE after 0.371 s during PPAR plotting/setup, before the planned panel/VACC/target commands. An inferred ASLR relocation, cross-checked against three startup anchors and four call sites, maps the first source frame to GETWINSIZE, plotlib/plt_base.f:681: `XSIZE = float(GX_SIZ) / G_SCALE`.

The live module base and operand values were not captured, so this is a qualified source-location inference. It identifies an earlier setup trap under probe flags; it does not identify every original exit flag or prove a later solver-arithmetic cause. No original cell is reclassified and no new aerodynamic label is accepted. [Probe and provenance](stability-fpe-probe-001.md) · [independent review](stability-fpe-probe-review-001.md).

Next verify plotting-scale initialization with directly observed state, correct the setup fault, and check for further exceptions before repeating controlled stability comparisons. Numerical accuracy remains unresolved; training is blocked.

## Limits and next evidence

The CL .005/CD .00010 total budgets remain proposals, not demonstrated bounds or numerical-accuracy acceptance criteria. This campaign supplies selected stabilization and initialization observations. It does not complete stable surface/wake refinement families, geometry/coordinate sensitivity, iteration-error bounds, physical validation or the supported-domain audit. No training labels are exported and no model is trained. A procedure that recovers a saved target still requires those checks before it can support numerical-accuracy approval.

Raw evidence: `E:\my projects\capstone\data\raw\stability-study-001`. Compact [JSON](stability-study-001.json), [CSV](stability-study-001.csv), and SVG versions of both figures accompany this report. The JSON preserves all actual stage histories and absent targets.

The [independent evidence audit](stability-study-audit-001.md) records its own final checks, findings and limitations. Its file hash is retained in the report JSON.

The separate [legacy final-export isolation report](stability-export-isolation-001.md) examines selected cold-cell exit-warning associations. It preserves this campaign’s original outcomes and counts; the floating-point raising instruction remains unresolved.
