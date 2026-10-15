# Solver and geometry provenance

Downloaded 2026-10-12 from the [official MIT XFOIL distribution](https://web.mit.edu/drela/Public/web/xfoil/).

| Item | Source | SHA-256 |
| --- | --- | --- |
| Windows XFOIL 6.99 archive | [XFOIL6.99.zip](https://web.mit.edu/drela/Public/web/xfoil/XFOIL6.99.zip) | `E13E8FE5CC38D8AC2626E9D3B17643BDCFAA63791619F042AFDAA7CD103BCB08` |
| `xfoil.exe` extracted from that archive | Same archive | `C17342F84AE260C2B11A74CD0E2FB8189A5F8954C6BB7A8467A0F27055C7FAEA` |

Local binary: `tools/xfoil/xfoil.exe`. The accompanying `Xfoil699src.zip` is kept beside it. These downloaded artifacts are excluded from Git. XFOIL is by Mark Drela and Harold Youngren and is distributed under the GNU General Public License; consult its bundled source and [official licensing statement](https://web.mit.edu/drela/Public/web/xfoil/) before redistribution. This project has not selected a license for its own code.

Protocol references: [XFOIL user guide](https://web.mit.edu/drela/Public/web/xfoil/xfoil_doc.txt), [example sessions](https://web.mit.edu/drela/Public/web/xfoil/sessions.txt), and [version notes](https://web.mit.edu/drela/Public/web/xfoil/version_notes.txt). Converged viscous points are saved to polar accumulation files; printed iteration estimates are not accepted labels. Historical pilot results use the official 6.99 Windows binary, not a claim of the latest source revision. Subsequent source-build results are recorded separately.

Geometry follows [NASA TM-4741](https://ntrs.nasa.gov/citations/19970008124) and the [PDAS four-digit thickness formulation](https://www.pdas.com/naca456thick4.html), including the finite-trailing-edge coefficient −0.1015. Geometry generation is original Python code, not a copied solver implementation.

## Reproducible research source build — 2026-10-15

The local `Xfoil699src.zip` SHA256 is `940bdb5be4d0345a5062cfb430c90d1d9411f4db00ca283a48e5a1de940d08c7`. Its original license and source files remain in each extracted build. The source build is a research candidate; production defaults remain unchanged.

Portable compiler: [w64devkit v2.8.0 release](https://github.com/skeeto/w64devkit/releases/tag/v2.8.0), [pinned x64 asset](https://github.com/skeeto/w64devkit/releases/download/v2.8.0/w64devkit-x64-2.8.0.7z.exe), SHA256 `6252bf34fe2231a55ac7f03d482b36d2c7c58697990551bba508102cfb3f342e`, 60,043,168 bytes. GNU Fortran16.1.0; x86_64-w64-mingw32. The published asset hash was checked before project-local extraction. The older local 7-Zip reports trailing data after the SFX archive; the archive test found no corrupt members. No global installation or PATH change was made. Toolchain files and bundled licenses remain under ignored `tools/xfoil/build-toolchain`.

[Build report](../reports/solver-build-001.md) records flags, precision/array changes, rejected candidates and validation limits. [GNU precision options](https://gcc.gnu.org/onlinedocs/gfortran/Fortran-Dialect-Options.html), [GNU linker options](https://sourceware.org/binutils/docs/ld/Options.html). Final003 SHA256: `9204eb821cda1755421a824db69d95d316286272b3112add496ae9bbaf753926`. Compiler/source/patch hashes and commands are preserved in each build manifest. No prebuilt plotting object library is used.

## Optional precise diagnostic build — 2026-10-15

Final diagnostic002 SHA256: `382d156d02b48928e748af2bfccb5b2fbef1839306cf004267f98a12599d4489`; clean a002/b002 builds are byte-identical. The same pinned source archive/compiler, REAL64/DOUBLE64 and bounds checks apply. `tools.patch_diagnostics` adds guarded opt-in DXPR I/O and current-call readiness in xoper.f after the reviewed resolution patch; solver equations and production defaults are unchanged. Source/driver hashes and exact commands remain in each build manifest, with the build drivers archived beside both executables.

Build with `python -m tools.build_xfoil --toolchain tools/xfoil/build-toolchain/extract/w64devkit --precision double --resolution-controls --bounds-check --diagnostics --output tools/xfoil/source-builds/diagnostic-fresh`, using a fresh output directory. Geometry-only pilot001 builds were superseded before the completed 12-run study and remain preserved. [Diagnostic study](../reports/diagnostic-study-001.md), [independent audit](../reports/diagnostic-study-audit-001.md), and [command-path addendum](../reports/diagnostic-study-audit-001-addendum.md) record precision/provenance checks and limits. Selected saved-output equality does not establish general equivalence or aerodynamic accuracy.
