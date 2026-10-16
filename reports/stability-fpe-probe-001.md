# First divide-by-zero localization probe

Recorded 2026-10-16. **Diagnostic probe only; numerical accuracy remains unresolved and training is blocked.**

The one authorized solver probe stopped with SIGFPE and return code **3** after **0.371 seconds**. The 120-second watchdog did not fire. It stopped during **PPAR entry / GETPAN plotting setup**, after loading the geometry and before panel settings or the target ALFA 10 solve.

The raw address-only backtrace does **not** directly resolve with addr2line. An explicitly inferred ASLR relocation, independently matched at three startup anchors and four source call sites, maps the first source frame to **GETWINSIZE, `plotlib/plt_base.f:681`**:

```fortran
XSIZE = float(GX_SIZ) / G_SCALE
```

The inferred fault instruction is `divsd %xmm1,%xmm0` at preferred address `0x1400ae814`; frame #7 reports its preceding byte (`0xc7fce813` before relocation). The inferred call chain is GETWINSIZE ← PLTINI (`xplots.f:37`) ← PANPLT (`xplots.f:96`) ← GETPAN (`xfoil.f:2159`) ← XFOIL (`xfoil.f:292`). The live module base and operand values were not captured, so the source location is reported as a cross-checked inference, not a directly observed source annotation.

All 125 patched source files, 972 pinned toolchain files, the headless backend, patch drivers, capacities, and REAL64/DOUBLE64 precision match A002. The only added Fortran flags are `-g` and `-ffpe-trap=zero`; `-O2`, `-ffp-contract=off`, bounds checking, formulas, and initialization remain preserved. One initial launch failed at Windows path resolution before compilation; the same prepared command then built once with the required known-path read access.

The planned source representative is `stability-export-isolation-001/case_0001`: NACA 0008, Re 1,000,000, alpha 10°, N1600, WN256, cold, VACC0, ITER200, no DUMP. The run used its exact 292-byte sent input and geometry with `GFORTRAN_UNBUFFERED_ALL=y`.

| Provenance | SHA256 |
|---|---|
| Probe executable | `61b5e692f32bf7137eeaa0c78e6d2e3865278699a281cd73361be0253e1fb8ba` |
| Exact sent input | `801bf4fce9723629e2e1498bc4822dd4fcd09106bffc3b5f10e2a0eb7e183419` |
| Geometry | `5960571d7de8e8d17467eeeabde2913df700f78a34595a4c6c758d265d5a125e` |

This identifies an earlier plotting/setup trap under the probe's flags and input. It does not establish where the original run's end-of-run IEEE_DIVIDE_BY_ZERO flag arose, and it does not prove the later `xsolve.f:319`, `:340`, or `:358` candidates. No fixes, additional solves, labels, accuracy claims, or study reclassification were made.

Evidence: `result.json`, `execution-provenance.json`, `postbuild-verification.json`, `symbolization.json`, raw `run/stdout.txt` and `run/stderr.txt`, and saved symbolizer/disassembly output in `symbolization/`.

[Independent provenance/address review](stability-fpe-probe-review-001.md). Original probe evidence, including its complete source and executable, is archived under `data/raw/stability-fpe-probe-001`. The original result JSON preserves actual execution paths.

The distinction between an enabled division-by-zero trap and accumulated exit summaries follows [GNU Fortran 16.1 debugging options](https://gcc.gnu.org/onlinedocs/gcc-16.1.0/gfortran/Debugging-Options.html).
