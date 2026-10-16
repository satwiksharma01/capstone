# Independent review of the first-trap probe

**1,238 effective evidence checks, 0 evidence issues.** The completed probe artifacts support a conditional source localization of an early plotting/setup division. They do not localize every original end-of-run exception flag, establish numerical accuracy, or change any original-study acceptance decision.

This review reads the completed `stability-fpe-probe-001` artifacts and the pinned original A002 anchors. It imports no project code and launches no solver, compiler, precision executable, test, debugger, or symbolizer. The source study and original full audit are preserved.

## Provenance

- All **125 actual patched source files** reproduce the A002 hash inventory. Formulas and initialization remain unchanged. Patch drivers, headless backend, capacities, source archive, and original build anchors match.
- All **972 pinned toolchain files** match their recorded hashes. Probe executable, build manifest, final result, raw run artifacts, saved symbolizer output, and representative input/geometry hashes are consistent.
- The build-driver copy differs only by adding `-g` and `-ffpe-trap=zero`. The complete recorded flags preserve `-O2`, `-ffp-contract=off`, double precision and bounds checking. The saved precision result reports REAL64/DOUBLE64.
- The build records support one successful build following an access failure at source-archive path resolution, before compilation. The run record reports one solver launch, return code **3**, elapsed **0.3713957 seconds**, and no watchdog timeout.
- The solver received the source omission arm's exact **292-byte** input and identical geometry. The recorded `GFORTRAN_UNBUFFERED_ALL=y` override matches. The whole inherited process environment was not persisted, so this review claims parity of the declared override rather than a complete environment snapshot.

## Observation and inference

The directly observed stderr says **SIGFPE** and provides an address-only traceback; frame 7 is `0xc7fce813`. Direct addr2line results for the raw addresses are unresolved. The live module base, exception-context instruction pointer, and register/operand values were not captured.

Independent parsing of the saved PE executable and disassembly reproduces three startup call returns with the same 64-KiB-aligned low-32-bit base, **`0xc7f20000`**. Four additional caller returns agree with that relocation and the recorded return-PC-minus-one convention. All seven call instructions and targets were independently decoded from the executable bytes, without rerunning the symbolizer.

Applying that inferred relocation and a one-byte frame correction gives the candidate instruction **`0x1400ae814`**, whose saved executable bytes are `f2 0f 5e c1` (`divsd %xmm1,%xmm0`). The preserved debug mapping and source place it at **GETWINSIZE, `plotlib/plt_base.f:681`**:

```fortran
XSIZE = float(GX_SIZ) / G_SCALE
```

The inferred chain is **GETWINSIZE ← PLTINI ← PANPLT ← GETPAN ← XFOIL**. The source dispatch and raw stdout agree with entry to PPAR after geometry loading, before the panel-settings prompt. Planned N1600, WN256, operating settings and ALFA 10 remain in the supplied input; this trap occurs before those settings and the target solve are reached. No target aerodynamic output exists in the run directory.

This is a cross-checked source candidate under the exact probe build. It is not a directly measured runtime source location or a measured value of `G_SCALE`. Stopping at the first enabled zero trap also prevents observing later operations. It neither proves nor excludes later `xsolve.f:319`, `:340`, or `:358` exceptions in the original untrapped runs. The cold omission study's persistent exit flags and all original rejected targets remain unchanged. Numerical accuracy is unresolved and training remains blocked.

## Review assumption correction

The initial review included one overbroad comparison requiring all 40 manifest commands to appear as command lines in `compiler.log`. The unchanged builder intentionally writes the first **39 compiler/link commands**, then separately executes the precision probe and writes its captured output. Three replacement checks confirmed the exact command prefix, final precision output, and driver logging behavior. This was a review-contract mistake, not an evidence mismatch. The initial 1,236-check record is preserved as `probe-review-initial.json`; the invalid assertion was replaced by those three checks, yielding 1,238 effective checks. No evidence sweep or numerical run was repeated.

Machine-readable details, final artifact hashes, independently decoded calls, limitations, and the correction provenance are in `probe-review.json`. Review drivers are preserved as `review_probe_evidence.py` and `resolve_probe_log_review.py`.
