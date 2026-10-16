# Legacy final-export isolation — study 001

Recorded 2026-10-16. **Separate additive evidence; numerical accuracy remains unresolved and training is blocked.**

3 eligible frozen cold procedures were selected because every ALFA had a valid current saved result, shutdown returned0, and only an exit IEEE note caused whole-procedure rejection. Each fresh repeat omits exactly the final `DUMP boundary_layer.txt` line; CPWR, cleared-state diagnostics, shutdown and the entire preceding cold trajectory remain in place. The original16 outcomes and counts remain unchanged. This is representative localization: warm continuation paths were not replayed, and their untested exception origins remain unresolved. No result is generalized to those cells.

Actual association states: `{'exit_note_persists_without_dump': 3}`. An association is reported only when both immediate target DXPR and saved polar bytes match the original. Surface and pressure file comparisons are retained as additional correspondence evidence.

| Condition / procedure | Repeat target state | Exact target DXPR / polar / surface / pressure | Interpretation |
|---|---|---|---|
| NACA 0008, Re1e+06, alpha10, N1600/WN256, cold, VACC0 | invalid | yes / yes / yes / yes | exit_note_persists_without_dump |
| NACA 6208, Re500000, alpha-4, N800/WN256, cold, VACC0 | invalid | yes / yes / yes / yes | exit_note_persists_without_dump |
| NACA 2412, Re1e+06, alpha4, N1600/WN512, cold, VACC0.01 | invalid | yes / yes / yes / yes | exit_note_persists_without_dump |

A warning change associated with omitting DUMP does not identify the instruction that raised the floating-point flag. It does not prove that all preceding solver arithmetic was clean, certify legacy DUMP primitives, establish a numerical error bound, or approve labels. Persistent warnings and unmatched outputs remain unresolved. No original target is reclassified and no success count is pooled.

Raw evidence: `E:\my projects\capstone\data\raw\stability-export-isolation-001`. The [JSON](stability-export-isolation-001.json) retains the actual comparison summary, exit notes, build/source provenance and file hashes. The [original stability report](stability-study-001.md) retains the frozen factorial outcomes.

The [independent narrow audit](stability-export-isolation-audit-001.md) records its own final checks and limitations; its hash is retained in JSON.

## Separate first-trap follow-up

The [source-localization probe](stability-fpe-probe-001.md) traps during earlier PPAR plotting/setup, with a qualified inferred mapping to GETWINSIZE. This neither attributes every original exit flag nor reclassifies any of the three omission cells.
