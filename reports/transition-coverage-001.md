# Lower-window coverage and resource comparison001

Recorded 2026-10-17. **Widening the lower refinement window gives denser measured spacing but the R1 candidate does not converge in 200 iterations. Numerical accuracy remains unresolved; training stays blocked.**

This separately reviewed comparison changes only XB 0.005–0.02 to 0.005–0.05. XT 0.005–0.02, shared R1, N800/WN256, cold VACC0, NACA6208/Re500000/alpha−4, Mach0/Ncrit9/XTR1/1, geometry81 points/side and ITER200 stay fixed. Original files and failures remain retained.

| Procedure | Outcome | Last logged iteration | Last RMS |
|---|---|---:|---:|
| Baseline window,120s per ALFA | Accepted; exact earlier precise coefficients reproduced |86|1.373e-6|
| Widened lower window,120s |Right-censored; coefficients unknown|99|1.235|
| Same widened candidate, separately frozen1800s allowance |Completed nonconverged; coefficients unavailable|200|1.814|

The watchdog-only repeat preserves the complete command stream, input geometry, mesh, physics, initialization, ITER200 and convergence rule. The longer run resolves censoring without supplying a converged label. Its failure is retained as the R1 control for the next density comparison. The unchanged RMS criterion is1e-4; RMS is a nonlinear update diagnostic, not a CL/CD error bound.

In the **fixed baseline transition band** x/c0.01807056–0.04807056, measured setup-contour lower points increase from31 to75 (30 to74 original-adjacent pairs). Maximum Δs/chord drops from0.0021384065 to0.0004135597, about80.7%; maximum projected Δx/chord drops from0.0020831897 to0.0004076068. Minimum Δs/chord changes from0.0004260553 to0.0003939031. These are measured geometry changes, not a systematic constant-r family or an error interval.

The band was fixed from the earlier accepted baseline before this comparison. Geometric sides use original contour order around minimum operative projected x. Failed candidate current flow/transition is unavailable; setup geometry does not substitute for a solved flow state. The operative fitted chord, both-side spacing and complete coordinates are retained in the machine record. Widening a PPAR window redistributes points globally, can affect the other side and wake, and uses a buffer-chord window that differs from operative diagnostics. No unique instability cause follows.

Independent standard-library checks pass **3,902 checks with0 issues**, including frozen identities/commands/geometry, source snapshots, declared-build pins, original per-call logs and diagnostics, null failed labels, labelled effective panel/window/physical settings and original-adjacent spacing. The first adaptation flagged its inherited120s assertion on the deliberately registered1800s resource case. The repaired audit checks each case's preregistered cap while retaining ITER200; initial and repaired results are preserved. A snapshot-based recheck supports historical reproduction after the later metadata-only source correction.

The controlled density experiment next compares shared R1.5/R2 against this completed R1 failure, with all other commands fixed and the same1800s/ITER200 limits. Its review added strict reused-control identity/input/geometry/hash guards before launch. R is shared by both windows, and different R values are different mesh families; no GCI sequence is inferred. The research runner's requested-density metadata field now records the requested value instead of a constant1. A focused test failed before that one-line correction; the full115-test suite passes afterwards. This changes metadata only, not aerodynamic calculations.

Raw evidence is in`data/raw/transition-coverage-001` and`data/raw/transition-resource-001`. The independent audit workspace is archived under the former. Reproduce read-only using its accuracy-goal-001/audit_window_studies.py with`--source-root` pointing to transition-coverage-001/source_snapshot and`--output` pointing to a fresh audit file. Original corrected16-cell results remain in[stability-study-002.md](stability-study-002.md). Proposed total CL0.005/CD0.00010 budgets, original domain and pending full-scope acceptance remain unchanged. No training or physical-validation claim follows.
