# Diagnostic audit command-path addendum

The original full audit remains unchanged: **16,693 checks and three initial findings**. This narrow read-only follow-up resolves all three. **Zero findings remain unresolved.** No full audit, solver, compiler or tests were rerun.

The original assertion compared complete command strings. The only difference was command index 39 (zero based): it invokes each build’s own `precision_probe.exe` by its absolute path. All 39 ordered compiler/link commands are identical. Ordered Fortran and C flags, the 64-bit precision-probe result, and the probe executable hash are identical.

| Initial issue ID | Original scope | Original detail | Resolution |
|---|---|---|---|
| initial-001 | controlled-dp-b-003 | Ordered build commands unchanged | Build-local precision-probe executable path only |
| initial-002 | diagnostic-dp-a-002 | Ordered build commands unchanged | Build-local precision-probe executable path only |
| initial-003 | diagnostic-dp-b-002 | Ordered build commands unchanged | Build-local precision-probe executable path only |

The differing command argument is `<that build directory>/precision_probe.exe`; it is the expected location of the same verified probe executable. The difference does not change a compiler/link command or solver setting.

Original JSON SHA256: `0fee83c3f829f61814222f8004e8c01ac86e505e96c2b040f98974d42f983b04`.

Original Markdown SHA256: `7656490ed7efd5e85a3cbc5994e2ea5b2f3b5136c8e922dbfca81f3f63592976`.

The study interpretation is unchanged: three saved-output controls match exactly; four nonconverged attempts and two timeouts remain preserved. Numerical accuracy is unresolved and training is blocked.
